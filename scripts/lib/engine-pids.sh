#!/usr/bin/env bash
# engine_pids —— 认出这台机器上当前用户的 DS-Bot 引擎进程（host.mjs），只打印进程号，空格隔开；没有就什么都不打印。
# 两道筛：命令行里有 resources/app/src/host.mjs；进程名又像 node。进程名有两种（2026-12-10 第 35 轮由验收子代理查实，K-063）：
#   node        系统 node 起的引擎
#   MainThread  DS-Bot 0.4.7 自带的 node（v24）在 Linux 上给主线程起的名字
# 第 35 轮之前三份判据脚本里各有一份这个函数，都只认 node——所以 0.4.7 上「引擎退干净了」那一半检查一直是空的。
# 用法：. "$REPO/scripts/lib/engine-pids.sh"; declare -F engine_pids >/dev/null || exit 2；然后 engine_pids
engine_pids() {
  local p
  for p in $(pgrep -u "$(id -u)" -f 'resources/app/src/host[.]mjs' 2>/dev/null); do
    case "$(ps -o comm= -p "$p" 2>/dev/null)" in node|MainThread) printf '%s ' "$p" ;; esac
  done
}
