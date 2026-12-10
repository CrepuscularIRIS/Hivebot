#!/usr/bin/env bash
# scripts/lib/wait-window.sh —— 等 DS-Bot 的「团队窗口页」（p10 第 29 轮，K-053）。
#
# 为什么要有它：DS-Bot 的窗口起来时，调试口的 /json/list 里先出现的是启动窗口（标题 DS Bot、地址 data: 或 about:blank），
# 一两秒后才是团队窗口页（地址 http://127.0.0.1:<端口>/）。以前各份判据的等法不一样：
#   - grep '"page"'                  → 启动窗口一出现就往下走（探针连到启动窗口上，一路 ERR no page）；
#   - grep '127.0.0.1'                → 列表里每一项的 webSocketDebuggerUrl 本来就是 ws://127.0.0.1:…，条件永远成立；
#   - 靠后面多 sleep 3 秒              → 机器慢的时候不够，快的时候白等。
# 统一成：只认「type 是 page、url 以 http://127.0.0.1 开头」的那一项。
#
# 用法：. "$REPO/scripts/lib/wait-window.sh"
#   window_page_ready <CDP 端口>            只读一次；0 = 团队窗口页在，1 = 不在，2 = 调试口没应答
#   wait_window <CDP 端口> [最多秒] [间隔秒]  轮询到团队窗口页出现；0 = 等到了，1 = 超时
# 测试可以用 WAIT_WINDOW_CURL 换掉取 /json/list 的命令（它要原样打印 JSON）。

window_pages_json() {   # 打印调试口的页面清单；调试口没应答回空
  local port="$1"
  if [ -n "${WAIT_WINDOW_CURL:-}" ]; then "$WAIT_WINDOW_CURL" "http://127.0.0.1:$port/json/list" 2>/dev/null || true
  else curl -s --max-time 2 "http://127.0.0.1:$port/json/list" 2>/dev/null || true; fi
}

window_page_ready() {   # 0 = 团队窗口页在；1 = 应答了但没有；2 = 调试口没应答
  local port="$1" body
  body="$(window_pages_json "$port")"
  [ -n "$body" ] || return 2
  printf '%s' "$body" | python3 -c 'import json,sys
try:
    pages = json.load(sys.stdin)
except Exception:
    sys.exit(2)
sys.exit(0 if any(p.get("type") == "page" and str(p.get("url", "")).startswith("http://127.0.0.1") for p in pages) else 1)'
}

wait_window() {   # wait_window <CDP 端口> [最多秒=60] [间隔秒=0.5]
  local port="$1" limit="${2:-60}" step="${3:-0.5}" waited=0
  while :; do
    window_page_ready "$port" && return 0
    awk -v a="$waited" -v b="$limit" 'BEGIN { exit !(a < b) }' || return 1
    sleep "$step"; waited="$(awk -v a="$waited" -v b="$step" 'BEGIN { printf "%.2f", a + b }')"
  done
}