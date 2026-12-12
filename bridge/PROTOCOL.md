# Antigravity `⌃⌥*` Remote Command Bridge Protocol

This protocol defines the conflict-free `Control + Option` (`⌃⌥`) shortcut contract shared by **SayAll Vibe Coding** ([leeAji/sayall-vibe-coding](https://github.com/leeAji/sayall-vibe-coding)) and **Ulanzi AU05** ([leeAji/vibekey-flow](https://github.com/leeAji/vibekey-flow)).

## Why `ev.code` + `Control + Option`?

1. **Avoids macOS Option dead keys**: Holding `Option` mutates `ev.key` into dead characters (`˜`, `≈`, `Dead`). Bridges MUST match physical `ev.code` with `ev.ctrlKey && ev.altKey && !ev.metaKey && !ev.shiftKey`.
2. **Avoids browser / Workbench conflicts**: Keeps `⌘*` and `⌥↑/↓` completely free for native editor/workbench actions.
3. **IME-safe**: Passes cleanly through Chinese IMEs (Doubao / WeChat IME) when matched in `window` capture phase (`{ capture: true, passive: false }`), ignoring `ev.isComposing || ev.keyCode === 229` on submit.

## Command Table

| Shortcut | Physical `ev.code` | Primary Action | Overlay / Context-Aware Behavior |
| :--- | :--- | :--- | :--- |
| `⌃⌥↩` | `Enter` / `NumpadEnter` | Smart OK: empty composer → focus cursor at end; text/attachment present → click send button | Completion menu open → pick active option; Model panel / Project menu open → confirm & close |
| `⌃⌥←` | `ArrowLeft` | Smooth scroll conversation to top | Model panel open → decrease reasoning effort |
| `⌃⌥→` | `ArrowRight` | Smooth scroll conversation to bottom | Model panel open → increase reasoning effort; New chat page → open project selector |
| `⌃⌥↑` | `ArrowUp` | Switch to previous sidebar conversation (visual top-to-bottom order) | Model panel open → decrease reasoning effort (never switches conversation) |
| `⌃⌥↓` | `ArrowDown` | Switch to next sidebar conversation (visual top-to-bottom order) | Model panel open → increase reasoning effort (never switches conversation) |
| `⌃⌥[` | `BracketLeft` | Headless reasoning effort step down (`Extra High → High → Medium → Low`) | Works identically with model panel open or closed |
| `⌃⌥]` | `BracketRight` | Headless reasoning effort step up (`Low → Medium → High → Extra High`) | Works identically with model panel open or closed |
| `⌃⌥N` | `KeyN` | Start new conversation & auto-focus composer | Already on new chat page → open project selector |
| `⌃⌥M` | `KeyM` | Toggle Model & Reasoning panel | Project menu open → switch directly to model panel; Panel open → confirm & close |
| `⌃⌥P` | `KeyP` | Toggle Project selector on new chat page | Running AI response → stop generation; Model panel open → blocked to prevent mis-trigger |
| `⌃⌥X` | `KeyX` | Independent emergency stop (clicks cancel only while generating; no-op when idle) | Never closes windows or triggers destructive actions |
| `⌃⌥,` / `⌃⌥.` | `Comma` / `Period` | Mouse-independent viewport scroll up / down | Overlay open → move highlighted model or project selection |
| `⎋` | `Escape` (no modifiers) | Dismiss overlays / blur editor | Never interrupts active AI generation |

## Safety Guardrails for Bridge Implementations

- **Modal pass-through**: Ignore all shortcuts while `[role="dialog"]` or `[aria-modal="true"]` is visible.
- **No synthetic `Enter` fallback on disabled send button**: Only click visible, enabled send buttons so attachments still uploading are never interrupted.
- **Anti-deselect on Project Selector**: Clicking the currently selected project in Antigravity deselects it; bridges must detect current selection and dismiss cleanly instead of clicking again.
- **Single-instance cleanup**: Always remove capture listeners and clear timers on hot-reload `destroy()` to prevent duplicate triggers.
