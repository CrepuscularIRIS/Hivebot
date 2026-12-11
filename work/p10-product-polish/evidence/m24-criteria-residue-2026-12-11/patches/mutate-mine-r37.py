"""上一轮的 24 项变异（第 37 轮的副本：只把 N5 过期的锚点换掉，其余没动）。
原说明：逐项把修复改坏，看守着它的测试会不会变红；每项跑完按字节还原并核对 sha256。
用法：python3 mutate.py <检出> <输出文件> [只跑这几项，逗号分隔]
在一个没有别的任务在用的工作区上跑（变异会改工作区里的文件）。"""
import hashlib, subprocess, sys, time
from pathlib import Path
R = Path(sys.argv[1])
OUT = Path(sys.argv[2])
ONLY = sys.argv[3].split(",") if len(sys.argv) > 3 else None
SOAKD = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/"
MPD = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/"
SOAK_T = ["scripts/tests/soak_wait_test.py"]
TITLE_T = ["scripts/tests/mp_group_title_test.py", "scripts/tests/main_path_evidence_test.py"]
# (编号, 文件, 原文, 改成, 跑哪些测试, 这一项是改坏了什么)
M = [
 ("M1", SOAKD+"soak-wait.mjs", "if (calm >= 3 && (replied || (ran && shown))) return", "if (calm >= 3 && (replied || shown)) return", SOAK_T, "只看末条换没换：我们自己发的那句也算"),
 ("M2", SOAKD+"soak-wait.mjs", "const replied = replyAt(v, id) > (Number(before && before.replyAt) || 0)", "const replied = (turnOf(v, id) || 0) > 0", SOAK_T, "又回去看轮次号"),
 ("M3", SOAKD+"soak-wait.mjs", "if (calm >= 3 && (replied", "if (calm >= 1 && (replied", SOAK_T, "只读一次空闲就收工"),
 ("M4", SOAKD+"soak-wait.mjs", "if (calm >= 3 && (replied || (ran && shown))) return", "if (calm >= 3 && replied) return", SOAK_T, "报错卡不是回话条目时一直等"),
 ("M5", SOAKD+"soak-wait.mjs", "ran = ran || !idleNow(v, id)", "ran = ran", SOAK_T, "不记它忙过"),
 ("M6", SOAKD+"soak-wait.mjs", "if (!tailReady(v, id)) return undefined; ", "", SOAK_T, "没加载出来也当成第 0 轮"),
 ("M9", SOAKD+"soak-wait.mjs", "export const tailReady = (v, id) => botOf(v, id).lastAt !== undefined", "export const tailReady = (v, id) => true", SOAK_T, "不管加载没加载都当加载完"),
 ("M10", SOAKD+"soak-wait.mjs", "return Number.isFinite(n) ? n : 0 }", "return Number.isFinite(n) ? n : undefined }", SOAK_T, "加载出来的空会话当成不知道"),
 ("M7", SOAKD+"soak-wait.mjs", "if (v && ids.every((id) => tailReady(v, id))) return now() - t0", "if (v && ids.some((id) => tailReady(v, id))) return now() - t0", SOAK_T, "只等其中一个的会话尾"),
 ("M8", SOAKD+"soak-wait.mjs", "export const tailReady = (v, id) => botOf(v, id).lastAt !== undefined", "export const tailReady = (v, id) => botOf(v, id).latestTurn !== undefined", SOAK_T, "又拿轮次号当加载完的标志（空会话永远等不到）"),
 ("N1", SOAKD+"soak.mjs", "  if ((await waitTails(state, [chief], 30000)) < 0) { fail('暖场：30 秒内 Chief 的会话尾没加载出来（latestTurn 和 preview 一直没有值）'); log('RESULT: FAIL (1)'); process.exit(2) }\n", "", SOAK_T, "暖场前不等会话尾"),
 ("N2", SOAKD+"soak.mjs", "await waitQuiet(chief, 120000, '暖场前')", "await waitQuiet(chief, 60000, '暖场前')", SOAK_T, "等 Chief 空下来又改回 60 秒"),
 ("N3", SOAKD+"soak.mjs", "await waitReplied(state, chief, before, 180000)", "await waitReplied(state, chief, before, 90000)", SOAK_T, "等回话又改回 90 秒"),
 ("N4", SOAKD+"soak.mjs", "if (warmed.ms < 0 || !warmed.replied || !/PONG/i.test(warmed.preview)) {", "if (warmed.ms < 0 || !/PONG/i.test(warmed.preview)) {", SOAK_T, "不要求真的有新回话"),
 ("N5", SOAKD+"soak.mjs", "  rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0", "", SOAK_T, "单元收尾前不等会话尾"),
 ("N6", SOAKD+"soak.mjs", "const before = { replyAt: replyAt(b0, chief), preview: String(b0.preview || '') }", "const before = { replyAt: 0, preview: String(b0.preview || '') }", SOAK_T, "起点不记它上一条回话的时间"),
 ("T1", MPD+"mp-title.mjs", "  while (!isGroupTitle(seen, members) && now() - t0 < leftMs) {", "  while (false && !isGroupTitle(seen, members) && now() - t0 < leftMs) {", TITLE_T, "只读一次标题"),
 ("T2", MPD+"mp-title.mjs", "return s.startsWith('You, ') && members.every((m) => s.indexOf(m) > 0)", "return members.every((m) => s.indexOf(m) > 0)", TITLE_T, "不以「You, 」开头的也算群标题"),
 ("T3", MPD+"mp-title.mjs", "return { title: isGroupTitle(seen, members) ? seen : '', seen,", "return { title: seen, seen,", TITLE_T, "没等到也把读到的当群名"),
 ("H1", MPD+"mp-hands.mjs", "    if (!st.title) { o.titleSeen = st.seen; o.why = 'window title is not the new group' }\n", "", TITLE_T, "不说读到了什么"),
 ("W1", MPD+"main-path-walk.sh", """jget 'v.get("title") or ""'""", """jget 'v.get("title")'""", TITLE_T, "空群名又变成「None」"),
 ("W2", MPD+"main-path-walk.sh", """  if [ -n "$GROUP" ]; then ok "建好了：群「$GROUP」；这一步 $(since "$T3") 秒"\n""", """  if [ -z "$GROUP" ]; then ok "建好了：群「$GROUP」；这一步 $(since "$T3") 秒"\n""", TITLE_T, "空群名反而说建好了"),
 ("E1", MPD+"mp_evidence.py", 'if not group or not group.startswith("You, "):', "if not group:", TITLE_T, "拿到什么名字都当群名"),
 ("E2", MPD+"mp_evidence.py", 'if not group or not group.startswith("You, "):', 'if not group or not group.startswith("You"):', TITLE_T, "群标题的样子认得太宽"),
]
assert len({m[0] for m in M}) == len(M)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pycompile_ok():
    return True
