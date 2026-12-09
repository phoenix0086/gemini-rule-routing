# 证据摘记（无密钥）

核对日期：2026-12-08（America/Chicago）

## 上游

- 仓库：https://github.com/kuangre123/antigravity-rule-routing
- 最新 commit：`a2f0faab` — Add verified explicit-proxy launch without TUN（2026-12-08）
- 本机 `~/Downloads/antigravity-rule-routing-main` 与 GitHub `main` 的 SKILL/assets 内容一致

## Gemini.app

- 路径：`/Applications/Gemini.app`
- Bundle ID：`com.google.GeminiMacOS`
- 版本：`1.153.4.1690`
- 可执行文件：`Contents/MacOS/Gemini`（Mach-O arm64）
- Helper：`Contents/Helpers/agy`（约 201MB Mach-O；含 Go proxy-from-env）
- 另有 MCP helpers、`AntigravityLogo.bundle`、`Application Support/.../Antigravity/`
- **不是** Electron；无 `Electron Framework`

## 二进制中出现的相关主机（节选，verified）

- accounts.google.com / oauth2.googleapis.com
- gemini.google.com / bard.google.com / aistudio.google.com / one.google.com
- clients6.google.com、accountlinking-pa.googleapis.com、directpath-pa.googleapis.com
- robinfrontend / webchannel-robinfrontend 的 sandbox 主机名（prod 主机名按命名推断写入规则并已标注）
- daily-cloudcode-pa.googleapis.com、gstatic antigravity 路径（与内置 Antigravity 组件一致）
- 代理相关：`http_proxy` 环境变量（gRPC）、`net/http.ProxyFromEnvironment`（agy）

## Clash（只读）

- 目录：`~/Library/Application Support/io.github.clash-verge-rev.clash-verge-rev/`
- rule 模式；TUN 开；系统代理开；mixed-port **7890**
- 当前订阅档案；rules/groups 覆盖均为空模板
- **未修改**任何正在使用的 Clash 订阅或覆盖
