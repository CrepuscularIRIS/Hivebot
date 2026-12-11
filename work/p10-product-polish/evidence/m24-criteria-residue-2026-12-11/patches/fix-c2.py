"""第 37 轮实现第二段：K-073（界面核对先等页面文字）、K-069（中位数排序）、K-072 ②③（默认群名、注释）。"""
import sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/"
M3, M1, M2 = E + "m3-soak-20-2026-12-08/scripts/", E + "m1-main-path-2026-12-09/scripts/", E + "m2-ui-footprint-2026-12-08/scripts/"
def patch(rel, pairs):
    p = R / rel; s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        c = s.count(old); assert c == 1, (rel, c, old[:70]); s = s.replace(old, new)
    print("ok", rel, len(pairs))
    if WRITE: p.write_text(s, encoding="utf-8")

# ---- K-073 ----
patch(M2 + "gui-footprint-check.sh", [
    ('. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || {',
     '# 等页面文字出现的函数（K-073）：读页面文字之前先等那一段出现，不再等固定秒数、只读一次\n'
     '. "$REPO/scripts/lib/page-wait.sh" 2>/dev/null; declare -F page_wait_text >/dev/null || { echo "gui-footprint-check.sh：取不到 $REPO/scripts/lib/page-wait.sh，或者里面没有 page_wait_text 函数，什么都没起（退出码 2）" >&2; exit 2; }\n'
     '. "$REPO/scripts/lib/xvfb.sh" 2>/dev/null; declare -F xvfb_reap_pidfile >/dev/null || {'),
    ("open_settings; $P click button 'Skip' >/dev/null 2>&1; $P click button 'Agent presets' >/dev/null; sleep 2\n",
     "# 页面切过去要一点时间（负载高的时候超过 2 秒也有）：等到页面文字里出现这一页的标题再读。没等到也照常判（R1 自己看 page 在不在）\n"
     "open_settings; $P click button 'Skip' >/dev/null 2>&1; $P click button 'Agent presets' >/dev/null; page_wait_text 15 \"Agent presets\" $P || echo \"注意：15 秒内预设页的文字还没有出现（下面照常判）\"\n"),
    ('$P xy 75 827 >/dev/null; sleep 2.5   # 底栏的插头 = Plugins\n',
     '$P xy 75 827 >/dev/null; page_wait_text 15 "Installed plugins" $P || echo "注意：15 秒内 Plugins 页的文字还没有出现（下面照常判）"   # 底栏的插头 = Plugins\n'),
])

# ---- K-069 ----
patch(M3 + "soak-wait.mjs", [
    ("// 等这几个 Bot 的会话尾加载出来（latestTurn 和 preview 都有值）。没等到 -1\n",
     "// 一组数的中位数（排序后取中间一个；偶数个取中间两个的平均；空的是 0）。K-069：soak.mjs 原来取的是按时间顺序排在中间的那一个\n"
     "export const median = (arr) => {\n  const a = arr.filter((x) => Number.isFinite(x)).sort((p, q) => p - q)\n  const n = a.length\n  return n ? (n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2) : 0\n}\n\n"
     "// 等这几个 Bot 的会话尾加载出来（看 lastAt 在不在；latestTurn、preview 空会话可以没有）。没等到 -1\n"),
    ("//   replied = true  —— 它的新回话落进了会话（lastBotAt 比 before.replyAt 晚）。正常回话、报错卡都走这一种；\n"
     "//   replied = false —— 它干过活（读到过「忙」）并且界面上的末条换了，但没有新的回话条目；\n",
     "//   replied = true  —— 它的新回话落进了会话（lastBotAt 比 before.replyAt 晚）。\n"
     "//   replied = false —— 它干过活（读到过「忙」）并且界面上的末条换了，但没有新的回话条目：这一轮结束了却没有回话\n"
     "//                       （末条是我们发的那句，或者别的不是回话的条目）。这一种是照读数写的，没有在真引擎上对照过源码：\n"
     "//                       第 36 轮只读审查指出，按 parts.js 读报错卡不是会话条目、不会换末条——模型服务不通时要等满上限才判不过（K-072）；\n"),
])
patch(M3 + "soak.mjs", [
    ("import { botOf, lastTurn, replyAt, waitIdle, waitReplied, waitTails, waitTurn } from './soak-wait.mjs'\n",
     "import { botOf, lastTurn, median, replyAt, waitIdle, waitReplied, waitTails, waitTurn } from './soak-wait.mjs'\n"),
    ("  const med = (arr) => (arr.length ? arr[Math.floor(arr.length / 2)] : 0)\n", ""),
    ("  const first = med(normal.slice(0, half)), last = med(normal.slice(-half))\n",
     "  // 中位数要排序（K-069：以前取的是按时间顺序排在中间的那一个）\n  const first = median(normal.slice(0, half)), last = median(normal.slice(-half))\n"),
    ("ms(med(normal))", "ms(median(normal))"),
])

# ---- K-072 ② ----
patch(M1 + "main-path-walk.sh", [
    ("  # 群名取窗口标题（mp-hands 等到标题就是新群为止，K-068）。等不到时 title 是空的：记一条不过，群名交给会话证据脚本自己认\n",
     "  # 群名取窗口标题（mp-hands 等到标题就是新群为止，K-068）。等不到时 title 是空的：记一条不过——走查在下一个检查点就停，\n"
     "  # 不会带着猜的群名去找证据（第 37 轮，K-072：这里原来还留着一行基线的默认群名，和说明对不上）\n"),
    ("；群名交给会话证据脚本自己认\"; fi\n", "；走查到这里就停，不带着猜的群名去找证据\"; fi\n"),
    ('[ -n "$GROUP" ] || GROUP="You, Chief, $BOT"\n', ""),
])
print("done")
