#!/usr/bin/env python3
"""
Safely install or update the Antigravity 14-key preset for SayAll (Xiaomi RC003).

Features:
- Gracefully quits SayAll before editing (prevents in-memory cache overwrite).
- Creates a timestamped backup of both button-profiles.json and com.hd838a.RemoteMic.plist.
- Non-destructive upsert: keeps all existing profiles (WeChat, Default, etc.) untouched.
- Preserves selections[0].mode == "manual" (required by SayAll per-app matching).
- Optionally binds global Menu (≡) key to ⌃⌥N across buttonBindings / buttonShortcuts / remoteDeviceProfiles.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import plistlib
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
PRESETS_DIR = REPO_ROOT / "presets"
DEFAULT_PRESET_NAME = "antigravity"
DEFAULT_PROFILES_PATH = Path.home() / "Library/Application Support/Remote Mic/Macros/button-profiles.json"
SAYALL_DOMAIN = "com.hd838a.RemoteMic"


def discover_presets(presets_dir: Path = PRESETS_DIR) -> list[str]:
    if not presets_dir.is_dir():
        return []
    return sorted(
        d.name for d in presets_dir.iterdir()
        if d.is_dir() and (d / "profile.json").is_file()
    )


def resolve_preset_paths(preset_name: str, presets_dir: Path = PRESETS_DIR) -> tuple[Path, Path | None]:
    preset_dir = presets_dir / preset_name
    profile_path = preset_dir / "profile.json"
    if not profile_path.is_file():
        available = ", ".join(discover_presets(presets_dir)) or "(none)"
        raise FileNotFoundError(f"Unknown preset '{preset_name}'. Available presets: {available}")
    menu_path = preset_dir / "menu-global-binding.json"
    return profile_path, (menu_path if menu_path.is_file() else None)


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def merge_button_profiles(
    existing: dict[str, Any] | None,
    preset: dict[str, Any],
) -> dict[str, Any]:
    """Upsert Antigravity profile & applicationRule without disturbing user profiles."""
    if not existing:
        default_id = "3599A988-DEE9-431F-8692-92BDAB5B153C"
        data: dict[str, Any] = {
            "formatVersion": preset.get("formatVersion", 2),
            "profiles": [
                {
                    "bindings": [],
                    "holdModes": {},
                    "id": default_id,
                    "name": "Default",
                    "source": "local",
                    "usesGeneratedDefaultName": True,
                }
            ],
            "applicationRules": [],
            "selections": [
                {
                    "defaultProfileID": default_id,
                    "manualProfileID": default_id,
                    "mode": "manual",
                }
            ],
        }
    else:
        data = copy.deepcopy(existing)

    target_profile = copy.deepcopy(preset["profile"])
    target_rule = copy.deepcopy(preset["applicationRule"])
    target_id = target_profile["id"]
    target_bundle = target_rule["bundleIdentifier"]

    profiles = data.setdefault("profiles", [])
    replaced_profile = False
    for idx, prof in enumerate(profiles):
        if prof.get("id") == target_id or prof.get("name") == target_profile["name"]:
            # Preserve existing ID if user already had a custom Antigravity profile
            existing_id = prof.get("id")
            if existing_id:
                target_profile["id"] = existing_id
                target_rule["buttonProfileID"] = existing_id
            profiles[idx] = target_profile
            replaced_profile = True
            break
    if not replaced_profile:
        profiles.append(target_profile)

    rules = data.setdefault("applicationRules", [])
    replaced_rule = False
    for idx, rule in enumerate(rules):
        if rule.get("bundleIdentifier") == target_bundle:
            merged_rule = copy.deepcopy(rule)
            merged_rule["buttonProfileID"] = target_profile["id"]
            merged_rule["enabled"] = True
            rules[idx] = merged_rule
            replaced_rule = True
            break
    if not replaced_rule:
        rules.append(target_rule)

    # Guardrail: SayAll requires selections[0].mode == "manual" for per-app rules to match reliably.
    selections = data.setdefault("selections", [])
    if not selections:
        fallback_id = profiles[0]["id"]
        selections.append(
            {
                "defaultProfileID": fallback_id,
                "manualProfileID": fallback_id,
                "mode": "manual",
            }
        )
    elif selections[0].get("mode") != "manual":
        selections[0]["mode"] = "manual"

    return data


def _decode_json_blob(blob: Any, default: Any) -> Any:
    if isinstance(blob, bytes):
        return json.loads(blob.decode("utf-8"))
    if isinstance(blob, str):
        return json.loads(blob)
    if blob is None:
        return copy.deepcopy(default)
    return copy.deepcopy(blob)


def _encode_json_blob(obj: Any) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def apply_menu_binding_to_plist(
    plist_data: dict[str, Any],
    menu_spec: dict[str, Any],
) -> dict[str, Any]:
    """Bind Menu (≡) -> ⌃⌥N globally without touching other user keys or Bluetooth IDs."""
    updated = copy.deepcopy(plist_data)
    btn = menu_spec["button"]
    action = menu_spec["bindingAction"]
    shortcut = copy.deepcopy(menu_spec["shortcut"])

    bindings = _decode_json_blob(updated.get("buttonBindings"), {})
    bindings[btn] = action
    updated["buttonBindings"] = _encode_json_blob(bindings)

    shortcuts = _decode_json_blob(updated.get("buttonShortcuts"), {})
    shortcuts[btn] = shortcut
    updated["buttonShortcuts"] = _encode_json_blob(shortcuts)

    if "remoteDeviceProfiles" in updated:
        devices = _decode_json_blob(updated["remoteDeviceProfiles"], [])
        if isinstance(devices, list):
            for dev in devices:
                if not isinstance(dev, dict):
                    continue
                mappings = dev.setdefault("mappings", {})
                dev_bindings = mappings.setdefault("buttonBindings", {})
                dev_shortcuts = mappings.setdefault("buttonShortcuts", {})
                dev_bindings[btn] = action
                dev_shortcuts[btn] = copy.deepcopy(shortcut)
            updated["remoteDeviceProfiles"] = _encode_json_blob(devices)

    return updated


def quit_sayall() -> None:
    subprocess.run(
        ["osascript", "-e", 'tell application "SayAll" to quit'],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )
    for _ in range(10):
        res = subprocess.run(["pgrep", "-x", "RemoteMic"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode != 0:
            return
        time.sleep(0.3)


def launch_sayall() -> None:
    subprocess.run(["open", "-a", "SayAll"], check=False)


def export_live_plist(dest: Path) -> bool:
    res = subprocess.run(
        ["defaults", "export", SAYALL_DOMAIN, str(dest)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return res.returncode == 0 and dest.exists()


def import_live_plist(src: Path) -> None:
    subprocess.run(["defaults", "import", SAYALL_DOMAIN, str(src)], check=True)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Install a Vibe Coding preset into SayAll without overwriting existing profiles.")
    parser.add_argument("--preset", default=DEFAULT_PRESET_NAME, help=f"Preset name under presets/ (default: {DEFAULT_PRESET_NAME}).")
    parser.add_argument("--list-presets", action="store_true", help="List available presets and exit.")
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without modifying disk or defaults.")
    parser.add_argument("--skip-menu-key", action="store_true", help="Do not bind global Menu (≡) key.")
    parser.add_argument("--no-restart", action="store_true", help="Do not quit/relaunch SayAll automatically.")
    parser.add_argument("--profiles-path", type=Path, default=DEFAULT_PROFILES_PATH, help="Custom button-profiles.json path.")
    parser.add_argument("--plist-path", type=Path, default=None, help="Operate on a plist file instead of live macOS defaults.")
    parser.add_argument("--backup-dir", type=Path, default=None, help="Explicit backup directory.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.list_presets:
        for name in discover_presets():
            print(name)
        return 0

    preset_path, menu_binding_path = resolve_preset_paths(args.preset)
    preset = load_json(preset_path)
    menu_spec = load_json(menu_binding_path) if menu_binding_path else None

    profiles_path: Path = args.profiles_path.expanduser()
    existing_profiles = load_json(profiles_path) if profiles_path.exists() else None
    merged_profiles = merge_button_profiles(existing_profiles, preset)

    print(f"[plan] preset          : {args.preset} ({preset['profile']['name']})")
    print(f"[plan] target profiles : {profiles_path}")
    print(f"[plan] profile count   : {len(existing_profiles.get('profiles', [])) if existing_profiles else 0} -> {len(merged_profiles['profiles'])}")
    print(f"[plan] app rule count  : {len(existing_profiles.get('applicationRules', [])) if existing_profiles else 0} -> {len(merged_profiles['applicationRules'])}")
    print(f"[plan] selection mode  : {merged_profiles['selections'][0]['mode']}")
    print(f"[plan] global menu key : {'skip' if (args.skip_menu_key or not menu_spec) else 'Menu (≡) -> ⌃⌥N'}")

    if args.dry_run:
        print("[dry-run] Validation passed. No files or defaults were modified.")
        return 0

    if not args.no_restart and args.plist_path is None:
        print("[step] Quitting SayAll gracefully...")
        quit_sayall()

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = args.backup_dir or (profiles_path.parent / f"backup-{stamp}")
    backup_dir.mkdir(parents=True, exist_ok=True)

    if profiles_path.exists():
        shutil.copy2(profiles_path, backup_dir / "button-profiles.json")
        print(f"[backup] Saved button-profiles.json -> {backup_dir}")

    profiles_path.parent.mkdir(parents=True, exist_ok=True)
    with profiles_path.open("w", encoding="utf-8") as f:
        json.dump(merged_profiles, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print("[done] Updated button-profiles.json")

    if not args.skip_menu_key and menu_spec is not None:
        if args.plist_path is not None:
            plist_file = args.plist_path.expanduser()
            if plist_file.exists():
                shutil.copy2(plist_file, backup_dir / "com.hd838a.RemoteMic.plist")
                with plist_file.open("rb") as f:
                    plist_data = plistlib.load(f)
            else:
                plist_data = {}
            updated_plist = apply_menu_binding_to_plist(plist_data, menu_spec)
            with plist_file.open("wb") as f:
                plistlib.dump(updated_plist, f, fmt=plistlib.FMT_BINARY)
            print(f"[done] Updated plist file -> {plist_file}")
        else:
            backup_plist = backup_dir / "com.hd838a.RemoteMic.plist"
            if export_live_plist(backup_plist):
                print(f"[backup] Exported {SAYALL_DOMAIN} -> {backup_plist}")
                with backup_plist.open("rb") as f:
                    plist_data = plistlib.load(f)
            else:
                plist_data = {}
            updated_plist = apply_menu_binding_to_plist(plist_data, menu_spec)
            staged_plist = backup_dir / "com.hd838a.RemoteMic.updated.plist"
            with staged_plist.open("wb") as f:
                plistlib.dump(updated_plist, f, fmt=plistlib.FMT_BINARY)
            import_live_plist(staged_plist)
            staged_plist.unlink(missing_ok=True)
            print(f"[done] Updated global Menu (≡) -> ⌃⌥N in {SAYALL_DOMAIN}")

    if not args.no_restart and args.plist_path is None:
        print("[step] Relaunching SayAll...")
        launch_sayall()

    print(f"\nAll done! Backup stored at: {backup_dir}")
    print(f"To rollback anytime: zsh scripts/rollback-preset.sh \"{backup_dir}\"")
    return 0


if __name__ == "__main__":
    sys.exit(main())
