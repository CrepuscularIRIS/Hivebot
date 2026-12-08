#!/usr/bin/env bash
# 升级场景：旧版本（a6e2ed46，还会给本地消息开评估）在评估进行中被退出，升级到 <新源码> 并重启后，多久把这条评估重新判掉。
# 用法：stale-eval.sh <新插件源码目录> <标签>
set -u
NEW=$1; TAG=$2
T=/tmp/bot-demo-047; REPO=/home/lingxufeng/bot; APP=$T/squashfs-root/resources/app
H=$T/home-stale-$TAG; S=$T/sa-state-stale-$TAG; OLD=$T/mut-old
export DSH_LITELLM_API_KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY[ ]*=(.*)$',open('$REPO/app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)+chr(39)))")
evals() { python3 -c "import sqlite3; c=sqlite3.connect('file:$S/orchestrator.sqlite?mode=ro',uri=True); print(sum(1 for (v,) in c.execute('select value from thread') if chr(34)+'evaluating'+chr(34) in v))" 2>/dev/null || echo "?"; }
disp() { python3 -c "import sqlite3; c=sqlite3.connect('file:$S/orchestrator.sqlite?mode=ro',uri=True); print(c.execute('select count(*) from disposition').fetchone()[0])" 2>/dev/null || echo "?"; }
if [ ! -f $OLD/app/superagent/lib/index.js ]; then
  rm -rf $OLD; mkdir -p $OLD
  git -C $REPO archive a6e2ed46 app/superagent | tar -x -C $OLD
  ln -s $REPO/app/superagent/node_modules $OLD/app/superagent/node_modules
  (cd $OLD/app/superagent && pnpm -s build > $OLD/build.log 2>&1) || { tail -n 5 $OLD/build.log; exit 1; }
fi
rm -rf "$H" "$S"; mkdir -p "$H"
export REPO ENGINE_NODE=$T/squashfs-root/resources/primary-runtime/dependencies/node/bin/node ENGINE_APP=$APP ENGINE_URLF=$T/engine-stale-$TAG.url ENGINE_LOG=$T/host-stale-$TAG.log
. $REPO/scripts/lib/headless-engine.sh
ENGINE_PIDS=""
engine_start $H
for i in $(seq 1 40); do [ -f $H/.ds-bot/profiles/ds-bot/cordis.patch.yml ] && break; sleep 2; done
engine_stop_all
$REPO/scripts/dsbot-provision/provision.sh $H --app-dir $APP --state-dir $S --superagent-src $OLD/app/superagent > $T/stale-old-provision-$TAG.out 2>&1 || { tail -n 8 $T/stale-old-provision-$TAG.out; exit 1; }
ENGINE_PIDS=""; engine_start $H; engine_wait 45 || { echo "engine not up"; exit 1; }
node $T/stale-eval.mjs make $ENGINE_URLF || { engine_stop_all; exit 1; }
for i in $(seq 1 200); do [ "$(evals)" = "1" ] && break; sleep 0.05; done
echo "evaluating (in flight, old build)=$(evals) after ~$((i*50))ms"
engine_stop_all
echo "evaluating left in db after old build exited=$(evals) dispositions=$(disp)"
[ "$(evals)" = "1" ] || { echo "no stale eval; stop"; exit 1; }
$REPO/scripts/dsbot-provision/provision.sh $H --app-dir $APP --state-dir $S --superagent-src $NEW > $T/stale-new-provision-$TAG.out 2>&1 || { tail -n 8 $T/stale-new-provision-$TAG.out; exit 1; }
grep -E 'installed|up to date' $T/stale-new-provision-$TAG.out | head -n 2
D0=$(disp); T0=$(date +%s%3N)
ENGINE_PIDS=""; engine_start $H; engine_wait 45 || { echo "engine not up"; exit 1; }
T1=$(date +%s%3N)
for i in $(seq 1 1500); do [ "$(evals)" = "0" ] && break; sleep 0.1; done
T2=$(date +%s%3N)
echo "stale eval re-judged: $((T2-T1))ms after engine up (http ready $((T1-T0))ms after start); evaluating=$(evals) dispositions $D0 -> $(disp)"
# 先等 Chief 空下来（DS-Bot 给每个 Bot 排队：它忙着时，后发的话要等这一轮说完才进会话，插件也就晚看到——那是 DS-Bot 的行为，不是插件的）
for i in $(seq 1 240); do
  busy=$(node $T/bot-idle.mjs $ENGINE_URLF 2>/dev/null || echo busy)
  [ "$busy" = "idle" ] && break; sleep 0.5
done
echo "chief idle after $((i*500))ms (busy=$busy)"
D1=$(disp); T3=$(date +%s%3N)
node $T/stale-eval.mjs after $ENGINE_URLF
for i in $(seq 1 150); do [ "$(disp)" != "$D1" ] && break; sleep 0.1; done
echo "new message after restart recorded in $(( $(date +%s%3N) - T3 ))ms (dispositions $D1 -> $(disp))"
python3 -c "import sqlite3; c=sqlite3.connect('file:$S/orchestrator.sqlite?mode=ro',uri=True); print('  decisions in db:', c.execute('select count(*) from decision').fetchone()[0]); [print('  decision', v[:230]) for (v,) in c.execute('select value from decision order by rowid desc limit 3')]"
engine_stop_all
echo "engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)"
