# 🎬 OBS 录屏控制台

一个零依赖的**单 HTML 文件** OBS Studio 远程控制面板，通过 WebSocket 5.x 协议控制录制，支持多服务器管理。

> 双击 HTML 就能用，浏览器就是遥控器。

![status](https://img.shields.io/badge/status-active-brightgreen) ![license](https://img.shields.io/badge/license-MIT-blue) ![deps](https://img.shields.io/badge/dependencies-zero-success)

---

## ✨ 特性

- 🎥 **录制控制**：开始 / 暂停 / 恢复 / 停止，全在浏览器里
- 📡 **多服务器管理**：保存多台 OBS 设备，每台配独立昵称 + 连接信息
- ⚡ **实时反馈**：录制时长（本地时间戳自走，不依赖 OBS 推送）、文件大小、路径秒级刷新
- 🔐 **安全认证**：支持 OBS WebSocket 密码认证（SHA-256 challenge-response）
- 🌐 **纯前端**：单 HTML 文件，零依赖，**双击打开即用**，不需 Node/Python/任何后端
- 📱 **响应式**：桌面、平板、手机都能用
- 💾 **本地持久化**：服务器列表存 localStorage，关掉浏览器不丢
- 🪶 **轻量**：单文件 ~28KB

## 📸 预览

```
┌────────────────────────────────────────────────┐
│  🎬 OBS 录屏控制台              [已连接: 大屏]│
├────────────────────────────────────────────────┤
│  服务器列表                                    │
│  ┌─客厅大屏──┐  ┌─卧室备用──┐  ┌─演播厅──┐  [+]
│  │ 10.0.0.27 │  │ 10.0.0.55 │  │ 10.0.0.66│
│  └───────────┘  └─────┬─────┘  └──────────┘  │
├─────────────────────────┼──────────────────────┤
│  IP [10.0.0.27] 端口 [4455] 密码 [●●●●●]    │
│                                  [ 连接 ]      │
├────────────────────────────────────────────────┤
│  ● 正在录制                            ⏸已暂停│
│  D:\Videos\2024-01-15 14-30-00.mkv             │
│  [⏺ 开始] [⏸ 暂停] [▶ 恢复] [⏹ 停止] [刷新]  │
├────────────────────────────────────────────────┤
│  日志                                          │
│  14:30:00 ✓ 已连接到 OBS WebSocket v5.7.4      │
│  14:30:05 ⓘ 录制状态变化: OBS_WEBSOCKET...     │
└────────────────────────────────────────────────┘
```

## 🚀 快速开始（5 分钟）

### 1. OBS 端：开启 WebSocket 服务器

打开 OBS Studio → 菜单 **工具** → **WebSocket 服务器设置**：

| 设置项 | 推荐值 |
|--------|--------|
| 启用 WebSocket 服务器 | ✅ 勾上 |
| 端口 | `4455`（默认） |
| 启用认证 | ✅ 勾上（默认就勾） |
| 监听 IP | 远程访问改 `0.0.0.0`，仅本机保持 `127.0.0.1` |

> 💡 监听 IP 是**最容易踩的坑**——本机用 `127.0.0.1` 时，其他设备连不上。

点 **显示连接信息** 可以直接看到 IP、端口、密码，还能扫码连。

### 2. 浏览器端：打开控制台

两种方式都可以：

```bash
# 方式 A: 直接双击 obs-control.html
# 方式 B: 在浏览器地址栏输入
file:///path/to/obs-control.html
```

不需要装任何东西，不需要起本地服务器。

### 3. 添加并连接

1. 点服务器列表右边的 **+** 按钮
2. 改 nickname（比如「客厅大屏」）
3. 填 IP / 端口 / 密码
4. 点 **连接**

右上角徽章变绿 = 成功。所有控制按钮自动激活。

## 🎮 使用说明

### 服务器管理

| 操作 | 方法 |
|------|------|
| 添加服务器 | 点 **+** 按钮 |
| 改 nickname | 直接点 nickname 框编辑，回车确认 |
| 切换服务器 | 点对应 tab（连接中切换会弹确认框） |
| 改 IP/端口/密码 | 在表单改，**实时同步**到当前 server |
| 删除服务器 | 点 tab 右侧 **×**（带二次确认） |

### 录制控制

| 按钮 | 快捷行为 |
|------|---------|
| ⏺ 开始录制 | OBS 开始录制，时长栏秒级自走 |
| ⏸ 暂停 | 暂停录制（时长停止增长） |
| ▶ 恢复 | 继续录制 |
| ⏹ 停止 | 停止并保存文件（弹确认防误触） |
| 🔄 刷新 | 手动拉一次最新录制状态 |

## 🛠️ 技术细节

### 协议流程

实现的是 [obs-websocket 5.x 协议](https://github.com/obsproject/obs-websocket/blob/master/docs/generated/protocol.md)：

```
浏览器                              OBS
  │                                  │
  │──── WebSocket 握手 ────────────>│
  │<──── Hello (op 0) ──────────────│  含 salt + challenge
  │──── Identify (op 1) ───────────>│  含 auth 响应
  │<──── Identified (op 2) ─────────│  认证成功
  │                                  │
  │──── Request: StartRecord ──────>│  你点开始
  │<──── Response ──────────────────│
  │<──── Event: RecordStateChanged ─│  OBS 推送状态变化
  │                                  │
```

### 认证算法

```js
secret = base64(sha256(password + salt))
auth   = base64(sha256(secret + challenge))
```

`salt` 和 `secret` 都**不**做 base64 解码，直接当字符串拼——这是 obs-websocket 5.x 的官方规范。

### 本地时长计算

不用 OBS 推送的 `outputTimecode`（那个值不会自己动），而是用本地时间戳：

```
elapsed = Date.now() - recordStartTime - totalPausedMs
```

支持暂停时冻结时长，掉帧/事件丢失不影响。

### 事件订阅

启动时订阅 `0xFFFFFFFF`（全部事件），但实际只关心 `RecordStateChanged`。想加场景切换、音量控制等也是同样的套路。

## 🧪 验证连接

仓库里附了一个 Python 测试脚本，用于纯命令行验证 OBS 是否可达：

```bash
pip install websockets
# 编辑 test_obs.py 顶部的 HOST / PORT / PASSWORD
python test_obs.py
```

成功会打印类似：
```
[1/4] 连接 ws://10.0.0.27:4455 ...         OK
[2/4] 等待服务器 Hello ...
      OBS WebSocket v5.7.4, RPC v1
[3/4] 计算认证 ...
      <- op 2 (期望 2)
      OK 认证成功！
[4/4] 测试 GetVersion ...
      OK OBS 32.2.1 | WS 5.7.4
==================================================
全部测试通过！HTML 控制台就能正常用了。
```

## 🌐 浏览器要求

需要支持：
- WebSocket（所有现代浏览器都行）
- Web Crypto API（`crypto.subtle.digest`）
- ES6+ 语法

实测支持：
- ✅ Chrome / Edge 90+
- ✅ Firefox 90+
- ✅ Safari 14+
- ❌ IE 全系（不支持 Web Crypto）

## 📁 文件结构

```
.
├── obs-control.html    # 主程序（单文件，全部内嵌）
├── test_obs.py         # Python 连接测试脚本（可选）
└── README.md           # 本文档
```

**没有 `package.json`，没有 `node_modules`，没有依赖。** 整个项目就是一个 HTML 文件。

## ⚠️ 安全提示

- WebSocket 默认**明文传输**（`ws://`），密码和录制内容都在裸奔，仅限可信网络使用
- 浏览器**不会**缓存密码框内容，但密码会存在 `localStorage`（明文），不要在公用电脑上用
- 想加密就用反向代理（nginx + `wss://`）
- OBS 端的「监听 IP」**强烈建议**改成具体内网 IP 而不是 `0.0.0.0`

## 🐛 常见问题

**Q: 连接一直转圈然后报「连接超时」？**
A: 网络层不通。检查：
1. OBS 的 WebSocket 已启用
2. 监听 IP 不是 `127.0.0.1`（远程访问时）
3. 防火墙放行 4455 端口
4. 用 `Test-NetConnection -ComputerName IP -Port 4455` 测一下

**Q: 连接成功但报「You attempted to send a non-Identify message」？**
A: 协议错误。理论上用这个仓库里的 HTML 不会遇到（已经修过），如果自己改过认证算法可以参考 `obs-websocket-py` 的实现。

**Q: 录制按钮点了没反应？**
A: 看日志面板。常见原因：
1. OBS 没设置好录制输出（点 OBS 主界面的「设置 → 输出 → 录像」）
2. 输出路径不存在或没写权限

**Q: 时长不走了？**
A: 刷新页面。如果还是不动，看控制台（F12）有没有 JS 错误。

**Q: 想远程访问 OBS 但 OBS 电脑没公网 IP？**
A: 用 frp / tailscale / zerotier 之类的内网穿透，或者把 OBS 电脑的 4455 端口映射到路由器。

## 🤝 贡献

欢迎 PR！特别希望的方向：
- 场景切换 UI
- 音视频源开关面板
- 录制中显示场景预览图
- 多语言（i18n）
- 暗色/亮色主题切换

## 📜 License

MIT

## 🙏 致谢

- [OBS Studio](https://obsproject.com/) — 强大又免费的开源录屏直播软件
- [obs-websocket](https://github.com/obsproject/obs-websocket) — OBS 官方 WebSocket 5.x 插件
- 认证算法参考：[obs-websocket-py](https://github.com/aatikturk/obs-websocket-py)
- 设计灵感：[obs-web](https://github.com/Nazir28/obs-web)、[obs-tablet-remote](https://github.com/t2t2/obs-tablet-remote)
