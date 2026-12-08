#!/usr/bin/env bash
# scripts/tests/headless-engine_test.sh —— 无界面起引擎（scripts/engine-host.mjs + scripts/lib/headless-engine.sh）的契约测试。
# 默认只测参数校验和 bash 函数（不起引擎，几秒跑完）；设了 DSBOT_APP_DIR（DS-Bot 的 resources/app）再起一次真引擎：
# 就绪 → 地址文件有带 token 的地址 → 停掉后进程、地址文件、state.lock 都不剩。
# 用法：bash scripts/tests/headless-engine_test.sh
#       DSBOT_APP_DIR=/tmp/dsbot-trial/squashfs-root/resources/app DSBOT_NODE=<DS-Bot 自带的 node> bash scripts/tests/headless-engine_test.sh
set -u
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
NODE=${DSBOT_NODE:-node}
pass=0; fail=0
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
# ok <描述> <命令…>          命令退出码 0 记通过
# ok_eval <描述> <bash 片段>  片段延后求值——里面的变量在执行时才展开（用单引号传）
ok() { local d=$1; shift; if "$@"; then pass=$((pass+1)); echo "ok      $d"; else fail=$((fail+1)); echo "FAIL    $d"; fi; }
ok_eval() { local d=$1; if eval "$2"; then pass=$((pass+1)); echo "ok      $d"; else fail=$((fail+1)); echo "FAIL    $d"; fi; }
# rc <参数…>：跑 launcher，退出码放 RC，输出放 $W/o
rc() { "$NODE" "$REPO/scripts/engine-host.mjs" "$@" >"$W/o" 2>&1; RC=$?; }

# 参数校验：--app、--home、--url-file 必填；目录不存在、端口不是数字都拒绝，退出码 2，且不产生任何文件
ok_eval "无参数：退出码 2 并打印用法" 'rc; [ "$RC" = 2 ] && grep -q "usage:" "$W/o"'
ok_eval "缺 --home：退出码 2" 'rc --app "$W" --url-file "$W/u.url"; [ "$RC" = 2 ]'
ok_eval "缺 --url-file：退出码 2" 'rc --app "$W" --home "$W/h"; [ "$RC" = 2 ]'
ok_eval "--app 目录不对：退出码 2" 'rc --app "$W/no-such-app" --home "$W/h" --url-file "$W/u.url"; [ "$RC" = 2 ] && grep -q "not found" "$W/o"'
ok_eval "--port 不是数字：退出码 2" 'rc --app "$REPO" --home "$W/h" --url-file "$W/u.url" --port abc; [ "$RC" = 2 ]'
ok_eval "不认识的参数：退出码 2" 'rc --app "$REPO" --home "$W/h" --url-file "$W/u.url" --bogus 1; [ "$RC" = 2 ]'
ok_eval "被拒绝的调用不留文件（没建 home、没写地址文件）" '[ ! -e "$W/u.url" ] && [ ! -e "$W/h" ]'

# bash 函数
ENGINE_LOG=$W/log; ENGINE_URLF=$W/u.url; ENGINE_NODE=$NODE; ENGINE_APP=$REPO
. "$REPO/scripts/lib/headless-engine.sh"
ok_eval "engine_stop_all：没起过引擎也返回 0（set -u 下）" 'engine_stop_all'
ok_eval "engine_stop：pid 不存在返回 0" 'engine_stop 999999'
sleep 60 & SP=$!
ok_eval "engine_stop：TERM 能停掉普通后台进程" 'engine_stop "$SP"; ! kill -0 "$SP" 2>/dev/null'
printf 'http://127.0.0.1:9/?token=x\n' > "$ENGINE_URLF"
ok_eval "engine_wait：地址连不上时返回 1 并清空 URL、PORT" '! engine_wait 1 && [ -z "$URL" ] && [ -z "$PORT" ]'

# 真引擎（可选）：DS-Bot 0.4.7 实测约 5 秒就绪、11 秒退出
if [ -n "${DSBOT_APP_DIR:-}" ]; then
  ENGINE_APP=$DSBOT_APP_DIR
  mkdir -p "$W/home"
  engine_start "$W/home"
  ok "真引擎：80 秒内就绪" engine_wait 40
  ok_eval "地址文件：带 token 的地址，权限 0600" 'grep -qE "^http://127\.0\.0\.1:[0-9]+/\?token=.+" "$ENGINE_URLF" && [ "$(stat -c %a "$ENGINE_URLF")" = 600 ]'
  ok_eval "日志里没有 token" '! grep -q "token=" "$ENGINE_LOG"'
  P=$(echo "$ENGINE_PIDS" | awk '{print $NF}')
  ok_eval "engine_stop：优雅退出，进程不剩" 'engine_stop "$P"; ! kill -0 "$P" 2>/dev/null'
  ok_eval "退出后地址文件、state.lock 都已清" '[ ! -e "$ENGINE_URLF" ] && [ ! -e "$W/home/.ds-bot/bot/state.lock" ]'
  ok_eval "退出码 0（不是被强杀）" 'grep -q "exited code=0" "$ENGINE_LOG"'
fi
echo "pass=$pass fail=$fail"
[ "$fail" = 0 ]