<div align="center">

# SayAll Vibe Coding

**小米蓝牙语音遥控器 2 Pro（RC003）+ 无线麦 SayAll 的多 AI 工具 Vibe Coding 预设与无损管理工具箱**

零双击滞后 · 多 AI 工具模块化预设 · 无损合并保留原有配置 · 一键回滚 · 语音防哑火调优

[English](./README.en.md) · **简体中文** · [支持工具](#-支持与规划中的-ai-编程工具) · [快速安装](#-快速安装) · [按键手册](#-antigravity-14-键盲操手册) · [常见问题](#-常见问题-faq)

![Platform](https://img.shields.io/badge/macOS-13%2B-000000?logo=apple&logoColor=white)
![SayAll](https://img.shields.io/badge/SayAll-v2.0.20%2B-4c1)
![Remote](https://img.shields.io/badge/Hardware-Xiaomi%20RC003-FF6900)
![Tests](https://img.shields.io/badge/Unit%20Tests-7%20Passing-2ea44f)
![License](https://img.shields.io/badge/License-MIT-blue)

</div>

---

**SayAll Vibe Coding** 专为习惯「窝在椅背上动动嘴 + 按两下遥控器写代码」的 macOS 开发者打造。项目采用**模块化多工具预设架构**（`presets/<tool>/`），提供经过真机实测打磨的遥控器键位方案、**零依赖无损合并安装与一键回滚脚本**，以及**豆包 / 微信输入法极速连说防哑火调优指南**。

> [!NOTE]
> 本项目为独立社区配置与脚本工具包，不包含闭源 `SayAll.app` 本体（请从官网 [sayall.app](https://sayall.app/) 安装）。
> 如果你使用的是 **Ulanzi AU05 / Vibe Key（2.4GHz 键盘麦）**，请移步兄弟开源项目：**[leeAji/vibekey-flow](https://github.com/leeAji/vibekey-flow)**（两者共用同一套 `⌃⌥*` 指令桥协议）。

---

## 🧩 支持与规划中的 AI 编程工具

| 工具 / 客户端 | 预设目录 (`--preset`) | 状态 | 说明 |
| :--- | :--- | :--- | :--- |
| **Antigravity Desktop** | `presets/antigravity/` | ✅ 已上线（14 键） | 滚屏、回顶/底、切对话、新开对话、二维调模型与思考、选项目、独立急停全覆盖 |
| **Codex / ChatGPT Desktop** | `presets/codex/` | ✅ 已上线（13 键 · 社区尝鲜） | 零插件直连 `com.openai.codex`，滚屏、回顶/底、切对话、新对话、选项目、配合 `keybindings.json` 升降思考等级 |
| **Claude Code** | `presets/claude-code/` | 🚧 规划中 | 终端 / 桌面端语音交互、审批确认、打断与会话切换预设 |
| **CodeBuddy / Cursor** | `presets/codebuddy/` · `presets/cursor/` | 🚧 规划中 | 主流 AI IDE 聊天侧栏、补全接收与多对话盲操预设 |

> 欢迎直接按 `presets/antigravity/` 的格式提交 PR，为更多 AI 编程工具贡献预设！

---

## ✨ 核心特性

- **零双击滞后设计**：高频按键全部采用纯单击或长按直出（消除原右键 300ms 双击等待顿挫），手感跟手利落。
- **模块化 `--preset` 无损合并，绝不覆盖已有配置**：`scripts/install-preset.py` 采用 Python 3 标准库（零外部依赖）——自动优雅退出 SayAll → 带时间戳全量备份 → **仅 upsert 目标工具方案，完整保留你原有的微信 / 默认 / 其他自定义预设** → 自动锁死 `selections[0].mode = "manual"` 防匹配失效 → 精准绑定全局目录键 → 自动重启。
- **一键无痛回滚**：每次安装自动生成带时间戳备份目录，随时一行命令秒回原状。
- **标准化指令桥协议**：与 `VibeKey Flow` 共享无冲突物理键码协议 [bridge/PROTOCOL.md](./bridge/PROTOCOL.md)，不占 `⌘*` / `⌥↑↓`，完全兼容豆包 / 微信中文输入法。

---

## 📦 快速安装

### 前置条件
1. 已安装 **无线麦 SayAll**（推荐 `v2.0.20+`，务必通过官方 DMG 内的 **`Install SayAll.pkg`** 安装以包含 `MiRemoteV2ch.driver` 虚拟声卡驱动）；
2. 已在 SayAll 中配对 **小米蓝牙语音遥控器 2 Pro（`RC003`）**，并在系统设置中授予 SayAll「辅助功能 / 输入监控 / 麦克风」权限；
3. macOS 自带 `python3`（零额外依赖）。

### 3 步无损安装

```zsh
# 1. 克隆仓库
git clone https://github.com/leeAji/sayall-vibe-coding.git
cd sayall-vibe-coding

# 2. 查看可用预设并先预演（只读检查，绝不修改本机文件与 defaults）
python3 scripts/install-preset.py --list-presets
python3 scripts/install-preset.py --preset antigravity --dry-run

# 3. 正式无损合并安装（自动备份 + 退出 SayAll + 合并预设 + 绑定目录键 + 重启 SayAll）
python3 scripts/install-preset.py --preset antigravity

# 也可同步无损合并 Codex / ChatGPT Desktop 预设（不会覆盖 Antigravity / 微信等已有方案）
python3 scripts/install-preset.py --preset codex
```

> [!TIP]
> 如果不想改动 SayAll 全局目录键（`≡ → ⌃⌥N`），安装时加上 `--skip-menu-key` 即可：
> ```zsh
> python3 scripts/install-preset.py --preset antigravity --skip-menu-key
> ```

### 一键回滚

每次安装都会在 `~/Library/Application Support/Remote Mic/Macros/backup-YYYYMMDD-HHMMSS/` 完整留存安装前的 `button-profiles.json` 与 `com.hd838a.RemoteMic.plist`：

```zsh
# 查看历史备份
zsh scripts/rollback-preset.sh

# 指定目录一键还原并重启 SayAll
zsh scripts/rollback-preset.sh "$HOME/Library/Application Support/Remote Mic/Macros/backup-YYYYMMDD-HHMMSS"
```

---

## 🎮 Antigravity 14 键盲操手册

> [!IMPORTANT]
> 本预设发出的 `⌃⌥*` 进阶指令遵循 [bridge/PROTOCOL.md](./bridge/PROTOCOL.md) 协议规范，需搭配支持该协议的 Antigravity 桌面端指令桥插件生效；`上/下` 滚屏、`⎋` 取消与 `Fn` 语音输入为系统原生直通，零插件即用。

| 物理按键 | 触发方式 | 发送信号 | 实际用途 |
| :--- | :--- | :--- | :--- |
| **语音键** | 硬件长按（PTT） | `Fn` | 按住说话、松手上屏（搭配豆包离线专业版 / 微信输入法） |
| **OK 键** | 单击 | `⌃⌥↩` | 空框秒聚焦 / 有字或附件秒提交 / 补全菜单选词 / 浮层确认回焦 |
| **上 / 下** | 单击 / 长按连发 | 系统滚轮 | 浏览长回复；模型面板开时上下选模型；项目菜单开时上下选项目 |
| **左 / 右** | 纯单击（0ms） | `⌃⌥←` / `⌃⌥→` | 平滑回顶 / 吸底；模型面板开时降 / 升思考档位 |
| **音量 + / -** | 单击 | `⌃⌥↑` / `⌃⌥↓` | 按侧边栏视觉顺序切换上 / 下一条会话 |
| **音量 + / -** | **长按** | **`⌃⌥]` / `⌃⌥[`** | **免弹窗直接升 / 降一档思考深度**（`Low ⇄ Medium ⇄ High ⇄ Extra High`） |
| **目录键（`≡`）** | 单击（全局） | `⌃⌥N` | **一键新开对话并自动聚焦输入框** |
| **主页键（`⌂`）** | 单击 | `⌃⌥M` | 打开 / 关闭「模型与思考能力二维面板」（与项目菜单双向互斥） |
| **主页键（`⌂`）** | **长按** | **`⌃⌥P`** | 新建对话页打开 / 取消「选择项目（工作区）」下拉框 |
| **返回键** | 单击 | `⎋` | 关浮层 / 退焦（绝不误杀运行中任务） |
| **电源键** | 单击 | `⌃⌥X` | 独立急停键（仅运行中中止生成，空闲无副作用） |

### 5 步盲操动线（全程不碰鼠标与键盘）

```text
按 目录键(≡) 新开对话
  └─▶ (如需换项目) 长按 主页键(⌂) → 上/下选项目 → 按 OK 确认
        └─▶ (如需调模型/思考) 短按 主页键(⌂) → 上/下换模型 / 左/右调思考 → 按 OK 收起
              └─▶ 按住 语音键 说话松手上屏 → 按 OK 直接发送
```

---

## 🤖 Codex / ChatGPT Desktop 13 键预设（`presets/codex/`）

> [!TIP]
> 面向 `com.openai.codex`（ChatGPT Desktop 内置 Codex），**零插件直连**，键位逻辑与 Antigravity 保持高度一致（社区尝鲜版，欢迎 Issue/PR 反馈手感）。
> 如需开启 **音量 + / - 长按直接升降思考等级**，请将 `presets/codex/keybindings.json` 复制到 `~/.codex/keybindings.json`（如已打开 ChatGPT 重启一次生效）。

| 物理按键 | 触发方式 | 发送信号 / 动作 | 实际用途 |
| :--- | :--- | :--- | :--- |
| **语音键** | 硬件长按（PTT） | `Fn` | 按住说话、松手上屏 |
| **OK 键** | 单击 | `↩` | 发送消息 / 审批确认 |
| **上 / 下** | 单击 / 长按连发 | 系统滚轮 | 顺滑浏览长回复 |
| **左 / 右** | 纯单击（0ms） | `scrollToTop` / `scrollToBottom` | 一键回顶 / 一键回到底部 |
| **音量 + / -** | 单击 | `⌘⌥[` / `⌘⌥]` | 切换上 / 下一个侧边栏对话 |
| **音量 + / -** | **长按** | **`⌃⌥]` / `⌃⌥[`** | **免弹窗直接升 / 降思考等级**（配合 `~/.codex/keybindings.json`） |
| **主页键（`⌂`）** | 单击 | `⌘N` | 新建对话 |
| **主页键（`⌂`）** | **长按** | **`⌘⌥⇧O`** | 打开项目选择器 |
| **返回键 / 电源键** | 单击 | `⎋` | 关浮层 / 拒绝审批 / 停止生成 |

---

## ⚡ 语音极速连按调优（根治 1~2 秒哑火）

实测小米蓝牙遥控器 2 Pro（BLE ATVV）本身在松手后只有 ~200–300ms 尾包排空；绝大多数「说完快按不灵敏」都是输入法侧瓶颈：

1. **豆包输入法下载并启用离线专业版模型（最关键）**：
   打开豆包输入法设置 → **语音输入** → 下载 **离线专业版（~1.5GB）**，建议切到 **离线模式 / 智能切换**；纯云端模式下在流式回传期间会吞掉紧接着按下的 `Fn`。
2. **释放久跑积压内存**：
   若 `DoubaoIme` 连续运行数天内存涨至 300MB+，运行 `killall DoubaoIme` 即可秒级自动重建恢复丝滑。
3. **代理分流直连**：
   开启 Clash / Shadowrocket 等系统代理时，确保 `doubao.com`、`bytedance.com`、`volces.com`、`snssdk.com`、`zijieapi.com` 走 `DIRECT`。
4. **SayAll 升级必须走官方 `.pkg`**：
   切勿直接拖 `.app` 覆盖安装，务必通过官方安装包中的 `Install SayAll.pkg` 升级，确保虚拟声卡驱动 `MiRemoteV2ch.driver` 同步更新。

---

## 📁 项目结构与沙盒单测

```text
sayall-vibe-coding/
├── presets/
│   ├── antigravity/
│   │   ├── profile.json               # 脱敏纯净 13 键 Antigravity Profile 与匹配规则
│   │   └── menu-global-binding.json   # 全局目录键 ≡ -> ⌃⌥N 精确键码配置
│   └── codex/
│       ├── profile.json               # 脱敏纯净 Codex / ChatGPT Desktop 匹配规则与键位
│       └── keybindings.json           # ChatGPT 思考等级升降档快捷键示例（~/.codex/keybindings.json）
├── scripts/
│   ├── install-preset.py              # 零依赖多工具无损合并安装脚本（支持 --preset / --dry-run）
│   └── rollback-preset.sh             # 一键备份回滚脚本
├── bridge/
│   └── PROTOCOL.md                    # 与 VibeKey Flow 共享的 ⌃⌥* 指令桥协议规范
└── tests/
    └── test_install_preset.py         # 纯临时目录沙盒单测（绝不触碰真实配置）
```

运行本地单元测试：

```zsh
python3 -m unittest discover -s tests -v
```

---

## ❓ 常见问题 (FAQ)

<details>
<summary><strong>1. 为什么脚本强制把 <code>selections[0].mode</code> 保持为 <code>"manual"</code> 而不是 <code>"automatic"</code>？</strong></summary>

实测 SayAll v2.0.20 中 `selections[0].mode` 必须维持 `"manual"`，`applicationRules` 里各应用的 `enabled: true` 才会按前台 App 正常自动切换；若手工改为 `"automatic"` 反而会导致规则匹配失效。本脚本已内置自动保护。
</details>

<details>
<summary><strong>2. 为什么目录键（<code>≡ / menu</code>）单独写在全局配置里，而不是放进分应用方案？</strong></summary>

SayAll 启动时会自动过滤 `button-profiles.json` 分应用方案里的 `menu` 键绑定。因此本脚本通过 `com.hd838a.RemoteMic` 全局域精准写入 `menu → ⌃⌥N`（仅改动 `menu` 槽位，不碰其他按键与蓝牙设备 ID）；而 `⌃⌥N` 仅被指令桥响应，在其他软件里无副作用。
</details>

<details>
<summary><strong>3. 为什么不建议开启 SayAll 里的「实验性持续录音」？</strong></summary>

开启 `experimentalContinuousRecordingEnabled` 会强行接管遥控器 **电源键**，与 `电源键 → ⌃⌥X` 独立急停键直接冲突。
</details>

<details>
<summary><strong>4. 手动改完 JSON 重启 SayAll 怎么又被还原了？</strong></summary>

修改 `button-profiles.json` 或 `defaults` 前必须先完全退出 SayAll，否则运行中的 SayAll 在退出时会把内存缓存回写覆盖磁盘。直接使用 `scripts/install-preset.py` 会自动完成优雅退出与重启。
</details>

---

## 🔒 隐私与开源协议

- **零个人隐私数据**：所有预设均为完全脱敏模板，安装脚本仅在本机增量更新你的 SayAll 配置，绝不联网或上传蓝牙指纹。
- **MIT License**：详见 [LICENSE](./LICENSE)。
