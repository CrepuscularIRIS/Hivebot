#!/usr/bin/env bash
# scripts/lib/wait-window.sh —— 等 DS-Bot 的「团队窗口页」（p10 第 29 轮，K-053）。
#
# 为什么要有它：DS-Bot 的窗口起来时，调试口的 /json/list 里先出现的是启动窗口（标题 DS Bot；0.4.7 上地址是 file:///…/squashfs-root/…，
# 也可能是 data: 或 about:blank），两秒多后才是团队窗口页（地址 http://127.0.0.1:<端口>/）。以前各份判据的等法不一样：
#   - grep '"page"'                  → 启动窗口一出现就往下走（探针连到启动窗口上，一路 ERR no page）；
#   - grep '127.0.0.1'                → 列表里每一项的 webSocketDebuggerUrl 本来就是 ws://127.0.0.1:…，条件永远成立；
#   - 靠后面多 sleep 3 秒              → 机器慢的时候不够，快的时候白等。
# 统一成：只认「type 是 page、地址是 http://127.0.0.1 加可选的端口再加 /」的那一项（主机必须就是 127.0.0.1）。
#
# 用法：. "$REPO/scripts/lib/wait-window.sh" —— 取不到这个文件时调用方必须当场退出（exit 2），不能接着起界面。
#   window_page_ready <CDP 端口>                      只读一次；0 = 团队窗口页在，1 = 调试口应答了但没有，
#                                                     2 = 调试口没应答，或答的不是页面清单
#   wait_window <CDP 端口> [最多秒=60] [间隔秒=0.5]     按墙钟轮询到团队窗口页出现（每次取清单的时间算在时限里）；
#                                                     0 = 等到了，1 = 到时限没等到，2 = 参数或配置不对（立刻返回；调用方按「用不了」处理，不要当成没等到）
#   wait_any_page <CDP 端口> [最多秒=8] [间隔秒=0.5]    等调试口上出现任何一个 page（启动窗口就算）。只在判「AppImage 到底起没起」
#                                                     （装了 FUSE 的机器直接运行那条路）时用，用的时候写明原因；连探针之前不要拿它当「窗口好了」。
#   测试可以用 WAIT_WINDOW_CURL 换掉取 /json/list 的命令：值必须是一个可执行文件的路径（不带参数），否则报错、返回 2。
#   只在 Linux 上用（要 GNU date 的 %N）。

_wait_curl_ok() {   # WAIT_WINDOW_CURL 设了的话，它必须是一个可执行文件
  [ -n "${WAIT_WINDOW_CURL:-}" ] || return 0
  { [ -f "$WAIT_WINDOW_CURL" ] && [ -x "$WAIT_WINDOW_CURL" ]; } && return 0
  printf 'wait-window：WAIT_WINDOW_CURL 必须是一个可执行文件的路径（不带参数），收到的是「%s」。\n' "$WAIT_WINDOW_CURL" >&2
  return 2
}

_pages_match() {   # $1 = 端口；$2 = team（只认团队窗口页）或 any（任何 page）。返回值同 window_page_ready
  local port="$1" what="$2" body
  _wait_curl_ok || return 2
  case "$port" in ''|*[!0-9]*) printf 'wait-window：端口要是不带正负号的整数（收到「%s」）。\n' "$port" >&2; return 2;; esac
  if [ -n "${WAIT_WINDOW_CURL:-}" ]; then body="$("$WAIT_WINDOW_CURL" "http://127.0.0.1:$port/json/list" 2>/dev/null)" || body=''
  else body="$(curl -s --max-time 2 "http://127.0.0.1:$port/json/list" 2>/dev/null)" || body=''; fi
  [ -n "$body" ] || return 2
  printf '%s' "$body" | WAIT_WINDOW_WANT="$what" python3 -c 'import json, os, re, sys
TEAM = re.compile(r"http://127\.0\.0\.1(?::[0-9]*)?/")
def main():
    try:
        pages = json.load(sys.stdin)
    except Exception:
        return 2    # 不是 JSON（比如一行 HTML 的 404）
    if not isinstance(pages, list) or not all(isinstance(p, dict) for p in pages):
        return 2    # 是 JSON，但不是页面清单（比如 {"error": "No such target"} 或 ["x"]）
    for p in pages:
        if p.get("type") != "page":
            continue
        if os.environ.get("WAIT_WINDOW_WANT") == "any" or TEAM.match(str(p.get("url", ""))):
            return 0
    return 1
sys.exit(main())'
}

window_page_ready() { _pages_match "$1" team; }
any_page_ready() { _pages_match "$1" any; }

_wait() {   # _wait <判读函数> <端口> <最多秒> <间隔秒>
  local fn="$1" port="$2" limit="$3" step="$4" lim_ms step_ms t0
  _wait_curl_ok || return 2
  case "$port" in ''|*[!0-9]*) printf 'wait-window：端口要是不带正负号的整数（收到「%s」）。\n' "$port" >&2; return 2;; esac
  if ! [[ "${limit}" =~ ^[0-9]+([.][0-9]*)?$|^[.][0-9]+$ ]] || ! [[ "${step}" =~ ^[0-9]+([.][0-9]*)?$|^[.][0-9]+$ ]]; then
    printf 'wait-window：最多秒和间隔秒要是不小于 0 的数（收到「%s」「%s」）。\n' "$limit" "$step" >&2
    return 2
  fi
  lim_ms="$(awk -v a="$limit" 'BEGIN { printf "%.0f", a * 1000 }')"
  step_ms="$(awk -v a="$step" 'BEGIN { printf "%.0f", a * 1000 }')"
  if [ "$step_ms" -lt 1 ]; then printf 'wait-window：间隔秒太小（收到「%s」，至少 0.001 秒）。\n' "$step" >&2; return 2; fi
  t0="$(date +%s%N)"
  while :; do
    "$fn" "$port" && return 0
    [ $(( ($(date +%s%N) - t0) / 1000000 )) -lt "$lim_ms" ] || return 1
    sleep "$step"
  done
}

wait_window() { _wait window_page_ready "${1:-}" "${2:-60}" "${3:-0.5}"; }
wait_any_page() { _wait any_page_ready "${1:-}" "${2:-8}" "${3:-0.5}"; }
