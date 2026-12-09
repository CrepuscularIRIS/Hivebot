set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; WS=$H/.ds-bot/bot/workspace
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
R=$($PROBE ready 60000); CH=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["chief"])'); WK=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
for _ in $(seq 1 20); do a=$($PROBE activity "$CH"); case "$a" in undefined|idle*|none) break;; esac; sleep 2; done
echo "A2: 明确请 Chief 续做 #W3（之前 paused=$($PROBE paused-count)）"
$PROBE send "$CH" "Please resume work #W3 now: have TEAM_TOOLS finish it as originally specified. Do not create a new work item for it." | cut -c1-80
T0=$(date +%s); for i in $(seq 1 60); do sleep 2; n=$($PROBE paused-count); [ -e $WS/crash-1796845514.txt ] && grep -qi done $WS/crash-1796845514.txt && echo "A2: 第 $(( $(date +%s) - T0 )) 秒结果文件落盘（paused=$n）" && break; done
echo "A2 之后: paused=$($PROBE paused-count) busy=$($PROBE busy $WK) 文件=$(ls $WS/crash-1796845514.txt 2>/dev/null | wc -l)"
echo "chief: $($PROBE chief | cut -c1-420)"