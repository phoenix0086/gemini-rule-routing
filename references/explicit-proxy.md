# 关闭 TUN 时为 Gemini.app 设置进程代理

Clash 保持规则模式。Gemini.app 是原生客户端，不是 Electron。

## 为什么不能照抄 Antigravity 的 `--proxy-server`

Antigravity 桌面壳走 Chromium 网络栈，启动参数 `--proxy-server` / `--proxy-bypass-list` 有效。  
Gemini.app 主程序是 Mach-O（`com.google.GeminiMacOS`），附带 helper `agy`。字符串里能看到：

- gRPC：`http_proxy` 环境变量、`grpc.http_proxy`
- Go（`agy`）：`net/http.ProxyFromEnvironment`

**没有**可用的 Chromium `--proxy-server` 入口。给 Gemini 传这些参数会被忽略。

即便设置了 `HTTP_PROXY`，主界面若主要走 CFNetwork，仍可能跟随**系统代理**或直连。因此：

1. **首选**：开 TUN，用规则（含 `PROCESS-NAME,Gemini` / `PROCESS-NAME,agy`）选出口。
2. **次选**：系统代理 + 规则（对部分请求有用，但对所有 helper 不保证）。
3. **实验**：完全退出后用本仓库 `launch-macos.command` 注入环境变量冷启动，再在 Clash「连接」核对是否出现经混合端口的 `HTTPS`。

## macOS

```bash
# 先确认没有 Gemini / agy
pgrep -lx 'Gemini|agy' || true

GEMINI_PROXY=http://127.0.0.1:7890 \
GEMINI_APP_PATH=/Applications/Gemini.app \
/path/to/gemini-rule-routing/scripts/launch-macos.command
```

默认端口写成 `7890`（Clash Verge 常见值）。若你的混合端口是 `7897` 或其他，用 `GEMINI_PROXY` 覆盖。

脚本使用 `exec` 直接跑 `Contents/MacOS/Gemini`，避免 `open -a` 丢环境变量。

## 验证

- Clash 规则模式，TUN **关闭**。
- 新连接入口为本地混合端口，进程能关联到 `Gemini` 或 `agy`。
- App 内模型能回复。测完按原状态恢复 TUN。

若环境变量启动后「连接」里仍看不到混合端口入站，说明这条路径对该版本无效，回到 TUN 方案。
