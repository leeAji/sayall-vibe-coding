<div align="center">

# SayAll Vibe Coding

**Modular AI Coding Presets, Non-Destructive Installer & Latency Tuning Toolkit for Xiaomi RC003 + SayAll**

Zero Double-Click Lag · Multi-IDE Presets · Preserves Existing Profiles · One-Command Rollback

**English** · [简体中文](./README.md) · [Supported Tools](#-supported--planned-ai-coding-tools) · [Quick Start](#-quick-start) · [Keymap](#-antigravity-14-key-blind-keymap) · [FAQ](#-faq)

![Platform](https://img.shields.io/badge/macOS-13%2B-000000?logo=apple&logoColor=white)
![SayAll](https://img.shields.io/badge/SayAll-v2.0.20%2B-4c1)
![Remote](https://img.shields.io/badge/Hardware-Xiaomi%20RC003-FF6900)
![Tests](https://img.shields.io/badge/Unit%20Tests-7%20Passing-2ea44f)
![License](https://img.shields.io/badge/License-MIT-blue)

</div>

---

**SayAll Vibe Coding** is a modular preset & automation toolkit for macOS developers driving AI coding agents hands-free with **Xiaomi Bluetooth Voice Remote 2 Pro (RC003) + SayAll (v2.0.20+)**. It ships battle-tested keymaps under `presets/<tool>/`, a zero-dependency non-destructive upsert installer with one-command rollback, and voice latency tuning guides.

> [!NOTE]
> Independent community preset & toolkit — does not bundle the proprietary `SayAll.app` binary (download from [sayall.app](https://sayall.app/)).
> Using an **Ulanzi AU05 / Vibe Key (2.4GHz keypad)** instead? Check out our companion repo **[leeAji/vibekey-flow](https://github.com/leeAji/vibekey-flow)** — both share the same `⌃⌥*` command bridge protocol.

---

## 🧩 Supported & Planned AI Coding Tools

| Tool / Client | Preset (`--preset`) | Status | Notes |
| :--- | :--- | :--- | :--- |
| **Antigravity Desktop** | `antigravity` | ✅ Ready (14 keys) | Scroll, top/bottom, chat switch, new chat, 2D model/effort panel, project picker, emergency stop |
| **Codex / ChatGPT Desktop** | `codex` | ✅ Ready (13 keys · Community Preview) | Zero-plugin preset for `com.openai.codex`: scroll, top/bottom, thread nav, new chat, project picker, reasoning effort via `keybindings.json` |
| **Claude Code** | `claude-code` | 🚧 Planned | Voice dictation, approval actions, interrupt & session navigation |
| **CodeBuddy / Cursor** | `codebuddy` · `cursor` | 🚧 Planned | Chat sidebar, accept/reject & multi-thread navigation |

---

## ✨ Highlights

- **Zero Double-Click Delay**: High-frequency keys use pure single-click or long-press bindings (eliminating the 300ms double-click wait on navigation keys).
- **Modular Non-Destructive Installer**: `scripts/install-preset.py` (Python 3 stdlib, zero dependencies) gracefully quits SayAll, creates a timestamped backup, **upserts only the chosen preset while preserving your existing WeChat / Default / custom profiles**, enforces `selections[0].mode = "manual"`, binds global Menu (`≡`) → `⌃⌥N`, and relaunches SayAll.
- **One-Command Rollback**: Restore both `button-profiles.json` and `com.hd838a.RemoteMic.plist` from any timestamped backup anytime.
- **Unified Command Bridge Contract**: Full physical `ev.code` specification in [bridge/PROTOCOL.md](./bridge/PROTOCOL.md).

---

## 📦 Quick Start

### Prerequisites
1. Install [SayAll](https://sayall.app/) (`v2.0.20+` recommended; always install via **`Install SayAll.pkg`** so `MiRemoteV2ch.driver` is installed properly).
2. Pair your **Xiaomi Bluetooth Voice Remote 2 Pro (`RC003`)** in SayAll and grant Accessibility / Input Monitoring / Microphone permissions.
3. Built-in macOS `python3` (zero pip packages needed).

### Install in 3 Commands

```zsh
# 1. Clone repository
git clone https://github.com/leeAji/sayall-vibe-coding.git
cd sayall-vibe-coding

# 2. List available presets & preview safely (read-only)
python3 scripts/install-preset.py --list-presets
python3 scripts/install-preset.py --preset antigravity --dry-run

# 3. Backup, merge preset & relaunch SayAll
python3 scripts/install-preset.py --preset antigravity

# Also merge the Codex / ChatGPT Desktop preset non-destructively (coexists with Antigravity / WeChat)
python3 scripts/install-preset.py --preset codex
```

To skip modifying the global Menu (`≡`) key:

```zsh
python3 scripts/install-preset.py --preset antigravity --skip-menu-key
```

### Rollback Anytime

```zsh
# List timestamped backups
zsh scripts/rollback-preset.sh

# Restore a specific backup
zsh scripts/rollback-preset.sh "$HOME/Library/Application Support/Remote Mic/Macros/backup-YYYYMMDD-HHMMSS"
```

---

## 🎮 Antigravity 14-Key Blind Keymap

> [!IMPORTANT]
> The `⌃⌥*` shortcuts follow [bridge/PROTOCOL.md](./bridge/PROTOCOL.md) and pair with a compatible Antigravity command bridge plugin. `Up/Down` scroll, `⎋`, and `Fn` push-to-talk work natively without any bridge.

| Remote Button | Trigger | Signal | Behavior |
| :--- | :--- | :--- | :--- |
| **Voice** | Hardware Hold (PTT) | `Fn` | Push-to-talk dictation |
| **OK** | Click | `⌃⌥↩` | Focus empty box / submit text or attachment / pick completion / confirm overlay |
| **Up / Down** | Click / Hold Repeat | Native Scroll | Scroll chat; move highlight inside Model or Project overlays |
| **Left / Right** | Click (0ms) | `⌃⌥←` / `⌃⌥→` | Smooth scroll top / bottom; decrease / increase reasoning effort in Model panel |
| **Vol + / -** | Click | `⌃⌥↑` / `⌃⌥↓` | Switch previous / next conversation in visual sidebar order |
| **Vol + / -** | **Long Press** | **`⌃⌥]` / `⌃⌥[`** | **Headless reasoning effort step Up / Down** (works with panel closed) |
| **Menu (`≡`)** | Click (Global) | `⌃⌥N` | **Start new conversation & auto-focus composer** |
| **Home (`⌂`)** | Click | `⌃⌥M` | Toggle Model & Reasoning panel (mutually exclusive with Project picker) |
| **Home (`⌂`)** | **Long Press** | **`⌃⌥P`** | Toggle Project selector on New Chat page |
| **Back** | Click | `⎋` | Dismiss overlays / blur composer (never cancels active generation) |
| **Power** | Click | `⌃⌥X` | Independent emergency stop (active generation only; no-op when idle) |

### 5-Step Blind Workflow

```text
Press Menu(≡) for New Chat
  └─▶ (Switch Project) Long-press Home(⌂) → Up/Down → OK
        └─▶ (Switch Model/Effort) Click Home(⌂) → Up/Down model, Left/Right effort → OK
              └─▶ Hold Voice to dictate → Press OK to send
```

---

## 🤖 Codex / ChatGPT Desktop 13-Key Preset (`presets/codex/`)

> [!TIP]
> Built for `com.openai.codex` (ChatGPT Desktop with built-in Codex) — **zero plugins required**, sharing the same muscle memory as Antigravity (community preview; feedback & PRs welcome).
> To enable **Vol +/- long-press reasoning effort stepping**, copy `presets/codex/keybindings.json` to `~/.codex/keybindings.json` (restart ChatGPT once if already running).

| Remote Button | Trigger | Signal / Action | Behavior |
| :--- | :--- | :--- | :--- |
| **Voice** | Hardware Hold (PTT) | `Fn` | Push-to-talk dictation |
| **OK** | Click | `↩` | Send message / approve action |
| **Up / Down** | Click / Hold Repeat | Native Scroll | Smooth chat scrolling |
| **Left / Right** | Click (0ms) | `scrollToTop` / `scrollToBottom` | Jump to top / jump to bottom |
| **Vol + / -** | Click | `⌘⌥[` / `⌘⌥]` | Previous / Next sidebar thread |
| **Vol + / -** | **Long Press** | **`⌃⌥]` / `⌃⌥[`** | **Headless reasoning effort Up / Down** (via `~/.codex/keybindings.json`) |
| **Home (`⌂`)** | Click | `⌘N` | New conversation |
| **Home (`⌂`)** | **Long Press** | **`⌘⌥⇧O`** | Open project picker |
| **Back / Power** | Click | `⎋` | Dismiss overlay / decline / stop generation |

---

## ⚡ Voice Latency Tuning (Fixing 1–2s Re-Press Drops)

1. **Use an Offline ASR Model**: Download and enable the **Offline Pro Model (~1.5 GB)** in your IME — pure cloud streaming blocks back-to-back `Fn` triggers during cloud finalization.
2. **Restart Long-Running IME Processes**: If `DoubaoIme` grows past 300 MB after days of uptime, `killall DoubaoIme` refreshes it instantly.
3. **Bypass Proxy for ASR Domains**: Route `doubao.com`, `bytedance.com`, `volces.com`, `snssdk.com`, and `zijieapi.com` to `DIRECT` in Clash / Shadowrocket.
4. **Always Upgrade SayAll via `.pkg`**: Never drag-replace `/Applications/SayAll.app` manually, or `MiRemoteV2ch.driver` will go out of sync.

---

## 🧪 Run Unit Tests

All unit tests run inside isolated temporary directories and never touch your live SayAll config:

```zsh
python3 -m unittest discover -s tests -v
```

---

## ❓ FAQ

<details>
<summary><strong>1. Why does the installer keep <code>selections[0].mode</code> as <code>"manual"</code>?</strong></summary>

In SayAll v2.0.20+, per-app `applicationRules` require `selections[0].mode` to remain `"manual"`. Changing it to `"automatic"` breaks automatic per-app profile switching.
</details>

<details>
<summary><strong>2. Why is the Menu (<code>≡</code>) key bound globally instead of inside the per-app profile?</strong></summary>

SayAll strips `menu` bindings from per-app `button-profiles.json` on startup. Binding `menu → ⌃⌥N` in global `com.hd838a.RemoteMic` defaults (without touching any other key or Bluetooth ID) solves this cleanly, and `⌃⌥N` has zero side effects outside the target bridge.
</details>

<details>
<summary><strong>3. Why should "Experimental Continuous Recording" stay OFF?</strong></summary>

Enabling `experimentalContinuousRecordingEnabled` hijacks the **Power** button and conflicts with `Power → ⌃⌥X` emergency stop.
</details>

---

## 🔒 Privacy & License

- **Zero personal data**: Pure desensitized templates; local-only merge with zero telemetry or network requests.
- **MIT License** — see [LICENSE](./LICENSE).
