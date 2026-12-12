#!/usr/bin/env python3
"""Unit tests for scripts/install-preset.py (runs strictly in temp directories)."""

from __future__ import annotations

import importlib.util
import json
import plistlib
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INSTALLER_PATH = REPO_ROOT / "scripts" / "install-preset.py"

spec = importlib.util.spec_from_file_location("install_preset", INSTALLER_PATH)
assert spec and spec.loader
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallPresetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.preset = installer.load_json(REPO_ROOT / "presets" / "antigravity" / "profile.json")
        self.menu_spec = installer.load_json(REPO_ROOT / "presets" / "antigravity" / "menu-global-binding.json")

    def test_discover_presets_includes_antigravity_and_codex(self) -> None:
        presets = installer.discover_presets()
        self.assertIn("antigravity", presets)
        self.assertIn("codex", presets)
        self.assertEqual(installer.main(["--list-presets"]), 0)
        with self.assertRaises(FileNotFoundError):
            installer.resolve_preset_paths("non-existent-tool")

    def test_codex_preset_install_coexists_with_antigravity(self) -> None:
        codex_preset = installer.load_json(REPO_ROOT / "presets" / "codex" / "profile.json")
        with_agy = installer.merge_button_profiles(None, self.preset)
        with_both = installer.merge_button_profiles(with_agy, codex_preset)
        self.assertEqual(with_both["selections"][0]["mode"], "manual")
        bundles = [r["bundleIdentifier"] for r in with_both["applicationRules"]]
        self.assertIn("com.google.antigravity", bundles)
        self.assertIn("com.openai.codex", bundles)
        codex = next(p for p in with_both["profiles"] if p["name"] == "Codex (ChatGPT)")
        self.assertEqual(len(codex["bindings"]), 26)
        # Idempotent re-merge
        self.assertEqual(with_both, installer.merge_button_profiles(with_both, codex_preset))

    def test_fresh_install_creates_manual_mode_and_rule(self) -> None:
        merged = installer.merge_button_profiles(None, self.preset)
        self.assertEqual(merged["selections"][0]["mode"], "manual")
        names = [p["name"] for p in merged["profiles"]]
        self.assertIn("Default", names)
        self.assertIn("Antigravity", names)
        bundles = [r["bundleIdentifier"] for r in merged["applicationRules"]]
        self.assertIn("com.google.antigravity", bundles)

    def test_preserves_existing_wechat_profile_and_forces_manual_mode(self) -> None:
        existing = {
            "formatVersion": 2,
            "profiles": [
                {"id": "DEF-1", "name": "Default", "bindings": [], "holdModes": {}},
                {"id": "WX-1", "name": "微信", "bindings": [{"button": "ok", "trigger": "singleClick"}], "holdModes": {}},
            ],
            "applicationRules": [
                {"id": "RULE-WX", "bundleIdentifier": "com.tencent.xinWeChat", "buttonProfileID": "WX-1", "enabled": True}
            ],
            "selections": [{"defaultProfileID": "DEF-1", "manualProfileID": "DEF-1", "mode": "automatic"}],
        }
        merged = installer.merge_button_profiles(existing, self.preset)
        self.assertEqual(len(merged["profiles"]), 3)
        self.assertEqual(len(merged["applicationRules"]), 2)
        wx = next(p for p in merged["profiles"] if p["id"] == "WX-1")
        self.assertEqual(wx["name"], "微信")
        self.assertEqual(merged["selections"][0]["mode"], "manual")

    def test_idempotent_reinstall_does_not_duplicate(self) -> None:
        once = installer.merge_button_profiles(None, self.preset)
        twice = installer.merge_button_profiles(once, self.preset)
        self.assertEqual(len(once["profiles"]), len(twice["profiles"]))
        self.assertEqual(len(once["applicationRules"]), len(twice["applicationRules"]))
        self.assertEqual(once, twice)

    def test_menu_binding_updates_only_menu_slot_and_preserves_other_keys(self) -> None:
        plist_data = {
            "buttonBindings": json.dumps({"ok": "returnKey", "menu": "none"}).encode("utf-8"),
            "buttonShortcuts": json.dumps({"left": {"keyCode": 115, "keyLabel": "Home", "modifierFlagsRawValue": 0}}).encode("utf-8"),
            "remoteDeviceProfiles": json.dumps([
                {
                    "id": "DEV-1",
                    "model": "rc003",
                    "bluetoothIdentifier": "FAKE-BT-ID",
                    "mappings": {
                        "buttonBindings": {"back": "deleteBackward", "menu": "none"},
                        "buttonShortcuts": {"left": {"keyCode": 115, "keyLabel": "Home", "modifierFlagsRawValue": 0}},
                    },
                }
            ]).encode("utf-8"),
        }
        updated = installer.apply_menu_binding_to_plist(plist_data, self.menu_spec)

        gb = json.loads(updated["buttonBindings"].decode("utf-8"))
        gs = json.loads(updated["buttonShortcuts"].decode("utf-8"))
        devs = json.loads(updated["remoteDeviceProfiles"].decode("utf-8"))

        self.assertEqual(gb["ok"], "returnKey")
        self.assertEqual(gb["menu"], "customShortcut")
        self.assertEqual(gs["left"]["keyCode"], 115)
        self.assertEqual(gs["menu"], {"keyCode": 45, "keyLabel": "N", "modifierFlagsRawValue": 786432})
        self.assertEqual(devs[0]["bluetoothIdentifier"], "FAKE-BT-ID")
        self.assertEqual(devs[0]["mappings"]["buttonBindings"]["back"], "deleteBackward")
        self.assertEqual(devs[0]["mappings"]["buttonBindings"]["menu"], "customShortcut")
        self.assertEqual(devs[0]["mappings"]["buttonShortcuts"]["menu"]["keyCode"], 45)

    def test_cli_dry_run_and_sandbox_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            profiles_file = tmp_dir / "button-profiles.json"
            plist_file = tmp_dir / "com.hd838a.RemoteMic.plist"
            backup_dir = tmp_dir / "backup-test"

            with plist_file.open("wb") as f:
                plistlib.dump({"buttonBindings": b'{"ok":"returnKey"}'}, f, fmt=plistlib.FMT_BINARY)

            rc_dry = installer.main([
                "--dry-run",
                "--no-restart",
                "--profiles-path", str(profiles_file),
                "--plist-path", str(plist_file),
                "--backup-dir", str(backup_dir),
            ])
            self.assertEqual(rc_dry, 0)
            self.assertFalse(profiles_file.exists())

            rc_run = installer.main([
                "--preset", "antigravity",
                "--no-restart",
                "--profiles-path", str(profiles_file),
                "--plist-path", str(plist_file),
                "--backup-dir", str(backup_dir),
            ])
            self.assertEqual(rc_run, 0)
            self.assertTrue(profiles_file.exists())
            self.assertTrue((backup_dir / "com.hd838a.RemoteMic.plist").exists())

            saved = json.loads(profiles_file.read_text(encoding="utf-8"))
            self.assertEqual(saved["selections"][0]["mode"], "manual")
            agy = next(p for p in saved["profiles"] if p["name"] == "Antigravity")
            self.assertEqual(len(agy["bindings"]), 26)  # 13 pairs (button+trigger, host action)

            with plist_file.open("rb") as f:
                pl = plistlib.load(f)
            gs = json.loads(pl["buttonShortcuts"].decode("utf-8"))
            self.assertEqual(gs["menu"]["keyCode"], 45)


if __name__ == "__main__":
    unittest.main(verbosity=2)
