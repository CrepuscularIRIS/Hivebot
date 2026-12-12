#!/usr/bin/env python3
"""K-086 守卫的两个变异（第 45 轮）：证明表和页面的文字都是管用的。
用法：k086-mutate.py <检出> <输出目录>     在检出里改、跑、还原；输出目录里留两份 pytest 的输出。"""
import io, pathlib, shutil, subprocess, sys
CO = pathlib.Path(sys.argv[1]).resolve(); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
T = CO / "scripts/tests/evidence_readme_sources_test.py"
M34 = CO / "work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md"
def run(name):
    r = subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "scripts/tests/evidence_readme_sources_test.py"], cwd=CO, capture_output=True, text=True)
    (OUT / name).write_text(r.stdout + r.stderr, encoding="utf-8")
    return r.returncode, [l for l in (r.stdout + r.stderr).splitlines() if l.startswith("E  ") and "AssertionError" in l][:1]
ok = 1
# 变异一：把表里 m28 那一行删掉（目录还在树里缺着）-> 必须红，红的页是 m28
t0 = T.read_text(encoding="utf-8")
a = t0.index('    "m28-post-merge-71-2026-12-12": {'); b = t0.index('    },\n', a) + len('    },\n')
T.write_text(t0[:a] + t0[b:], encoding="utf-8")
rc, line = run("mut-1-no-m28-row.out")
good = rc != 0 and line and "m28-post-merge-71" in line[0] and "'m29-" not in line[0]
print("变异一（删掉表里 m28 那一行）：rc=%d，%s" % (rc, "红，报的是 m28" if good else "不对：" + repr(line)[:300])); ok &= good
T.write_text(t0, encoding="utf-8")
# 变异二：把 m34 的 README 换回这个提交之前的（「复现」一节没写 /tmp/r39-run、/tmp/bot-wt）-> 必须红，红的页是 m34
m0 = M34.read_text(encoding="utf-8")
old = subprocess.run(["git", "show", "f86ad56a:work/p10-product-polish/evidence/m34-k083-2026-12-12/README.md"], cwd=CO, capture_output=True, text=True).stdout
assert old != m0
M34.write_text(old, encoding="utf-8")
rc, line = run("mut-2-m34-readme-reverted.out")
good = rc != 0 and line and "m34-k083" in line[0] and "'m35-" not in line[0]
print("变异二（m34 的 README 换回改之前的）：rc=%d，%s" % (rc, "红，报的是 m34" if good else "不对：" + repr(line)[:300])); ok &= good
M34.write_text(m0, encoding="utf-8")
# 还原之后再跑：必须绿
rc, line = run("mut-0-restored.out")
good = rc == 0
print("还原之后：%s" % ("绿" if good else "不对：" + repr(line)[:300])); ok &= good
print("MUTATION RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
