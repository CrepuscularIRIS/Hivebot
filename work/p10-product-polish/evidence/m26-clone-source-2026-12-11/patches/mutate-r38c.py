#!/usr/bin/env python3
"""第 38 轮：只读复核（review-r38b）指出的几处，改完之后的变异检查。用法：python3 mutate-r38c.py <干净检出>
每改一处跑四份测试（clone_source、engine_pids、verdict_rerun_findings、fresh_boot_evidence），按字节还原。
pytest 退出码不是 0 记 KILLED，是 0 记 SURVIVED；有 SURVIVED 或锚点对不上（SKIPPED）退出码就是 1。
K01–K09 对应复核意见的第 1、2、3 条（清单核对读不到走查的不通过行；scp 写法带着 ? 或 #；测试没钉住的六处）。"""
import os
import subprocess
import sys
from pathlib import Path

R = Path(sys.argv[1]).resolve()
E = "work/p10-product-polish/evidence/"
ACCEPT = E + "m15-wait-window-2026-12-09/scripts/accept.sh"
CS = "scripts/lib/clone-source.sh"
DEMO = "scripts/demo/demo-run.sh"
TESTS = ["scripts/tests/clone_source_test.py", "scripts/tests/engine_pids_test.py",
         "scripts/tests/verdict_rerun_findings_test.py", "scripts/tests/fresh_boot_evidence_test.py"]


def git(*a):
    return subprocess.run(["git", "-C", str(R), *a], capture_output=True, text=True).stdout


assert git("status", "--porcelain").strip() == "", "检出不干净"
HEAD = git("rev-parse", "--short=8", "HEAD").strip()


def run_tests():
    env = {k: v for k, v in os.environ.items() if not k.startswith("DSH_")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *TESTS], cwd=R, env=env,
                       capture_output=True, text=True, timeout=900)
    tail = [l for l in r.stdout.splitlines() if l.strip()]
    failed = sorted(set(l.split("::")[-1].split(" ")[0] for l in r.stdout.splitlines() if l.startswith("FAILED")))
    return r.returncode, (tail[-1] if tail else ""), failed[:8]


def rep(old, new, n=1):
    def f(t):
        return None if t.count(old) != n else t.replace(old, new)
    return f


def dline(prefix):
    def f(t):
        hit = [l for l in t.split("\n") if l.startswith(prefix)]
        return None if len(hit) != 1 else t.replace(hit[0] + "\n", "", 1)
    return f


def chain(*fs):
    def f(t):
        for g in fs:
            t = g(t)
            if t is None:
                return None
        return t
    return f


MUTS = [
    ("K01", CS, "库：scp 写法后面带着 ? 或 # 的那一支删了（复核第 2 条）", dline("    git@*\\?*|git@*\\#*) ")),
    ("K02", CS, "库：scp 那一支放宽成 *@*（复核第 3 条 a）", rep('    git@*) printf', '    *@*) printf')),
    ("K03", CS, "库：scp 那一支多认一个 deploy@（复核第 3 条 b）", rep('    git@*) printf', '    git@*|deploy@*) printf')),
    ("K04", CS, "库：地址原样那一支少了 ssh://（复核第 3 条 c）", rep("|git://*|ssh://*) printf", "|git://*) printf")),
    ("K05", DEMO, "演示：结论行里写地址（复核第 3 条 d）",
     rep('verdict_label "DS-Bot $DSBOT_V × $N（repo $REPO_SHA；$os；运行目录 $RUN）"',
         'verdict_label "DS-Bot $DSBOT_V × $N（repo $REPO_SHA；$os；运行目录 $RUN；clone 自 $DEMO_CLONE_URL）"')),
    ("K06", ACCEPT, "清单：缩写的比较只留一个方向（复核第 3 条 e）", rep(' || [ "${GOT:0:${#HEAD_SHA}}" = "$HEAD_SHA" ]', "")),
    ("K07", ACCEPT, "清单：最后一行不看 FAIL_N（复核第 3 条 f）", rep('[ "$FAIL_N" = 0 ] && [ "$X1" -le "$X0" ]', '[ "$X1" -le "$X0" ]')),
    ("K08", ACCEPT, "清单：结论行只认 PASS 的写法，读不到走查的不通过行（复核第 1 条）",
     rep("""grep -E 'RESULT: [A-Z]+( \\([0-9]+\\))? on DS-Bot '""", """grep -E 'RESULT: [A-Z]+ on DS-Bot '""")),
    ("K09", ACCEPT, "清单：读不到被测的提交时不设防，照旧往下比（复核第 1 条的后半）",
     chain(rep('HEAD_SHA="$(git rev-parse --short=8 HEAD 2>/dev/null || true)"', 'HEAD_SHA="$(git rev-parse --short=8 HEAD)"'),
           dline('  if [ -z "$HEAD_SHA" ]; then'),
           dline('    echo "注意：读不到被测的提交'),
           dline("  else"),
           dline("  fi"))),
]

base = {rel: (R / rel).read_bytes() for _, rel, _, _ in MUTS}
rc, summ, _ = run_tests()
out = ["# 第 38 轮：只读复核指出的几处，改完之后的变异检查；被测提交 %s（干净检出；作者）" % HEAD, "BASELINE rc=%d %s" % (rc, summ)]
assert rc == 0, summ
bad = 0
for name, rel, what, f in MUTS:
    text = base[rel].decode("utf-8")
    new = f(text)
    if new is None:
        out.append("SKIPPED %s %s（锚点对不上）" % (name, what)); bad += 1; continue
    (R / rel).write_bytes(new.encode("utf-8"))
    try:
        rc, summ, failed = run_tests()
    finally:
        (R / rel).write_bytes(base[rel])
    verdict = "KILLED" if rc != 0 else "SURVIVED"
    bad += verdict == "SURVIVED"
    out.append("%s %s %s" % (verdict, name, what))
    out.append("    %s" % summ)
    for x in failed:
        out.append("    FAILED %s" % x)
for rel, b in base.items():
    assert (R / rel).read_bytes() == b, rel
assert git("status", "--porcelain").strip() == "", "还原之后检出不干净"
out.append("# 合计 %d 项：KILLED %d，SURVIVED %d，SKIPPED 0" % (len(MUTS), len(MUTS) - bad, bad))
print("\n".join(out))
sys.exit(1 if bad else 0)
