#!/usr/bin/env bash
# engine_pids —— 认出这台机器上当前用户的 DS-Bot 引擎进程（host.mjs），只打印进程号，空格隔开；没有就什么都不打印。
# 两道筛：命令行里有 resources/app/src/host.mjs；进程名又像 node。进程名有两种（2026-12-10 第 35 轮由验收子代理查实，K-063）：
#   node        系统 node 起的引擎
#   MainThread  DS-Bot 0.4.7 自带的 node（v24）在 Linux 上给主线程起的名字
# 第 35 轮之前三份判据脚本里各有一份这个函数，都只认 node——所以 0.4.7 上「引擎退干净了」那一半检查一直是空的。
# 用法：. "$REPO/scripts/lib/engine-pids.sh"; declare -F engine_pids >/dev/null || exit 2；然后
#   engine_pids              这台机器上当前用户的所有引擎
#   engine_pids <home 目录>  只数在这个 home 上起的：host.mjs 进程环境里的 DSH_HOME 指向 <home 目录>/.ds-bot 的（第 38 轮，K-078）。
#                            同一台机器上别的 home 的引擎不算。两边都先过 readlink -f：符号链接、末尾斜杠、相对路径都算命中。
#                            只认 Linux 的 /proc；读不到某个进程的环境就跳过它。数「自己起的引擎退没退干净」时用这一种。
engine_pids() {
  local p want eh
  if [ -n "${1:-}" ]; then want="$(readlink -f -- "$1/.ds-bot" 2>/dev/null || printf '%s/.ds-bot' "$1")"; fi
  for p in $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do
    case "$(ps -o comm= -p "$p" 2>/dev/null)" in node|MainThread) ;; *) continue ;; esac
    if [ -n "${want:-}" ]; then
      eh="$(tr '\0' '\n' < "/proc/$p/environ" 2>/dev/null | sed -n 's/^DSH_HOME=//p' | head -n 1)"
      [ -n "$eh" ] || continue
      [ "$(readlink -f -- "$eh" 2>/dev/null || printf '%s' "$eh")" = "$want" ] || continue
    fi
    printf '%s ' "$p"
  done
}
