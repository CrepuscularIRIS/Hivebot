#!/usr/bin/env python3
"""第 38 轮返修之后的变异检查。用法：python3 mutate-r38b.py <干净检出> <输出文件>

四批。除了对照，每改一处跑三份测试（clone_source、engine_pids、verdict_rerun_findings），按字节还原：
  A 老批·作者 27 项（patches/mutate-r38.py 里的清单，原样重跑）。写法变了的锚点对不上记 SKIPPED：不算通过，也不算没守住；
  B 老批·只读审查者 21 项（reviews/mutate-review.py、reviews/mutate-review-b.py 里的清单，原样重跑；它自己删掉的占位项 R17 照删）；
  C 新批·返修之后的写法（N01 起）：老批里锚点过期的各项在这里按现在的写法重做，再加返修新带来的几处；
  D 对照 R00：六个脚本还原成返修之前（61fb02bc）、删掉 clone-source.sh，三份测试必须红。
pytest 退出码不是 0 记 KILLED，是 0 记 SURVIVED。跑完断言检出是干净的。
退出码：新批和对照里有 SURVIVED 或 SKIPPED 就是 1（测试没守住，或者锚点写错了）；老批的不影响退出码，但都写进输出。
"""
import ast
import os
import subprocess
import sys
from pathlib import Path

R = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2])
M26 = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
E = "work/p10-product-polish/evidence/"
WALK = E + "m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
LIB1 = E + "m1-clean-install-2026-12-09/scripts/ac1-lib.sh"
ACCEPT = E + "m15-wait-window-2026-12-09/scripts/accept.sh"
SOAK = E + "m3-soak-20-2026-12-08/scripts/soak-20.sh"
EP = "scripts/lib/engine-pids.sh"
CS = "scripts/lib/clone-source.sh"
DEMO = "scripts/demo/demo-run.sh"
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
OLD = "61fb02bc"      # 返修之前的分支头


def clean():
    return subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.strip()


assert clean() == "", "检出不干净"
HEAD = subprocess.run(["git", "-C", str(R), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()


def run_tests():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env,
                       capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode, (tail[-1] if tail else "")


# ---- 改法：给一份文件的文字，返回改过的文字；锚点对不上返回 None
def rep(old, new, n=1):
    def f(t):
        return None if t.count(old) != n else t.replace(old, new)
    return f


def dline(prefix):
    def f(t):
        hit = [l for l in t.split("\n") if l.startswith(prefix)]
        return None if len(hit) != 1 else t.replace(hit[0] + "\n", "", 1)
    return f


def dblock(start, end):
    """从以 start 开头的那一行起，到它后面第一行正好是 end 的那一行止，整段删掉。"""
    def f(t):
        L = t.split("\n")
        a = [i for i, l in enumerate(L) if l.startswith(start)]
        if len(a) != 1:
            return None
        b = [i for i in range(a[0], len(L)) if L[i] == end]
        return "\n".join(L[:a[0]] + L[b[0] + 1:]) if b else None
    return f


def move_after(line, after):
    """把以 line 开头的那一行挪到以 after 开头的那一行后面（调顺序）。"""
    def f(t):
        L = t.split("\n")
        a = [i for i, l in enumerate(L) if l.startswith(line)]
        b = [i for i, l in enumerate(L) if l.startswith(after)]
        if len(a) != 1 or len(b) != 1 or a[0] > b[0]:
            return None
        L.insert(b[0] + 1, L.pop(a[0]))
        return "\n".join(L)
    return f


def load_old(rel):
    """从入库的变异脚本里取出 MUTS 清单。只执行到它第一次给 MUTS 赋值的那一行（这些脚本的开头只有常量和只读的检查）；
    它支持的 LINE: 写法换成按行首删整行。"""
    src = (R / rel).read_text(encoding="utf-8")
    node = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "MUTS" for t in n.targets))
    argv, sys.argv = sys.argv, ["old", str(R), "/nonexistent-output"]      # 脚本的开头会读参数
    ns = {"__name__": "old", "__file__": str(R / rel)}
    try:
        exec(compile("\n".join(src.split("\n")[:node.end_lineno]), rel, "exec"), ns)
    finally:
        sys.argv = argv
    muts = ns["MUTS"]
    out = []
    for mid, r, old, new, n, what in muts:
        if mid == "R17":
            continue               # 审查者自己留的占位项（它也删了）
        out.append((mid, r, what, dline(old[5:]) if old.startswith("LINE:") else rep(old, new, n)))
    return out


