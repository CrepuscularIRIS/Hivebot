#!/usr/bin/env python3
"""第 37 轮第二批实现（K-073 余下三处、K-074）：
  gui-footprint-check.sh：开、关设置窗等到为止；R1 等预设卡片画出来、卡片数至少 1 才算过；R2 等我们那一行画出来；
  main-path-walk.sh：收尾只在这个脚本起过应用之后才等它退。
用法：python3 fix-c5.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
FOOT = ROOT / "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
WALK = ROOT / "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
L = FOOT.read_text(encoding="utf-8").split("\n")


def one(prefix):
    hit = [i for i, l in enumerate(L) if l.startswith(prefix)]
    assert len(hit) == 1, (prefix, hit)
    return hit[0]


# ---- 开、关设置窗 ----
i = one("open_settings() {")
j = one("# 打开设置窗的 Team 页")
assert j - i == 2, (i, j)
# 三条等待的表达式放在 bash 的双引号里：JS 的字符串用单引号，aria-label 的双引号转义。
WAIT_MENU = r'''    page_wait_eval 3 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && (e.innerText || e.getAttribute(\"aria-label\") || '').trim() === 'Settings') ? 'menu' : '')()" $P >/dev/null 2>&1 && break'''
WAIT_NAV = r'''  page_wait_eval 15 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && (e.innerText || e.getAttribute(\"aria-label\") || '').trim() === 'Team') ? 'yes' : '')()" $P >/dev/null 2>&1 || echo "注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）"'''
WAIT_CLOSE = r'''  page_wait_eval 15 "(() => [...document.querySelectorAll('button')].some(e => e.getClientRects().length > 0 && (e.innerText || e.getAttribute(\"aria-label\") || '').trim() === 'Close settings') ? '' : 'closed')()" $P >/dev/null 2>&1 || echo "注意：15 秒内设置窗还没有关（下面照常判）"'''
L[i:j] = [
    "# 开、关设置窗都等到为止（K-073）。原来是点左下角、sleep 1.5、点 Settings、sleep 3，关的时候 sleep 1：机器慢的时候设置窗还没开就去点下一项、",
    "#   读 R1 了，或者还没关就去点底栏的插件图标。",
    "#   左下角那个钮每点一次，菜单开或关一次：所以先等菜单里的 Settings 出现（最多 3 秒），没出现再点一次，最多 8 轮。",
    "open_settings() {",
    "  local i",
    "  for i in $(seq 1 8); do",
    "    $P xy 30 827 >/dev/null",
    WAIT_MENU,
    "  done",
    "  $P click button 'Settings' >/dev/null 2>&1",
    "  # 设置窗的左栏画出来（Team 那一项在）才算打开",
    WAIT_NAV,
    "}",
    "# 关：点右上角的叉（Close settings），不行就按 Esc；等到那个钮不见了才算关了（最多 15 秒）",
    "close_settings() {",
    "  $P click button 'Close settings' >/dev/null 2>&1 || $P eval 'document.dispatchEvent(new KeyboardEvent(\"keydown\",{key:\"Escape\",bubbles:true}))' >/dev/null",
    WAIT_CLOSE,
    "}",
]
# ---- R1 ----
i = one("open_settings; $P click button 'Skip'")
L[i] = ('open_settings; $P click button \'Skip\' >/dev/null 2>&1; $P click button \'Agent presets\' >/dev/null; '
        'page_wait_text 15 "New task default" $P || echo "注意：15 秒内预设页的卡片还没有画出来（下面照常判）"')
L.insert(i, "# 页面切过去要一点时间：等到预设页的卡片画出来（带「New task default」的那张在）再读。没等到也照常判（R1 自己看卡片数）。")
i = one("# 页面切过去要一点时间（负载高的时候超过 2 秒也有）")
del L[i]
i = one("case \"$R1\" in")
assert L[i].endswith(";; esac") and L[i].count(";; ") == 2, L[i][-40:]   # 原来是写在一行里的
L[i:i + 1] = [
    "# 「文字里没有插件的预设」在卡片画出来之前不算数：带「Set as new task default」的卡片至少要有一张。",
    "#   （第一版等的是左栏就有的「Agent presets」——设置窗一开它就在，等于没等。）",
    r'''R1CARDS="$(printf '%s' "$R1" | sed -n 's/.*"setDefaultCards":\([0-9]*\).*/\1/p')"''',
    "case \"$R1\" in *'\"page\":true'*'\"hasSuperagent\":false'*)",
    r'''  if [ "${R1CARDS:-0}" -ge 1 ]; then echo "R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片 $R1CARDS 张；默认那张显示的是「New task default」）"''',
    r'''  else echo "R1 FAIL: 预设页的卡片还没有画出来（带「Set as new task default」的卡片 0 张）——卡片没画出来的时候文字里当然没有插件的预设，这句话不算数"; FAIL=1; fi ;;''',
    r'''  *) echo "R1 FAIL"; FAIL=1;;''',
    "esac",
]
# ---- R2 ----
i = one('$P xy 75 827 >/dev/null; page_wait_text 15 "Installed plugins" $P')
L[i] = ('$P xy 75 827 >/dev/null; page_wait_text 15 "record-keeping plugin" $P || echo "注意：15 秒内 Plugins 页还没有画出我们那一行（下面照常判）"   # 底栏的插头 = Plugins')
L.insert(i, "# 插件页的标题和筛选按钮比列表先出来（PR #66 合并后回测那一遍的截图里，列表那块还是 Loading…）：等到我们那一行的描述出现再读。没等到也照常判")
FOOT_NEW = "\n".join(L)

# ---- main-path-walk.sh 的收尾 ----
w = WALK.read_text(encoding="utf-8")
OLD = r'''cleanup() {
  if [ "$APP_UP" = 1 ] && [ -n "$(app_pids)" ]; then hands close >/dev/null 2>&1; fi
  wait_gone || printf '  NOTE 收尾：还有应用或引擎进程没退干净（app: %s | engine: %s）\n' "$(app_pids)" "$(engine_pids)" >&2
'''
NEW = r'''cleanup() {
  # 只在这个脚本起过应用之后才等它退（第 37 轮，K-074）：参数不对、前提不成立被拒的时候什么都没起，不等。
  #   以前这里等的是全机器当前用户的应用和引擎（最多 40 秒）——别的套件同时在跑时白等一遍，还报「没退干净」。
  if [ "$APP_UP" = 1 ]; then
    [ -n "$(app_pids)" ] && hands close >/dev/null 2>&1
    wait_gone || printf '  NOTE 收尾：还有应用或引擎进程没退干净（app: %s | engine: %s）\n' "$(app_pids)" "$(engine_pids)" >&2
  fi
'''
assert w.count(OLD) == 1, w.count(OLD)
WALK_NEW = w.replace(OLD, NEW)
for text in (FOOT_NEW, WALK_NEW):
    assert "¤" not in text
print("ok")
if WRITE:
    FOOT.write_text(FOOT_NEW, encoding="utf-8")
    WALK.write_text(WALK_NEW, encoding="utf-8")
    print("written")
