"""第 36 轮文档补丁（第二段）"""
import re, sys
from pathlib import Path
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv
exec(open("/tmp/r36-run/readings.py").read())
R = Path(sys.argv[1]); WRITE = "--write" in sys.argv

def patch(rel, pairs, extra=()):
    p = R / rel
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert s.count(old) == 1, (rel, s.count(old), old[:50])
        s = s.replace(old, new)
    for fn in extra: s = fn(s)
    print("ok", rel, len(pairs) + len(extra))
    if WRITE: p.write_text(s, encoding="utf-8")

E = "work/p10-product-polish/evidence/"
patch(E + "m21-independent-rerun-2026-12-10/README.md", [
    ("是环境差异还是概率，没查清。\n",
     "是环境差异还是概率，没查清。\n\n> **第 36 轮更正**：不是环境差异，是 20 单元判据自己的竞态（K-067）：轮次号在发话那一刻就前进，旧判断在 Chief 还没开口时就拿上一句的末条判了不过——"
     "第二次重跑发话后 34 秒就判了，离 90 秒的上限还远；另外引擎刚起来时会话尾还没加载出来，旧代码把它当成第 0 轮记了起点。"
     "上一轮说「先只改 DSH_PROFILE 这一个变量做对照」是多余的一步。查清、修复和修后的重跑见 ¤m22-criteria-race-fix-2026-12-10/¤。\n"),
    ("- **K-067、K-068 没有修**；", "- **K-067、K-068 当时没有修**（第 36 轮修掉了，见 ¤m22-criteria-race-fix-2026-12-10/¤）；"),
])
patch(E + "m3-soak-20-2026-12-08/README.md", [
    ("## 顺带发现\n",
     "## 第 36 轮补记：暖场的两处竞态（K-067）\n\n"
     "第 35 轮作者两次重跑都停在暖场。第 36 轮查清是判据自己的两处竞态，不是环境差异，也不是产品不稳：\n\n"
     "- 「回完了」只看轮次号变大再连着三次空闲，而轮次号在发话那一刻就前进——Chief 还没开口时就会拿上一句的末条判「没回 PONG」（第二次重跑发话后 34 秒就判了）；"
     "我们自己发的那句（里面就有 PONG）显示为末条时，还会误判「回了 PONG」。上面第 1 次运行（¤runs/run1-warm-up-undetected.txt¤）是同一个地方的前一版毛病。\n"
     "- 会话尾（轮次号、末条、上一条回话的时间）是 DS-Bot 异步加载的，引擎刚起来时还没有值，旧代码把它当成第 0 轮记了起点。\n\n"
     "现在：等待函数在 ¤scripts/soak-wait.mjs¤（¤soak.mjs¤ 不再留副本）；暖场前、每个单元前后都先等会话尾加载出来；回话看「它的新回话落进了会话」；"
     "等 Chief 空下来 60 → 120 秒、等回话 90 → 180 秒。测试 ¤scripts/tests/soak_wait_test.py¤ 14 条。\n\n"
     "修后作者重跑（2026-12-10 " + soak_start + "–" + soak_end + "，¤b73afb84¤，负载 " + load0 + " 上下）：" + SOAK_READING + "。记录在 ¤m22-criteria-race-fix-2026-12-10/¤。\n\n"
     "## 顺带发现\n"),
])
patch(E + "m1-main-path-2026-12-09/README.md", [
    ("## 没做的\n",
     "## 第 36 轮补记：建群后读群名只读一次（K-068）\n\n"
     "¤mp-hands.mjs¤ 的 ¤newgroup¤ 原来在侧栏里群那一行一出现就读一次 ¤document.title¤ 当群名。窗口切得慢时读到的是上一个会话的标题，"
     "¤main-path-walk.sh¤ 把它传给 ¤mp_evidence.py¤，会话证据全按这个错群名找，整遍判不过（第 35 轮第二次重跑 3 遍里 2 遍）。产品本身是好的。\n\n"
     "现在：等到窗口标题就是新群为止（¤mp-title.mjs¤）；等不到时群名留空、走查脚本记一条不过，由 ¤mp_evidence.py¤ 自己认群；"
     "¤mp_evidence.py¤ 拿到的名字不以「You, 」开头时也不当群名用。测试 ¤scripts/tests/mp_group_title_test.py¤ 6 条、¤main_path_evidence_test.py¤ 加 1 条。\n\n"
     "修后作者重跑演示 3 遍（2026-12-10 " + demo_start + "–" + demo_end + "，¤b73afb84¤）：" + DEMO_READING + "，三遍建群后读到的群名分别是「" + "」「".join(groups) + "」。"
     "记录在 ¤m22-criteria-race-fix-2026-12-10/¤。\n\n## 没做的\n"),
])
