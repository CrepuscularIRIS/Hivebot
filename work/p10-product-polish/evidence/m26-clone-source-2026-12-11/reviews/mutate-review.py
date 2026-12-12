#!/usr/bin/env python3
"""审查者自己的变异检查（第 38 轮，PR #70）。用法：mutate-review.py <干净检出> <输出文件>
每项：按字节改一处 → 跑三份测试 → 按字节还原；pytest 退出码不是 0 记 KILLED。最后断言检出干净。"""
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
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
TOK = '  *://*@*) CLONE_KIND="地址（带着用户名或令牌，不写）"'
PLAIN = '  http://*|https://*|git://*|ssh://*) CLONE_KIND="$AC1_CLONE_URL" ;;'
MUTS = [
 ("R01", WALK, TOK + " ;;   # 形如 https://用户:令牌@主机/…：地址不进输出\n" + PLAIN, PLAIN + "\n" + TOK + " ;;\n", 1, "走查：带令牌的那一支排到 http(s) 后面（https 的令牌地址原样写）"),
 ("R02", WALK, TOK, '  https://*@*) CLONE_KIND="地址（带着用户名或令牌，不写）"', 1, "走查：带令牌的那一支只剩 https（http://、git:// 的令牌地址原样写）"),
 ("R03", WALK, 'mark "S0.1 准备：git clone（$os；clone 来源：$CLONE_KIND）"', 'mark "S0.1 准备：git clone（$os；clone 来源：$CLONE_KIND）[$AC1_CLONE_URL]"', 1, "走查：S0.1 那一行另把地址原样写出来"),
 ("R04", WALK, "clone 来源：$CLONE_KIND）", "clone 来源：$AC1_CLONE_URL）", 2, "走查：两条结论行写地址不写来源"),
 ("R05", WALK, ':-https://github.com/CrepuscularIRIS/Hivebot}"   # 要测某个提交时指到本地的检出', ':-https://github.com/CrepuscularIRIS/Hivebot.git}"   # 要测某个提交时指到本地的检出', 1, "走查：默认值多了 .git"),
 ("R06", WALK, """REPO_SHA="$(user 'cd "$HOME/Hivebot" && git log --format=%h -1' 2>/dev/null)""", """REPO_SHA="$(git -C "$AC1_CLONE_URL" log --format=%h -1 2>/dev/null)""", 1, "走查：结论行里的 repo 取自被克隆的检出，不取自克隆下来的那份"),
 ("R07", ACCEPT, 'CLONE="${ACCEPT_CLONE_URL:-$REPO}"', 'CLONE="$REPO"', 1, "清单：给了 ACCEPT_CLONE_URL 也不用"),
 ("R08", ACCEPT, 'env DEMO_CLONE_URL="$CLONE" bash scripts/demo/demo-run.sh', 'env DEMO_CLONE_URL="$REPO" bash scripts/demo/demo-run.sh', 1, "清单：第 12 步拿的是检出不是 CLONE"),
 ("R09", ACCEPT, 'env AC1_CLONE_URL="$CLONE" bash "$E/m1-clean-install', 'env AC1_CLONE_URL="${ACCEPT_CLONE_URL:-}" bash "$E/m1-clean-install', 1, "清单：第 11 步没设 ACCEPT_CLONE_URL 时传空串（走查会退回公开地址）"),
 ("R10", ACCEPT, '  *) CLONE_KIND="这个检出（不写本地的路径）" ;;', '  *) CLONE_KIND="这个检出：$CLONE" ;;', 1, "清单：汇总里照写本地的路径"),
 ("R11", ACCEPT, TOK, '  https://*@*) CLONE_KIND="地址（带着用户名或令牌，不写）"', 1, "清单：带令牌的那一支只剩 https"),
 ("R12", EP, "sed -n 's/^DSH_HOME=//p'", "sed -n 's/.*DSH_HOME=//p'", 1, "库：匹配 DSH_HOME 不认行首（DS_BOT_USER_DSH_HOME= 也会中）"),
 ("R13", EP, '''[ "$(readlink -f -- "$eh" 2>/dev/null || printf '%s' "$eh")" = "$want" ]''', '''[ "$eh" = "$1/.ds-bot" ]''', 1, "库：引擎的 home 不过 readlink，直接比字符串"),
 ("R14", EP, '''want="$(readlink -f -- "$1/.ds-bot" 2>/dev/null || printf '%s/.ds-bot' "$1")"''', '''want="$(readlink -f -- "$1" 2>/dev/null || printf '%s' "$1")"''', 1, "库：要找的 home 忘了拼 /.ds-bot"),
 ("R15", SOAK, 'BEFORE="$(engine_pids "$T/home-fresh")"', 'BEFORE="$(engine_pids)"', 1, "soak：收之前数的是全机器的"),
 ("R16", SOAK, '[ "$(echo $BEFORE | wc -w)" -ge 1 ] || echo "注意：收引擎之前', '[ "$(echo $BEFORE | wc -w)" -ge 1 ] || echo "注意" ; echo "收引擎之前', 1, "soak：带「注意」的那一行只剩两个字，说明在另一行"),
 ("R17", SOAK, '[ "$(echo $BEFORE | wc -w)" -ge 1 ] || echo "注意：收引擎之前', '[ "$(echo $BEFORE | wc -w)" -ge 1 ] || { echo "注意：收引擎之前', 1, "soak 占位（应 SKIPPED）"),
 ("R18", SOAK, '收之前数到 $(echo $BEFORE | wc -w) 个', '收之前数到 $(echo $ENGINES | wc -w) 个', 1, "soak：收之前的个数写成了收之后的"),
]
MUTS = [m for m in MUTS if m[0] != "R17"]
def run_tests():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env, capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode, (tail[-1] if tail else "")
lines = ["# 审查者的变异检查；被测提交 %s（干净检出 %s）；共 %d 项" % (head, R, len(MUTS))]
rc, tail = run_tests(); lines.append("BASELINE rc=%d %s" % (rc, tail)); assert rc == 0
k = sk = s = 0
for mid, rel, old, new, n, what in MUTS:
    p = R / rel; orig = p.read_bytes(); text = orig.decode("utf-8")
    if text.count(old) != n:
        lines.append("SKIPPED %s %s（锚点对上 %d 处，应 %d 处）" % (mid, what, text.count(old), n)); sk += 1; continue
    p.write_bytes(text.replace(old, new).encode("utf-8"))
    try:
        rc, tail = run_tests()
    finally:
        p.write_bytes(orig)
    lines.append("%s %s %s" % ("KILLED  " if rc != 0 else "SURVIVED", mid, what)); lines.append("         %s" % tail)
    k += rc != 0; s += rc == 0
assert clean() == "", "跑完检出不干净"
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED %d" % (k + s + sk, k, s, sk))
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8"); print("\n".join(lines))
