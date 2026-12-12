# SayAll Antigravity Preset (Xiaomi RC003)

> Ready-to-use 14-key **Antigravity Desktop** preset, non-destructive installer/rollback scripts, and latency tuning guide for **Xiaomi Bluetooth Voice Remote 2 Pro (RC003) + SayAll (v2.0.20+)** on macOS.

**English** · [简体中文](./README.md)

> Independent community toolkit — does not bundle the proprietary `SayAll.app` binary (download from [sayall.app](https://sayall.app/)).
> Using an **Ulanzi AU05 / Vibe Key** instead? Check out the companion project **[leeAji/vibekey-flow](https://github.com/leeAji/vibekey-flow)**, which shares the same `⌃⌥*` Antigravity bridge protocol.

---

## Highlights

- **Zero Double-Click Lag**: All high-frequency keys use pure single-click or long-press triggers, eliminating the 300ms double-click wait on scroll/navigation keys.
- **Non-Destructive Merge & One-Command Rollback**: `scripts/install-preset.py` gracefully quits SayAll, backs up `button-profiles.json` and `com.hd838a.RemoteMic.plist` with timestamps, upserts only the `Antigravity` profile (preserving WeChat/Default/custom profiles), enforces `selections[0].mode = "manual"`, and binds global Menu (`≡`) → `⌃⌥N`.
- **Shared Bridge Protocol**: Full physical `ev.code` shortcut contract documented in [bridge/PROTOCOL.md](./bridge/PROTOCOL.md).

---

## Quick Start (macOS)

```zsh
git clone https://github.com/leeAji/sayall-antigravity.git
cd sayall-antigravity

# Preview changes without touching disk or macOS defaults
python3 scripts/install-preset.py --dry-run

# Backup, merge Antigravity preset, bind global Menu -> ⌃⌥N, and relaunch SayAll
python3 scripts/install-preset.py

# Rollback anytime
zsh scripts/rollback-preset.sh "$HOME/Library/Application Support/Remote Mic/Macros/backup-YYYYMMDD-HHMMSS"
```

## Run Unit Tests

Tests execute strictly inside temporary directories and never touch your live SayAll config:

```zsh
python3 -m unittest discover -s tests -v
```

## License

MIT License — see [LICENSE](./LICENSE).