TOK = "printf '%s\\n' \"地址（带着用户名或令牌，不写）\""
QRY = "printf '%s\\n' \"地址（后面带着 ? 或 #，不写）\""
ALWAYS = '[ "${rc}" = 0 ] || clone_failed_note'
NEW = [
    ("N01", CS, "库：带令牌的那一支删了（令牌地址原样写）", dline("    *://*@*) " + TOK)),
    ("N02", CS, "库：带令牌的那一支只剩 https（审查者存活的 R02、R11 按现在的写法重做）", rep("*://*@*) " + TOK, "https://*@*) " + TOK)),
    ("N03", CS, "库：查询串那一支删了", dline("    *://*\\?*|*://*\\#*) " + QRY)),
    ("N04", CS, "库：查询串那一支连路径也算（带着 ? 的路径被说成地址）", rep("*://*\\?*|*://*\\#*) " + QRY, "*\\?*|*\\#*) " + QRY)),
    ("N05", CS, "库：查询串那一支排到了地址原样的后面", move_after("    *://*\\?*|*://*\\#*) ", "    http://*|https://*|git://*|ssh://*) ")),
    ("N06", CS, "库：本地检出那一支照写路径", rep("printf '%s\\n' \"本地检出\"", "printf '%s\\n' \"$1\"")),
    ("N07", CS, "库：scp 写法的那一支删了（当成路径）", dline("    git@*) ")),
    ("N08", CS, "库：失败时那一句不写「里面会带着地址」", rep("它的报错不收：里面会带着 clone 的地址（clone 来源：%s）", "它的报错不收（clone 来源：%s）")),
    ("N09", CS, "库：失败时那一句不写退出码", rep("git clone 失败（rc=%s）。", "git clone 失败。")),
    ("N10", LIB1, "ac1-lib.sh：不取 clone-source.sh（走查、演示脚本里 clone_kind 没有定义）", dline('. "$REPO/scripts/lib/clone-source.sh"')),
    ("N11", LIB1, "ac1-lib.sh：不认 clone_failed_note 在不在", rep("declare -F clone_kind >/dev/null && declare -F clone_failed_note >/dev/null ||", "declare -F clone_kind >/dev/null ||")),
    ("N12", WALK, "走查：clone 失败时 git 的报错照收（本地路径、令牌进了输出）", dline('[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$AC1_CLONE_URL" ] || clone_failed_note')),
    ("N13", WALK, "走查：地址可以写时 clone 失败也不收 git 的报错", rep('[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$AC1_CLONE_URL" ] || clone_failed_note', ALWAYS)),
    ("N14", WALK, "走查：自己又留一份判断，一律说「本地检出」", rep('CLONE_KIND="$(clone_kind "$AC1_CLONE_URL")"', 'CLONE_KIND="本地检出"')),
    ("N15", WALK, "走查：来源那一栏照写地址", rep('CLONE_KIND="$(clone_kind "$AC1_CLONE_URL")"', 'CLONE_KIND="$AC1_CLONE_URL"')),
    ("N16", WALK, "走查：三处「clone 来源」都照写地址（审查者 R04 按现在的写法重做）", rep("clone 来源：$CLONE_KIND）", "clone 来源：$AC1_CLONE_URL）", 3)),
    ("N17", WALK, "走查：clone 那一步不写来源（作者 A07）", rep('git clone（$os；clone 来源：$CLONE_KIND）"', 'git clone（$os）"')),
    ("N18", DEMO, "演示：D1 那一行照写地址（返修之前的样子）", rep('mark "D1 取仓库：git clone（$CLONE_KIND；各遍共用）"', 'mark "D1 取仓库：git clone（$DEMO_CLONE_URL；各遍共用）"')),
    ("N19", DEMO, "演示：clone 失败时 git 的报错照收", dline('[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$DEMO_CLONE_URL" ] || clone_failed_note')),
    ("N20", DEMO, "演示：地址可以写时也不收 git 的报错", rep('[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$DEMO_CLONE_URL" ] || clone_failed_note', ALWAYS)),
    ("N21", DEMO, "演示：clone 的报错不收进文件（地址可以写时那一行引不到它）", rep('"$DEMO_CLONE_URL" > "$STEPS/00-clone.txt" 2>&1; rc=$?', '"$DEMO_CLONE_URL" > "$STEPS/00-clone.txt"; rc=$?')),
    ("N22", DEMO, "演示：clone 的命令又写死公开地址", rep('git clone -q "$2" Hivebot', "git clone -q https://github.com/CrepuscularIRIS/Hivebot Hivebot")),
    ("N23", ACCEPT, "清单：结尾不核对了", dblock('if [ -z "${ACCEPT_CLONE_URL:-}" ]; then', "fi")),
    ("N24", ACCEPT, "清单：设了 ACCEPT_CLONE_URL 也核对", rep('if [ -z "${ACCEPT_CLONE_URL:-}" ]; then', 'if [ -n "${ACCEPT_CLONE_URL:-}" ]; then')),
    ("N25", ACCEPT, "清单：对不上也不多算不一致", rep("else v=不一致; FAIL_N=$((FAIL_N + 1)); fi", "else v=不一致; fi")),
    ("N26", ACCEPT, "清单：缩写长短要一模一样才算同一个提交", rep('''[ "${HEAD_SHA:0:${#GOT}}" = "$GOT" ] || [ "${GOT:0:${#HEAD_SHA}}" = "$HEAD_SHA" ]''', '''[ "$HEAD_SHA" = "$GOT" ]''')),
    ("N27", ACCEPT, "清单：读的是第一行结论，不是最后一行", rep("/\\1/p' | tail -n 1)\"", "/\\1/p' | head -n 1)\"")),
    ("N28", ACCEPT, "清单：没读到结论行也算不一致", rep("""if [ -z "$GOT" ]; then v='没读到（这一步没有走到带 repo 的结论行），不算'""", """if [ -z "$GOT" ]; then v=不一致; FAIL_N=$((FAIL_N + 1))""")),
    ("N29", ACCEPT, "清单：汇总头照写 clone 的地址（作者 C04）", rep('echo "第 11、12 步 clone 自：$CLONE_KIND（', 'echo "第 11、12 步 clone 自：$CLONE（')),
    ("N30", ACCEPT, "清单：汇总头不写进汇总（作者 C08）", rep('结尾会核对这两步克隆到的提交）" | tee -a "$SUMMARY"', '结尾会核对这两步克隆到的提交）" | cat > /dev/null')),
    ("N31", ACCEPT, "清单：来源那一栏照写本地的路径（审查者 R10、作者 C06）", rep('CLONE_KIND="$(clone_kind "$CLONE")"', 'CLONE_KIND="$CLONE"')),
    ("N32", ACCEPT, "清单：来源那一栏一律说「本地检出」（作者 A04 的清单版）", rep('CLONE_KIND="$(clone_kind "$CLONE")"', 'CLONE_KIND="本地检出"')),
    ("N33", SOAK, "soak：没数到引擎也不往结论行上带话", rep("""ENG_NOTE=''; [ "$(echo $BEFORE | wc -w)" -ge 1 ] || ENG_NOTE='（注意：收引擎之前没数到这一遍的引擎，engines=0 不能当「退干净了」看）'""", "ENG_NOTE=''")),
    ("N34", SOAK, "soak：带话的条件反了", rep('[ "$(echo $BEFORE | wc -w)" -ge 1 ] || ENG_NOTE=', '[ "$(echo $BEFORE | wc -w)" -eq 0 ] || ENG_NOTE=')),
    ("N35", SOAK, "soak：上面另起一行的那句「注意」删了（作者 E03）", dline('[ -z "$ENG_NOTE" ] || echo "注意：收引擎之前')),
    ("N36", SOAK, "soak：PASS 那一行不带话", rep('echo "SOAK RESULT: PASS$ENG_NOTE"; exit 0', 'echo "SOAK RESULT: PASS"; exit 0')),
    ("N37", SOAK, "soak：FAIL 那一行不带话", rep('echo "SOAK RESULT: FAIL$ENG_NOTE"; exit 1', 'echo "SOAK RESULT: FAIL"; exit 1')),
    ("N38", CS, "库：带令牌的那一支排到了地址原样的后面（审查者 R01 按现在的写法重做）", move_after("    *://*@*) ", "    http://*|https://*|git://*|ssh://*) ")),
    ("N39", SOAK, "soak：带「注意」的那一行只剩两个字，说明在另一行（审查者 R16 按现在的写法重做）", rep('[ -z "$ENG_NOTE" ] || echo "注意：收引擎之前', '[ -z "$ENG_NOTE" ] || { echo "注意"; echo "收引擎之前')),
]


