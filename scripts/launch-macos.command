#!/bin/sh
set -eu

# Gemini.app is a native Google macOS app (not Electron).
# Do NOT pass Chromium --proxy-server flags; they are ignored by the Mach-O host.
# Prefer Clash TUN. This script is for explicit-proxy experiments when TUN is off.

proxy="${GEMINI_PROXY:-http://127.0.0.1:7890}"
app_path="${GEMINI_APP_PATH:-/Applications/Gemini.app}"
executable="$app_path/Contents/MacOS/Gemini"

if [ ! -x "$executable" ]; then
    printf '%s\n' '找不到 Gemini 主程序，请通过 GEMINI_APP_PATH 指定应用目录。' >&2
    exit 1
fi

if pgrep -x Gemini >/dev/null 2>&1 || pgrep -x agy >/dev/null 2>&1; then
    printf '%s\n' 'Gemini 或 helper agy 仍在运行。请保存工作并完全退出，再使用此启动文件。' >&2
    exit 1
fi

export HTTP_PROXY="$proxy"
export HTTPS_PROXY="$proxy"
export ALL_PROXY="$proxy"
export http_proxy="$proxy"
export https_proxy="$proxy"
export all_proxy="$proxy"
export NO_PROXY='localhost,127.0.0.1,::1'
export no_proxy="$NO_PROXY"
# gRPC (linked in Gemini) also honors http_proxy / grpc.http_proxy style settings via env.
export GRPC_PROXY="$proxy"
export grpc_proxy="$proxy"

# open(1) may drop env for GUI apps; exec the binary so children inherit proxies.
exec "$executable" "$@"
