set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp; WS=$H/.ds-bot/bot/workspace
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
R=$($PROBE ready 60000); CH=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["chief"])'); WK=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
echo "A: 在 Chief 的聊天里说一句话（不提 W3）: paused=$($PROBE paused-count) busy=$($PROBE busy $WK)"
$PROBE send "$CH" "What is the team's status right now? Answer in one short sentence." | cut -c1-120
for i in $(seq 1 30); do sleep 2; n=$($PROBE paused-count); b=$($PROBE busy $WK); [ "$n" = 0 ] && echo "A: 第 $((i*2)) 秒 paused 变 0（worker busy=$b）" && break; done
echo "A 之后: paused=$($PROBE paused-count) busy=$($PROBE busy $WK) 文件=$(ls $WS/crash-1796845514.txt 2>/dev/null | wc -l) chief=$($PROBE chief | cut -c1-260)"