# SayAll Antigravity Preset (Xiaomi RC003)

> 为 **小米蓝牙语音遥控器 2 Pro（RC003）+ 无线麦 SayAll（v2.0.20+）** 打造的 **Antigravity 2.0 桌面端** 14 键盲操预设、无损安装/回滚脚本与语音丝滑调优指南。

[English](./README.en.md) · **简体中文**

> 这是独立社区配置与工具包，不包含闭源 `SayAll.app` 本体（请从官网 [sayall.app](https://sayall.app/) 安装）。
> 如果你使用的是 **Ulanzi AU05 / Vibe Key（2.4GHz 键盘麦）**，请移步兄弟开源项目：**[leeAji/vibekey-flow](https://github.com/leeAji/vibekey-flow)**（两者共用同一套 `⌃⌥*` Antigravity 指令桥协议）。

---

## 核心特性

- **14 键零双击滞后设计**：全高频按键走纯单击或长按直出（消除右键 300ms 双击等待），覆盖滚屏、回顶/底、切对话、新开对话、二维选模型与思考深度、选项目、独立急停全链路。
- **无损合并安装 + 一键回滚**：`scripts/install-preset.py` 自动优雅退出 SayAll → 带时间戳全量备份原配置 → **仅 upsert `Antigravity` 方案，完整保留你原有的微信/其他 App 预设** → 自动维持 `selections[0].mode = "manual"` 防失效 → 精准写入全局目录键 `≡ → ⌃⌥N`。
- **与 `VibeKey Flow` 共享统一指令桥协议**：详见 [bridge/PROTOCOL.md](./bridge/PROTOCOL.md)，零依赖、不抢占 `⌘*` / `⌥↑↓`、完全兼容中文输入法（豆包 / 微信输入法）。

---

## 快速安装（macOS）

前置条件：已安装 [SayAll](https://sayall.app/)（推荐 `v2.0.20+`，请通过官方 `.pkg` 安装以包含虚拟声卡驱动 `MiRemoteV2ch.driver`）并配对小米蓝牙遥控器 2 Pro（`RC003`）。

```zsh
git clone https://github.com/leeAji/sayall-antigravity.git
cd sayall-antigravity

# 1. 先预演（不修改任何本机文件与 defaults）
python3 scripts/install-preset.py --dry-run

# 2. 一键无损合并安装（自动备份 + 退出 SayAll + 合并预设 + 绑定目录键 + 重启 SayAll）
python3 scripts/install-preset.py

# 如不想改动全局目录键 ≡，可加 --skip-menu-key：
# python3 scripts/install-preset.py --skip-menu-key
```

### 一键回滚

每次安装都会在 `~/Library/Application Support/Remote Mic/Macros/backup-YYYYMMDD-HHMMSS/` 自动留存完整备份（含 `button-profiles.json` 与 `com.hd838a.RemoteMic.plist`）：

```zsh
# 查看可用备份
zsh scripts/rollback-preset.sh

# 指定目录一键还原
zsh scripts/rollback-preset.sh "$HOME/Library/Application Support/Remote Mic/Macros/backup-YYYYMMDD-HHMMSS"
```

---

## Antigravity 14 键盲操键位一览

| 物理按键 | 触发方式 | 发送信号 | 实际用途 |
| :--- | :--- | :--- | :--- |
| **语音键** | 硬件长按（PTT） | `Fn` | 按住说话、松手上屏（搭配豆包离线专业版 / 微信输入法） |
| **OK 键** | 单击 | `⌃⌥↩` | 空框秒聚焦 / 有字或附件秒提交 / 补全菜单选词 / 浮层内确认并回焦 |
| **上 / 下** | 单击 / 长按连发 | 向上 / 向下滚动 | 浏览长回复；模型面板开时上下选模型；项目菜单开时上下选项目 |
| **左 / 右** | 纯单击（0ms） | `⌃⌥←` / `⌃⌥→` | 平滑回顶 / 吸底；模型面板开时降 / 升思考档位 |
| **音量 + / -** | 单击 | `⌃⌥↑` / `⌃⌥↓` | 按侧边栏视觉顺序切换上 / 下一条会话 |
| **音量 + / -** | 长按 | `⌃⌥]` / `⌃⌥[` | **免弹窗直接升 / 降一档思考深度**（`Low ⇄ Medium ⇄ High ⇄ Extra High`） |
| **目录键（`≡`）** | 单击（全局） | `⌃⌥N` | **一键新开对话并自动聚焦输入框** |
| **主页键（`⌂`）** | 单击 | `⌃⌥M` | 打开 / 关闭模型与思考能力调节面板（与项目菜单双向互斥） |
| **主页键（`⌂`）** | 长按 | `⌃⌥P` | 新建对话页打开 / 取消「选择项目」菜单 |
| **返回键** | 单击 | `⎋` | 关浮层 / 退焦（绝不误杀生成中任务） |
| **电源键** | 单击 | `⌃⌥X` | 独立急停键（仅运行中中止生成，空闲无副作用） |

> **5 步新开对话盲操动线**：按 `≡` 新开对话 →（换项目）长按 `⌂` 上下选 + OK →（换模型/思考）短按 `⌂` 上下选模型、左右调思考 + OK → 按住语音键说话 → 按 OK 发送。

---

## 语音极速连按调优建议（根治 1~2 秒哑火）

1. **豆包输入法下载并启用离线语音模型**：进入豆包设置 → 语音输入 → 下载 **离线专业版（~1.5GB）**（仅纯云端模式在流式回传期间会吞掉紧接着按下的 `Fn`）。
2. **定期重启久跑的 `DoubaoIme`**：若输入法连续运行数天内存涨至 300MB+，`killall DoubaoIme` 即可秒重建释放。
3. **代理分流直连**：若开启系统代理（Clash / Shadowrocket），确保 `doubao.com` / `bytedance.com` / `volces.com` 走 `DIRECT`。
4. **SayAll 升级必须走 `.pkg`**：切勿手动覆盖 `/Applications/SayAll.app`，务必通过官方安装包同步升级 `MiRemoteV2ch.driver`。

---

## 实测避坑守则

- **切勿将 `selections[0].mode` 改为 `"automatic"`**：SayAll 需保持 `"manual"` 才会正确触发 `applicationRules` 按前台应用切换（本脚本已自动校验锁定）。
- **分应用方案不支持 `menu` 键**：SayAll 启动时会过滤 `button-profiles.json` 中的 `menu` 绑定，因此本脚本通过 `com.hd838a.RemoteMic` 全局域精准写入 `menu → ⌃⌥N`，且不改动其他按键。
- **修改前必须退出 SayAll**：否则 SayAll 退出时会用内存缓存覆盖你刚写入的 JSON（脚本已自动处理优雅退出与重拉）。
- **勿开启实验性持续录音**：`experimentalContinuousRecordingEnabled` 会强行接管电源键，与 `电源键 → ⌃⌥X` 急停冲突。

---

## 本地运行测试

所有测试均在临时沙盒目录运行，绝不触碰你本机真实的 SayAll 配置：

```zsh
python3 -m unittest discover -s tests -v
```

## License

MIT License — 详见 [LICENSE](./LICENSE)。