def git(*a):
    subprocess.run(["git", "-C", str(R), *a], check=True, capture_output=True)


lines = ["# 被测提交 %s（干净检出 %s）；三份测试：%s" % (HEAD, R, "、".join(t.split("/")[-1] for t in TESTS))]
rc, tail = run_tests()
lines.append("BASELINE rc=%d %s" % (rc, tail))
assert rc == 0, "没改之前就有不过的，变异检查没有意义"
summary = []


def run_batch(title, items):
    k = s = sk = 0
    lines.append("")
    lines.append("== " + title)
    for mid, rel, what, f in items:
        p = R / rel
        orig = p.read_bytes()
        text = f(orig.decode("utf-8"))
        if text is None:
            sk += 1
            lines.append("SKIPPED %s %s（锚点对不上）" % (mid, rel))
            continue
        p.write_bytes(text.encode("utf-8"))
        try:
            rc, tail = run_tests()
        finally:
            p.write_bytes(orig)
        if rc != 0:
            k += 1
            lines.append("KILLED   %s %s" % (mid, what))
        else:
            s += 1
            lines.append("SURVIVED %s %s" % (mid, what))
        lines.append("         %s" % tail)
    lines.append("# %s：合计 %d 项，KILLED %d，SURVIVED %d，SKIPPED %d" % (title, k + s + sk, k, s, sk))
    summary.append((title, k, s, sk))


