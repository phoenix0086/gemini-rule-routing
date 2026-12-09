---
name: gemini-rule-routing
description: 配置或排查 Google Gemini.app（macOS 原生客户端 com.google.GeminiMacOS）在 Clash Verge Rev / Mihomo 规则模式下的网络分流，支持 TUN 接管和关闭 TUN 后的进程代理环境变量启动。适用于规则模式失败、Gemini 上不去代理、登录与后台出口不一致、EOF 或超时。
---

# Gemini.app 规则模式分流

让 Google 登录与 Gemini.app（含内置 helper `agy`）的请求经同一个手动代理组「谷歌服务」出站。应用优先通过 TUN 接管；关闭 TUN 时可用代理环境变量启动（原生 App，**不是** Electron，不能依赖 Chromium 的 `--proxy-server`）。

本 Skill 参照 [antigravity-rule-routing](https://github.com/kuangre123/antigravity-rule-routing) 的共同出口思路，针对 `/Applications/Gemini.app` 的原生架构改写。

## 先确定当前状态

读取正在使用的订阅、持久覆盖配置，以及当前内核的 `mode`、TUN、代理组和新建连接。Clash Verge 的界面状态、磁盘配置与内核状态可能有差异，以当前控制器 `/configs`、`/proxies`、`/rules`、`/connections` 或客户端实时连接为依据。

在本机核对：

- 应用：`/Applications/Gemini.app`，Bundle ID `com.google.GeminiMacOS`，主程序 `Contents/MacOS/Gemini`，helper `Contents/Helpers/agy`（体积大，含 Go `net/http.ProxyFromEnvironment` 与 gRPC `http_proxy` 相关字符串）。
- 内核是否为 `rule`；TUN 是否开启；混合端口（常见 `7890` / `7897`，以 verge 实际为准）。
- 订阅的「编辑规则 / 编辑代理组」覆盖是否仍为空模板。空覆盖表示目前完全依赖订阅自带规则，未必把 Gemini 进程或 Google 域名送到可用节点。

用户要求总结或制作配置时，生成可审阅的文件。用户要求修复实际环境时，按已有授权编辑对应的持久覆盖，并验证运行中的配置。已确认可用的节点应优先保留。**未经明确授权不要改写正在使用的订阅或覆盖。**

## 建立共同出口

1. 确认当前内核为 `rule` 模式。Gemini.app 是 **原生 Mach-O**（非 Electron / Chromium）。**优先 TUN**：见 [references/clash-verge.md](references/clash-verge.md)。希望关闭 TUN 时，见 [references/explicit-proxy.md](references/explicit-proxy.md)：完整退出后用 `HTTP_PROXY` / `HTTPS_PROXY` / `ALL_PROXY` 启动；**不要**指望 `--proxy-server`。
2. 选出已有订阅中的可用节点，用实际全名替换 [assets/groups.yaml](assets/groups.yaml) 的 `SG-01`、`SG-02`。精确转义正则元字符，检查保存后的组成员。`select` 需要手动选择，空组回退为 `REJECT`。
3. 将 [assets/rules.yaml](assets/rules.yaml) 并入当前订阅的前置规则。顺序建议：
   - `PROCESS-NAME,Gemini` / `PROCESS-NAME,agy`（TUN + 进程匹配时最稳）
   - 登录与产品域名（见规则文件注释中的 verified / inferred）
   - `GEOSITE,google`
   - 域名为空、443、Google AS15169 的 `AND` 补充规则
4. 查找旧规则和组引用。已有的 `Gemini`、「谷歌服务」或反重力专用组，可接到共同的「谷歌服务」组，避免组循环。检查扩展脚本是否再次改写 Google 路由。

示例采用较广的 Google 分流范围。需要更窄范围时，结合 Clash「连接」里的进程名、域名和目的 IP 再收紧。

## 保存和验证

修改前备份相关覆盖。合并现有列表，保留其他业务规则顺序。用当前 Mihomo 对合成配置做 `-t` 检查后再加载。失败则恢复备份。

加载后核对：

- 「代理 → 谷歌服务」成员非空，并手动选中可用节点。
- 打开 Gemini，在「连接」中应看到进程 `Gemini` 和/或 `agy` 的请求落到「谷歌服务」。
- 用 [scripts/check_endpoints.py](scripts/check_endpoints.py) 测代理能否拿到 Google 登录页与 Gemini 相关匿名接口的 HTTP 响应。
- 以 Gemini.app 内完成登录、所选模型成功回复作为最终验证。用户已确认可用时不要为了验证再刷模型请求。

## 失败时的判断

| 证据 | 处理方向 |
| --- | --- |
| 浏览器 Google 正常，Gemini.app 仍直连或失败 | 查 TUN/服务是否真正接管；覆盖规则是否为空；进程名规则是否生效 |
| 只设置了系统代理，从 Dock 打开 Gemini 仍异常 | 原生 CFNetwork 可能不完全等同浏览器；优先开 TUN，或用 launch 脚本带环境变量冷启动 |
| 复制了 Antigravity 的 launch 脚本仍无效 | 去掉 `--proxy-server`；确认混合端口（本机常见 7890）；确认已完全退出旧进程 |
| 后台无域名 IP 落到其他出口 | 查 AS15169 规则顺序、GeoData、`agy` 连接 |
| EOF / 超时 | 换「谷歌服务」组内备选节点，复测 check_endpoints |
| `User location is not supported` | 节点/账号地区问题，本 Skill 的分流解决不了 |

公开材料只含脱敏规则与占位节点；订阅链接、secret、控制器口令留在本地。
