set -u
export HIVEBOT_REPO=/tmp/bot-wt/r25
P=$HIVEBOT_REPO/work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts
G=$HIVEBOT_REPO/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs
H=/tmp/dsbot-trial-049/home-fresh; CDP=9447; S=/tmp/r25/exp; WS=$H/.ds-bot/bot/workspace
PROBE="timeout 120 node $P/crash-probe.mjs $CDP"
R=$($PROBE ready 60000); CH=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["chief"])'); WK=$(printf '%s' "$R" | python3 -c 'import json,sys;print(json.load(sys.stdin)["worker"])')
node $G $CDP eval - "(()=>{const b=document.querySelector('button.bt-row[aria-label=Chief]'); if(b){b.click(); return 'opened Chief'} return 'no Chief row'})()" | cut -c1-100; sleep 2
echo "--- Chief 上一条回答的全文（标题 + 正文）"; node $G $CDP eval - "JSON.stringify({h:[...document.querySelectorAll('h1,h2,h3')].map(e=>(e.innerText||'').trim()).filter(Boolean).slice(-2), tail:(document.body.innerText||'').trim().split(/\\n+/).slice(-10).map(s=>s.slice(0,400))})" | cut -c1-2600
echo "C: 请 Chief 取消 #W3 再重派（paused=$($PROBE paused-count)）"
$PROBE send "$CH" "Cancel work #W3, then delegate exactly the same task to TEAM_TOOLS again as a new work item (same steps and the same file name). Do not do it yourself." | cut -c1-80
T0=$(date +%s); for i in $(seq 1 75); do sleep 2; n=$($PROBE paused-count); [ -e $WS/crash-1796845514.txt ] && grep -qi done $WS/crash-1796845514.txt && echo "C: 第 $(( $(date +%s) - T0 )) 秒结果文件落盘（paused=$n）" && break; done
echo "C 之后: paused=$($PROBE paused-count) 文件=$(ls $WS/crash-1796845514.txt 2>/dev/null | wc -l) 内容=$(cat $WS/crash-1796845514.txt 2>/dev/null | head -c 20)"
echo "chief: $($PROBE chief | cut -c1-400)"
node $G $CDP shot - $S/e4-after-cancel-redelegate.png >/dev/null 2>&1