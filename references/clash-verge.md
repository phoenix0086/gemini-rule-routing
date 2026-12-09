# Clash Verge Rev：Gemini.app 配置与排查

## 启用规则模式和 TUN

Gemini.app 推荐 **规则模式 + TUN**。原生进程与 helper `agy` 在 TUN 下更容易带上进程名，从而命中 `PROCESS-NAME` 规则。

1. 选中要使用的订阅；备份「编辑代理组」「编辑规则」和扩展脚本。
2. 首页：代理模式「规则」；开启「虚拟网卡模式（TUN）」。macOS 按提示安装服务并授权。
3. 浏览器若需代理，可另开系统代理；与 TUN 不互斥。

控制器只读检查（地址以当前实例为准，勿把 secret 写进分享材料）：

| 端点 | 检查内容 |
| --- | --- |
| `GET /configs` | mode、TUN、mixed-port |
| `GET /proxies/<组名>` | 「谷歌服务」成员与选中节点 |
| `GET /rules` | 前置规则是否加载 |
| `GET /connections` | 进程名、规则、出口 |

## 合并代理组

「订阅 → 右键当前订阅 → 编辑代理组 → 高级」，并入 [groups.yaml](../assets/groups.yaml)。将 `SG-01`、`SG-02` 换成真实节点全名并转义正则元字符。

保存后打开「代理 → 谷歌服务」：若只有 `REJECT`，说明 filter 没命中节点名。

若订阅里已有名为 `Gemini` 的组，可改成指向「谷歌服务」，或把旧规则的出口改到「谷歌服务」，避免两套 Google 出口不一致。

## 合并路由规则

「编辑规则 → 高级」，并入 [rules.yaml](../assets/rules.yaml) 的 `prepend`。

注意：

- `PROCESS-NAME` 依赖内核进程匹配；TUN 下最有效。若 `find-process-mode` 关闭或权限不足，进程规则可能不命中，此时仍靠域名 / GeoSite / ASN。
- `GEOSITE,google` 范围较广；要收窄时先看「连接」再删。
- 扩展脚本在覆盖合并后执行，可能再次改写规则——保存后核对生成配置。

## 查看实际请求

打开 Gemini.app，在「连接」搜索：

- 进程：`Gemini`、`agy`
- 域名：`accounts.google.com`、`gemini.google.com`、`googleapis.com`、空域名 + Google IP

两类请求都应落到「谷歌服务」当前节点。切换节点后如只影响新连接，可断开旧连接或重启 App。

## 与「老上不去代理」相关的常见原因

1. **覆盖规则为空**：订阅自带规则可能把 Google 指到直连、拒绝或错误分组。
2. **只开了系统代理**：Dock 启动的 Gemini 主路径未必等价于浏览器；helper `agy` 更可能直连。
3. **照搬 Electron 启动参数**：`--proxy-server` 对 Gemini.app 无效。
4. **混合端口号不对**：以 Verge 当前 `mixed-port` 为准（常见 7890）。
5. **地区类错误**：`User location is not supported` 不是分流规则能修复的。

## 回退

恢复该订阅的规则、代理组、脚本备份，确认内核加载成功，再按需恢复 TUN/系统代理状态。
