# Gemini.app 规则模式分流 Skill

在 Clash Verge Rev / Mihomo 的规则模式下使用 macOS 版 **Google Gemini.app**（`/Applications/Gemini.app`），保持 `mode: rule`。

本仓库是 [antigravity-rule-routing](https://github.com/kuangre123/antigravity-rule-routing) 的 Gemini 适配版：共同出口组仍叫「谷歌服务」，但启动方式与规则按**原生 App + helper `agy`** 调整。

```mermaid
flowchart LR
    A[浏览器 Google 登录] --> D[域名 / GeoSite 规则]
    B[Gemini.app / agy] -->|TUN 推荐| C[虚拟网卡]
    B -->|进程代理环境变量| H[HTTP 混合端口]
    H --> D
    C --> P[PROCESS-NAME Gemini/agy]
    C --> D
    C --> E[无域名 Google IP 443]
    P --> F[谷歌服务手动组]
    D --> F
    E --> F
    F --> G[当前选中的节点]
```

## 和 Antigravity 版的关键差异

| 项 | Antigravity | Gemini.app（本 Skill） |
| --- | --- | --- |
| 应用形态 | Electron / Chromium 桌面壳 | 原生 Mach-O（`com.google.GeminiMacOS`） |
| 后台进程 | 常见 `language_server` | 主程序 `Gemini`，helper `agy`（并含 Antigravity 相关资源） |
| 关闭 TUN 启动 | `HTTP_PROXY` + `--proxy-server` | 仅环境变量；**不要** Chromium 代理参数 |
| 规则侧重 | 登录域 + `antigravity.google` + GeoSite + ASN | 增加 `PROCESS-NAME` 与 Gemini/Bard/robin 等产品域 |
| 默认混合端口示例 | 7897 | 以本机为准；Clash Verge 常见 **7890** |

对照上游仓库与本机 `antigravity-rule-routing-main`：截至 2026-12-08 最新提交 `a2f0faab`（Add verified explicit-proxy launch without TUN），本地 ZIP 与 GitHub `main` 内容一致，无额外未同步更新。


## 三家共用「谷歌服务」

前置规则把下面三家收到同一个手动组「谷歌服务」：

- **Gemini.app**：进程 `Gemini`，以及内置 helper `agy`
- **Antigravity**：`/Applications/Antigravity.app` 下的进程，包括 `language_server`
- **Google AI Studio**（浏览器）：`aistudio.google.com`，以及生成内容用的 `alkalimakersuite-pa.clients6.google.com`、`generativelanguage.googleapis.com`

`GEOSITE,google` 保留着。AI Studio 在浏览器里打开，这条宽规则能把它用到的其他 Google 子域名也留在「谷歌服务」。节点名用占位，见 [assets/groups.yaml](assets/groups.yaml)。

## 安装 Skill

```bash
mkdir -p ~/.codex/skills
# 若已放在 Downloads：
cp -R ~/Downloads/gemini-rule-routing ~/.codex/skills/gemini-rule-routing
```

重新打开会话后：

```text
使用 $gemini-rule-routing，帮我检查并配置 Gemini.app 的规则模式分流。
```

## 手动配置（TUN 方式，推荐）

1. Clash Verge：代理模式「规则」，开启「虚拟网卡模式（TUN）」。可同时开系统代理给浏览器。
2. 「订阅 → 右键当前订阅 → 编辑代理组 → 高级」，合并 [assets/groups.yaml](assets/groups.yaml)。把 `SG-01`、`SG-02` 换成订阅里**真实节点全名**。
3. 同一订阅「编辑规则 → 高级」，将 [assets/rules.yaml](assets/rules.yaml) 并入 `prepend`。
4. 「代理 → 谷歌服务」手动选节点。
5. 打开 Gemini.app，在「连接」里确认 `Gemini` / `agy` 走「谷歌服务」。登录后用所需模型确认回复。

## 关闭 TUN 时用代理端口启动

原生 App 不会吃 Chromium 的 `--proxy-server`。二进制里能看到 gRPC / Go 对 `http_proxy` 环境变量的支持，但 **CFNetwork 主路径仍更吃 TUN 或系统代理**。关闭 TUN 时：

1. 完全退出 Gemini（菜单退出，确认无 `Gemini`/`agy` 进程）。
2. 确认 Clash 混合端口（本机 Verge 常见 `7890`）。
3. 双击 [scripts/launch-macos.command](scripts/launch-macos.command)，或：

```bash
GEMINI_PROXY=http://127.0.0.1:7890 ./scripts/launch-macos.command
```

详细说明见 [references/explicit-proxy.md](references/explicit-proxy.md)。

## 检查接口

```bash
python3 scripts/check_endpoints.py --proxy http://127.0.0.1:7890
```

脚本匿名请求 Google 登录页与若干 Gemini 相关主机；返回码 `0` 只表示传输层拿到 HTTP 响应，不能代替 App 内登录与模型验证。

## 本机只读排查摘要（未改 Clash）

某次在用户 Mac 上只读核对（未写入订阅/覆盖）：

- Clash Verge Rev 数据目录：`~/Library/Application Support/io.github.clash-verge-rev.clash-verge-rev/`
- `mode: rule`，`enable_tun_mode: true`，`enable_system_proxy: true`，`mixed-port: 7890`
- 当时订阅的规则/组覆盖文件仍是空的 `prepend: []` 模板
- 因此「老上不去代理」更可能是：订阅默认规则未把 Gemini/`agy` 指到可用出口，或进程流量与浏览器出口不一致；**不是**缺一个 Electron 代理参数就能修好

## 文件

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | AI 执行入口 |
| [references/clash-verge.md](references/clash-verge.md) | TUN / 合并 / 排查 |
| [references/explicit-proxy.md](references/explicit-proxy.md) | 关闭 TUN 的环境变量启动 |
| [assets/groups.yaml](assets/groups.yaml) | 「谷歌服务」组模板 |
| [assets/rules.yaml](assets/rules.yaml) | 前置规则（含 PROCESS-NAME） |
| [scripts/check_endpoints.py](scripts/check_endpoints.py) | 匿名连通检查 |
| [scripts/launch-macos.command](scripts/launch-macos.command) | macOS 进程代理启动 |

采用 [MIT 许可证](LICENSE)。上游 Antigravity Skill 版权归原作者；本适配版在其思路上重写说明与脚本。
