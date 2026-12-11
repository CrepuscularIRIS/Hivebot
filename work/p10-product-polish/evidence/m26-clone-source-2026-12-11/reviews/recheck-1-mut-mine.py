#!/usr/bin/env python3
"""复审者自己的变异检查（review-r38b，PR #70）。用法：python3 mut-mine.py <干净检出> <输出文件>
每项：按字节改一处 → 跑三份测试（clone_source、engine_pids、verdict_rerun_findings）→ 按字节还原；pytest 退出码不是 0 记 KILLED。
锚点对不上记 SKIPPED。跑完断言检出干净。"""
import os, subprocess, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2])
def clean(): return subprocess.run(["git", "-C", str(R), "status", "--porcelain"], capture_output=True, text=True).stdout.strip()
assert clean() == "", "检出不干净"
head = subprocess.run(["git", "-C", str(R), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()
E = "work/p10-product-polish/evidence/"
WALK = E + "m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
ACCEPT = E + "m15-wait-window-2026-12-09/scripts/accept.sh"
SOAK = E + "m3-soak-20-2026-12-08/scripts/soak-20.sh"
EP = "scripts/lib/engine-pids.sh"
CS = "scripts/lib/clone-source.sh"
DEMO = "scripts/demo/demo-run.sh"
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
TOKLINE = r"""    *://*@*) printf '%s\n' "地址（带着用户名或令牌，不写）" ;;"""
QRYLINE = r"""    *://*\?*|*://*\#*) printf '%s\n' "地址（后面带着 ? 或 #，不写）" ;;"""
PLAIN = r"""    http://*|https://*|git://*|ssh://*) printf '%s\n' "$1" ;;"""
SCP = r"""    git@*) printf '%s\n' "$1" ;;"""
MUTS = [
 # ---- 四类地址各自的归属（库）
 ("Y01", CS, "库：带令牌那一支要求有冒号（只有用户名的 ssh:// 地址原样写）", TOKLINE, TOKLINE.replace("*://*@*)", "*://*:*@*)"), 1),
 ("Y02", CS, "库：查询串那一支只剩 ?，# 的地址原样写", QRYLINE, QRYLINE.replace("*://*\\?*|", ""), 1),
 ("Y03", CS, "库：地址原样那一支删了（http/https/git/ssh 都说成本地检出）", PLAIN + "\n", "", 1),
 ("Y04", CS, "库：scp 那一支放宽成任何 @ 开头（@ 前面不一定是 git）", SCP, SCP.replace("git@*)", "*@*)"), 1),
 ("Y05", CS, "库：地址原样那一支少了 ssh://（不带用户名的 ssh:// 说成本地检出）", PLAIN, PLAIN.replace("|git://*|ssh://*)", "|git://*)"), 1),
 ("Y06", CS, "库：带令牌那一支只剩 https 和 ssh（http://、git:// 的令牌地址原样写）", TOKLINE, TOKLINE.replace("*://*@*)", "https://*@*|ssh://*@*)"), 1),
 ("Y07", CS, "库：scp 那一支多了别的用户名 deploy@（用户名原样写）", SCP, SCP.replace("git@*)", "git@*|deploy@*)"), 1),
 # ---- 走查
 ("Y08", WALK, "走查：clone 失败时 git 的报错照收（地址不进输出也不换掉）", "LINE:[ \"$rc\" = 0 ] || [ \"$CLONE_KIND\" = \"$AC1_CLONE_URL\" ] || clone_failed_note", "", 1),
 ("Y09", WALK, "走查：地址可以写时 clone 失败也不收 git 的报错", '[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$AC1_CLONE_URL" ] || clone_failed_note', '[ "$rc" = 0 ] || clone_failed_note', 1),
 ("Y10", WALK, "走查：那一句追加在 git 的报错后面（报错还在文件里）", 'clone_failed_note "$rc" "$CLONE_KIND" > "$STEPS/00-clone.txt"', 'clone_failed_note "$rc" "$CLONE_KIND" >> "$STEPS/00-clone.txt"', 1),
 ("Y11", WALK, "走查：那一句的两个参数写反了", 'clone_failed_note "$rc" "$CLONE_KIND" >', 'clone_failed_note "$CLONE_KIND" "$rc" >', 1),
 ("Y12", WALK, "走查：条件写反（地址可以写时才换掉报错）", '[ "$CLONE_KIND" = "$AC1_CLONE_URL" ] || clone_failed_note', '[ "$CLONE_KIND" != "$AC1_CLONE_URL" ] || clone_failed_note', 1),
 # ---- 演示
 ("Y13", DEMO, "演示：D1 那一行照写地址", 'mark "D1 取仓库：git clone（$CLONE_KIND；各遍共用）"', 'mark "D1 取仓库：git clone（$DEMO_CLONE_URL；各遍共用）"', 1),
 ("Y14", DEMO, "演示：clone 失败时 git 的报错照收", "LINE:[ \"$rc\" = 0 ] || [ \"$CLONE_KIND\" = \"$DEMO_CLONE_URL\" ] || clone_failed_note", "", 1),
 ("Y15", DEMO, "演示：地址可以写时 clone 失败也不收 git 的报错", '[ "$rc" = 0 ] || [ "$CLONE_KIND" = "$DEMO_CLONE_URL" ] || clone_failed_note', '[ "$rc" = 0 ] || clone_failed_note', 1),
 ("Y16", DEMO, "演示：clone 成功那一行也写地址", 'ok "clone 好了（$CLONE_S 秒；提交 $REPO_SHA）"', 'ok "clone 好了（$CLONE_S 秒；提交 $REPO_SHA；来自 $DEMO_CLONE_URL）"', 1),
 ("Y17", DEMO, "演示：结论行的标签里写地址（repo 后面多一句 clone 来源）", 'verdict_label "DS-Bot $DSBOT_V × $N（repo $REPO_SHA；$os；运行目录 $RUN）"', 'verdict_label "DS-Bot $DSBOT_V × $N（repo $REPO_SHA；clone 来源：$DEMO_CLONE_URL；$os；运行目录 $RUN）"', 1),
 ("Y18", DEMO, "演示：地址不是当位置参数交给 git clone（拼进命令串）", """user 'cd "$1" && git clone -q "$2" Hivebot && cd Hivebot && git log --format=%h -1' "$CLONE_HOME" "$DEMO_CLONE_URL" >""", """user 'cd "$1" && git clone -q "'"$2"'" Hivebot && cd Hivebot && git log --format=%h -1' "$CLONE_HOME" "$DEMO_CLONE_URL" >""", 1),
 # ---- 清单的核对
 ("Y19", ACCEPT, "清单：对不上也不多算不一致", "else v=不一致; FAIL_N=$((FAIL_N + 1)); fi", "else v=不一致; fi", 1),
 ("Y20", ACCEPT, "清单：没读到结论行也算不一致", """if [ -z "$GOT" ]; then v='没读到（这一步没有走到带 repo 的结论行），不算'""", """if [ -z "$GOT" ]; then v=不一致; FAIL_N=$((FAIL_N + 1))""", 1),
 ("Y21", ACCEPT, "清单：设了 ACCEPT_CLONE_URL 也核对", 'if [ -z "${ACCEPT_CLONE_URL:-}" ]; then', 'if [ -n "${ACCEPT_CLONE_URL:-}" ]; then', 1),
 ("Y22", ACCEPT, "清单：读的是第一行结论，不是最后一行", "/\\1/p' | tail -n 1)\"", "/\\1/p' | head -n 1)\"", 1),
 ("Y23", ACCEPT, "清单：缩写比较只留一个方向（克隆下来的那份更长时认不出）", '''[ "${HEAD_SHA:0:${#GOT}}" = "$GOT" ] || [ "${GOT:0:${#HEAD_SHA}}" = "$HEAD_SHA" ]''', '''[ "${HEAD_SHA:0:${#GOT}}" = "$GOT" ]''', 1),
 ("Y24", ACCEPT, "清单：核对的提交不是 HEAD，是 HEAD~1", 'HEAD_SHA="$(git rev-parse --short=8 HEAD)"', 'HEAD_SHA="$(git rev-parse --short=8 HEAD~1)"', 1),
 ("Y25", ACCEPT, "清单：核对只做第 11 步，不做第 12 步", 'for n in 11-clean-install-walk 12-demo; do', 'for n in 11-clean-install-walk; do', 1),
 ("Y33", ACCEPT, "清单：被测的提交读成空串", 'HEAD_SHA="$(git rev-parse --short=8 HEAD)"', 'HEAD_SHA=""', 1),
 ("Y26", ACCEPT, "清单：不一致多算了，但退出码不管它（最后那一行去掉 FAIL_N 的条件）", '[ "$FAIL_N" = 0 ] && [ "$X1" -le "$X0" ]', '[ "$X1" -le "$X0" ]', 1),
 # ---- soak：RESULT 行带话
 ("Y27", SOAK, "soak：PASS 那一行不带话", 'echo "SOAK RESULT: PASS$ENG_NOTE"; exit 0', 'echo "SOAK RESULT: PASS"; exit 0', 1),
 ("Y28", SOAK, "soak：FAIL 那一行不带话", 'echo "SOAK RESULT: FAIL$ENG_NOTE"; exit 1', 'echo "SOAK RESULT: FAIL"; exit 1', 1),
 ("Y29", SOAK, "soak：带不带话看的是收之后的个数", '[ "$(echo $BEFORE | wc -w)" -ge 1 ] || ENG_NOTE=', '[ "$(echo $ENGINES | wc -w)" -ge 1 ] || ENG_NOTE=', 1),
 ("Y30", SOAK, "soak：那句话的字改了（「退干净了」少了「了」）", "engines=0 不能当「退干净了」看）'", "engines=0 不能当「退干净」看）'", 1),
 # ---- engine-pids：DSH_HOME 认行首
 ("Y31", EP, "库：匹配 DSH_HOME 不认行首", "sed -n 's/^DSH_HOME=//p'", "sed -n 's/.*DSH_HOME=//p'", 1),
 ("Y32", EP, "库：环境变量不按 NUL 拆行（只在 DSH_HOME 排第一个时才认得）", """tr '\\0' '\\n' < "/proc/$p/environ" """, """tr '\\0' ' ' < "/proc/$p/environ" """, 1),
]
def run_tests():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env, capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.strip()]
    failed = sorted(set(l.split("::")[-1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")))
    return r.returncode, (tail[-1] if tail else ""), failed
lines = ["# 复审者的变异检查（review-r38b）；被测提交 %s（干净检出 %s）；共 %d 项" % (head, R, len(MUTS))]
rc, tail, _ = run_tests(); lines.append("BASELINE rc=%d %s" % (rc, tail)); assert rc == 0
k = sk = s = 0
for mid, rel, what, old, new, n in MUTS:
    p = R / rel; orig = p.read_bytes(); text = orig.decode("utf-8")
    if old.startswith("LINE:"):
        hit = [l for l in text.split("\n") if l.startswith(old[5:])]
        if len(hit) != 1:
            lines.append("SKIPPED %s %s（按行首对上 %d 处，应 1 处）" % (mid, what, len(hit))); sk += 1; continue
        newtext = text.replace(hit[0] + "\n", "", 1)
    else:
        if text.count(old) != n:
            lines.append("SKIPPED %s %s（锚点对上 %d 处，应 %d 处）" % (mid, what, text.count(old), n)); sk += 1; continue
        newtext = text.replace(old, new)
    p.write_bytes(newtext.encode("utf-8"))
    try:
        rc, tail, failed = run_tests()
    finally:
        p.write_bytes(orig)
    lines.append("%s %s %s" % ("KILLED  " if rc != 0 else "SURVIVED", mid, what)); lines.append("         %s" % tail)
    for f in failed[:8]: lines.append("           red: %s" % f)
    k += rc != 0; s += rc == 0
    assert p.read_bytes() == orig
assert clean() == "", "跑完检出不干净"
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED %d" % (k + s + sk, k, s, sk))
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8"); print("\n".join(lines))
