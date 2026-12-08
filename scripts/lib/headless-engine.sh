# scripts/lib/headless-engine.sh —— 无界面起 / 等 / 停 DS-Bot 引擎的 bash 函数。
# 被 scripts/fresh-boot.sh 和 scripts/win-package/verify-overlay-linux.sh source；引擎进程由 scripts/engine-host.mjs 拉
# （同 DS-Bot 桌面壳的方式：DSH_HOME、cwd、HOME 都由它定，带 token 的地址经 IPC 回来写进地址文件）。
# 调用方先设：REPO（仓库根）、ENGINE_NODE（DS-Bot 自带的 node）、ENGINE_APP（resources/app）、
#             ENGINE_URLF（地址文件）、ENGINE_LOG（引擎输出日志）。
# 变量：ENGINE_PIDS（本次 shell 里 engine_start 起过的 pid，空格分隔）；engine_wait 成功后放 URL、PORT。
ENGINE_PIDS="${ENGINE_PIDS:-}" # 调用方可能开着 set -u：这里先给个空值

# engine_start <home>：起引擎，后台运行；pid 记进 ENGINE_PIDS
engine_start() {
  rm -f "$ENGINE_URLF"
  setsid nohup "$ENGINE_NODE" "$REPO/scripts/engine-host.mjs" --app "$ENGINE_APP" --home "$1" --url-file "$ENGINE_URLF" >> "$ENGINE_LOG" 2>&1 < /dev/null &
  ENGINE_PIDS="$ENGINE_PIDS $!"
}

# engine_wait <最多等几次，每次 2 秒>：等地址文件出现且端口连得上。成功返回 0 并设 URL、PORT；超时返回 1（两者清空）
engine_wait() {
  URL=""; PORT=""
  for _ in $(seq 1 "$1"); do
    URL=$(head -n 1 "$ENGINE_URLF" 2>/dev/null)
    PORT=$(printf '%s' "$URL" | grep -oE ':[0-9]+' | head -n 1 | tr -d ':')
    if [ -n "$PORT" ] && curl -s -o /dev/null -w '%{http_code}' --max-time 3 "http://127.0.0.1:$PORT/" 2>/dev/null | grep -qE '^(30|40)'; then return 0; fi
    sleep 2
  done
  URL=""; PORT=""
  return 1
}

# engine_alive <pid>：进程在，且不是已经退出等回收的僵尸
engine_alive() { [ -d "/proc/$1" ] && [ "$(awk '/^State:/{print $2}' "/proc/$1/status" 2>/dev/null)" != "Z" ]; }

# engine_stop <pid>：先 TERM（= 用户退出应用：引擎自己收尾、清 state.lock），15 秒不退再杀整个进程组（setsid 后组号 = pid）
engine_stop() {
  engine_alive "$1" || return 0
  kill -TERM "$1" 2>/dev/null
  for _ in $(seq 1 15); do engine_alive "$1" || return 0; sleep 1; done
  kill -9 -- "-$1" 2>/dev/null
  sleep 1
}

# engine_stop_all：停掉本 shell 里 engine_start 起的、还活着的引擎，并清地址文件
engine_stop_all() {
  for p in $ENGINE_PIDS; do engine_stop "$p"; done
  rm -f "$ENGINE_URLF"
}