rows, started = [], time.strftime("%H:%M:%S")
head = subprocess.run(["git", "-C", str(R), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
dirty = subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.splitlines()
for mid, rel, old, new, tests, what in M:
    if ONLY and mid not in ONLY: continue
    p = R / rel
    before = p.read_bytes()
    s = before.decode("utf-8")
    if s.count(old) != 1:
        rows.append((mid, "锚点 " + str(s.count(old)) + " 处", what)); continue
    t0 = time.time()
    try:
        p.write_bytes(s.replace(old, new).encode("utf-8"))
        r = subprocess.run(["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", *tests], cwd=str(R), capture_output=True, text=True)
        last = [l for l in r.stdout.splitlines() if l.strip()][-1:] or [""]
        failed = [l.split("::")[-1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")][:3]
        verdict = "KILLED" if r.returncode != 0 else "SURVIVED"
    finally:
        p.write_bytes(before)
    same = sha(p) == hashlib.sha256(before).hexdigest()
    rows.append((mid, verdict + ("" if same else "（还原后不一致！）"), what, "；".join(failed) or last[0], str(round(time.time() - t0, 1)) + "s"))
left = subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.splitlines()
killed = sum(1 for r in rows if r[1] == "KILLED")
with OUT.open("a", encoding="utf-8") as f:
    f.write("# 变异检查 " + time.strftime("%Y-%m-%d %H:%M:%S") + "：" + str(len(rows)) + " 项，变红 " + str(killed) + "，存活 " + str(len(rows) - killed) + "；检出 " + head + "（跑之前工作区里未提交的路径 " + str(len(dirty)) + " 条，跑完 " + str(len(left)) + " 条）\n")
    for r in rows: f.write(" | ".join(r) + "\n")
print("rows", len(rows), "killed", killed)
for r in rows: print(" | ".join(r[:4]))
