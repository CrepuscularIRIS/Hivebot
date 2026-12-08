#!/usr/bin/env bash
# 启动竞态：引擎起来后隔多久发的话才会被插件记账。用法：startup-race.sh <home> <state dir> <url 文件> <日志> <间隔>
set -u
H=$1; S=$2; URF=$3; LOG=$4; SPEC=$5
T=/tmp/bot-demo-047; export REPO=/home/lingxufeng/bot
export DSH_LITELLM_API_KEY=$(python3 -c "import re;print(re.search(r'^LITELLM_MASTER_KEY[ ]*=(.*)$',open('$REPO/app/ui/.env').read(),re.M).group(1).strip().strip(chr(34)+chr(39)))")
export ENGINE_NODE=$T/squashfs-root/resources/primary-runtime/dependencies/node/bin/node ENGINE_APP=$T/squashfs-root/resources/app ENGINE_URLF=$URF ENGINE_LOG=$LOG
. $REPO/scripts/lib/headless-engine.sh
ENGINE_PIDS=""
engine_start $H; engine_wait 45 || { echo "engine not up"; exit 1; }
node $T/startup-race.mjs $URF $SPEC
sleep 25
python3 - "$S" <<'EOF'
import sqlite3, sys, json
c = sqlite3.connect('file:' + sys.argv[1] + '/orchestrator.sqlite?mode=ro', uri=True)
rows = [(json.loads(v).get('meta', {}).get('message'), json.loads(v).get('text', '')) for (v,) in c.execute('select value from trigger order by rowid')]
hits = [t for _, t in rows if 'startup-race probe' in t]
print('recorded probes:', sorted(hits, key=lambda t: int(t.split('+')[1].split('ms')[0])))
EOF
engine_stop_all
echo "engines=$(pgrep -f '[e]ngine-host[.]mjs' | wc -l)"