run_batch("A 老批·作者 27 项（原样重跑）", load_old(M26 + "patches/mutate-r38.py"))
run_batch("B 老批·只读审查者 21 项（原样重跑）", load_old(M26 + "reviews/mutate-review.py") + load_old(M26 + "reviews/mutate-review-b.py"))
run_batch("C 新批·返修之后的写法", NEW)

# D 对照：返修都没有（六个脚本还原成 61fb02bc，删掉 clone-source.sh），三份测试必须红
lines.append("")
lines.append("== D 对照")
files = [WALK, LIB1, ACCEPT, SOAK, EP, DEMO]
git("checkout", OLD, "--", *files)
(R / CS).unlink()
try:
    rc, tail = run_tests()
finally:
    git("checkout", "HEAD", "--", *files, CS)
lines.append("%s R00 六个脚本还原成 %s、删掉 clone-source.sh（返修都没有）" % ("KILLED  " if rc != 0 else "SURVIVED", OLD))
lines.append("         %s" % tail)
summary.append(("D 对照", int(rc != 0), int(rc == 0), 0))

assert clean() == "", "跑完检出不干净"
lines.append("")
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED %d" % (sum(a + b + c for _, a, b, c in summary), sum(a for _, a, _, _ in summary),
                                                            sum(b for _, _, b, _ in summary), sum(c for _, _, _, c in summary)))
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
bad = [t for t, a, b, c in summary if (t.startswith("C ") or t.startswith("D")) and (b or c)]
sys.exit(1 if bad else 0)
