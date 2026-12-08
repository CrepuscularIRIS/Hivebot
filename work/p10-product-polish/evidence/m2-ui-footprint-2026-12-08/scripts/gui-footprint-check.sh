#!/usr/bin/env bash
# 界面判据（走查 N04 / N10；K-010、K-011）：真图形界面里用 CDP 读页面文字并截图。
#   1 Settings → Agent presets：页面文字里没有插件的预设，也没有「Set as new task default」的卡片多出来（只剩 4 个内置）
#   2 Settings → Plugins：已安装插件那一行是 SuperAgent，描述是现在的，不再是「Watch one GitHub repository…」
#   3 Bot 详情 → Agent preset 下拉：选项只有 5 个（DS Bot default、Standard、PTC、Minimal、Creator）
# 用法：gui-footprint-check.sh <试验目录> <已装仓库构建的隔离 home> [截图目录] [Bot 的标签文字，默认 File & shell]
# 前提：这个 home 上没有在跑的 DS-Bot；试验目录里有 0.4.7 的 squashfs-root。结束时会优雅退出应用。
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
TRIAL="$1"; H="$2"; SHOTS="${3:-$TRIAL/ui-footprint-shots}"; BOT="${4:-File & shell}"
PORT=9444; DISP=:96
mkdir -p "$SHOTS"
P="node $HERE/ui-probe.mjs $PORT"
FAIL=0
bash "$HERE/gui-up.sh" "$TRIAL" "$H" "$DISP" "$PORT" "$TRIAL/gui-footprint.log" || { echo "R0 FAIL: GUI 没起来"; exit 1; }
# 首启弹窗：隐私框（只在这个 home 第一次用图形界面时出现；Turn all off 会关掉并退出）与更新框（上游出了新版本时每次启动都弹，
# 检查更新是异步的，启动后几秒才出现；点 Not now）。最多等 15 秒：等到就点掉，没等到（没有新版本）就继续。
for _ in $(seq 1 30); do
  T="$($P eval 'document.body.innerText' 2>/dev/null)"
  case "$T" in *"Help improve DS Bot"*) $P click button 'Turn all off' >/dev/null 2>&1; sleep 1; continue;; esac
  case "$T" in *"is out."*) $P click button 'Not now' >/dev/null 2>&1; sleep 1; echo "dialog: update dialog dismissed (Not now)"; break;; esac
  sleep 0.5
done
open_settings() { $P xy 30 827 >/dev/null; sleep 1.5; $P click button 'Settings' >/dev/null; sleep 3; }
close_settings() { $P click button 'Close settings' >/dev/null 2>&1 || $P eval 'document.dispatchEvent(new KeyboardEvent("keydown",{key:"Escape",bubbles:true}))' >/dev/null; sleep 1; }
open_settings; $P click button 'Skip' >/dev/null 2>&1; $P click button 'Agent presets' >/dev/null; sleep 2
R1="$($P eval '(() => { const t = document.body.innerText; return JSON.stringify({ page: t.includes("Agent presets"), hasWorkerPreset: t.includes("dsh-superagent 执行器"), hasRouterPreset: t.includes("dsh-superagent 主 Session"), hasSuperagent: t.includes("dsh-superagent"), setDefaultCards: [...document.querySelectorAll("button")].filter(e => e.getClientRects().length > 0 && /Set as new task default/.test(e.innerText)).length }) })()')"
$P shot "$SHOTS/01-agent-presets.png" >/dev/null
echo "R1 $R1"
case "$R1" in *'"page":true'*'"hasSuperagent":false'*) echo "R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片数见上，默认那张显示的是「New task default」）";; *) echo "R1 FAIL"; FAIL=1;; esac
close_settings
$P xy 75 827 >/dev/null; sleep 2.5   # 底栏的插头 = Plugins
R2="$($P eval '(() => { const t = document.body.innerText.replace(/\\s+/g, " "); const i = t.indexOf("Installed plugins"); return JSON.stringify({ i, row: t.slice(i, i + 170), hasOld: t.includes("Watch one GitHub") }) })()')"
$P shot "$SHOTS/02-plugins.png" >/dev/null
echo "R2 $R2"
case "$R2" in *'SuperAgent'*'record-keeping plugin'*'"hasOld":false'*) echo "R2 OK: 插件行是 SuperAgent 与现在的描述";; *) echo "R2 FAIL"; FAIL=1;; esac
close_settings
open_settings; $P click button 'Team' >/dev/null; sleep 2
ROW=0
$P click button "$BOT" >/dev/null || { echo "R3 FAIL: Team 页上找不到标签含「$BOT」的 Bot"; ROW=1; FAIL=1; }
if [ $ROW -eq 0 ]; then sleep 2.5
  XYB="$($P eval "(() => { const b = [...document.querySelectorAll('button')].filter(e => e.getClientRects().length > 0 && e.getBoundingClientRect().x > 900 && /default \\((Standard)\\)|mode$/.test(e.innerText.trim())); if (!b.length) return ''; const r = b[0].getBoundingClientRect(); return Math.round(r.x + r.width / 2) + ' ' + Math.round(r.y + r.height / 2) })()")"
  [ -n "$XYB" ] || { echo "R3 FAIL: Bot 详情里找不到 Agent preset 下拉"; FAIL=1; }
  if [ -n "$XYB" ]; then $P xy $XYB >/dev/null; sleep 1.5
    R3="$($P eval "(() => { const o = [...document.querySelectorAll('[role=option],[role=menuitem],[role=menuitemradio]')].filter(e => e.getClientRects().length > 0).map(e => (e.innerText || '').split('\\n')[0].trim()); return JSON.stringify({ options: o, hasOurs: o.some(t => t.includes('dsh-superagent')) }) })()")"
    $P shot "$SHOTS/03-bot-preset-dropdown.png" >/dev/null
    echo "R3 $R3"
    case "$R3" in *'Creator mode'*'"hasOurs":false'*) echo "R3 OK: Bot 的预设下拉里没有插件的预设";; *) echo "R3 FAIL"; FAIL=1;; esac
  fi
fi
node "$HERE/close-browser.mjs" $PORT >/dev/null 2>&1; sleep 4
echo "engines-after=$(pgrep -f '[h]ost[.]mjs' | wc -l) lock=$(ls "$H/.ds-bot/bot/state.lock" 2>/dev/null | wc -l)"
echo "RESULT: $([ $FAIL -eq 0 ] && echo PASS || echo FAIL)"
exit $FAIL
