#!/usr/bin/env python3
# recheck-5：文档守卫 product_docs_tables_test.py 的变异 × 缺陷注入。用法：python3 mut5.py <检出> <输出>
import os, re, subprocess, sys
R, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
T = "scripts/tests/product_docs_tables_test.py"
PLAN = "work/p10-product-polish/PLAN.md"; RN = "docs-public/RELEASE-NOTES.md"; HL = "docs/product/AI-HALLUCINATION-LOG.md"
SPEC = "docs/product/SPEC.md"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review2/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review2/tmp", PYTHONDONTWRITEBYTECODE="1")
FILES = (T, PLAN, RN, HL, SPEC)
ORIG = {p: open(os.path.join(R, p), "rb").read() for p in FILES}
def rep(path, old, new):
    def f():
        t = ORIG[path].decode("utf-8"); assert t.count(old) == 1, (t.count(old), old[:60]); return t.replace(old, new)
    return f
# 守卫的变异
GM = {
 "GM1 行内代码里的竖线又不算分隔符": rep(T, '    text = re.sub(re.escape(chr(92) + "|"), "", line.strip())',
       '    text = line.strip(); text = re.sub(TICK + "[^" + TICK + "]*" + TICK, lambda m: m.group(0).replace("|", ""), text); text = text.replace(chr(92) + "|", "")'),
 "GM2 范围缩回 docs/product": rep(T, 'DOCS = sorted((ROOT / "docs" / "product").glob("*.md")) + [\n    ROOT / "work" / "p10-product-polish" / "PLAN.md",\n    ROOT / "docs-public" / "RELEASE-NOTES.md",\n]', 'DOCS = sorted((ROOT / "docs" / "product").glob("*.md"))'),
 "GM3 分隔行那一条不查（第二行是什么都行）": rep(T, 'self.assertRegex(rows[1]', 'self.assertRegex(rows[0]'),
 "GM4 转义的竖线也算分隔符": rep(T, '    text = re.sub(re.escape(chr(92) + "|"), "", line.strip())', '    text = line.strip()'),
}
# 文档里注入的缺陷（每项：文件, 替换函数）
def first_table_line(path):
    t = ORIG[path].decode("utf-8").split("\n")
    for i, l in enumerate(t):
        if l.startswith("|") and i > 0 and t[i-1].startswith("|") and not set(t[i-1].replace("|", "").replace("-", "").replace(" ", "")) :
            return i, l
    raise SystemExit("no table in " + path)
D = {}
def mk(name, path, fn):
    def f():
        t = ORIG[path].decode("utf-8"); return fn(t)
    D[name] = (path, f)
# D1：行内代码里没转义的竖线（把第 274 行那种转义的改回去）
mk("D1 行内代码里没转义的竖线", HL, lambda t: t.replace("( \\|$)", "( |$)", 1))
# D2：PLAN 第一个表体行结尾竖线后面接一句（第 69 行那种）
def d2(t):
    i, l = first_table_line(PLAN); ls = t.split("\n"); ls[i] = ls[i] + " 多出来的一句。"; return "\n".join(ls)
mk("D2 结尾竖线后面多一句（PLAN 首个表的末行）", PLAN, d2)
# D3：RELEASE-NOTES 某个表体行少一格
def d3(t):
    ls = t.split(chr(10)); idx = [i for i, l in enumerate(ls) if l.startswith("|")]
    i = idx[-1]; ls[i] = "|".join(ls[i].split("|")[:-2]) + " |"; return chr(10).join(ls)
mk("D3 少一格（PLAN 最后一个表的末行）", PLAN, d3)
# D4：SPEC 第一个表的第二行不是分隔行
def d4(t):
    ls = t.split(chr(10))
    for i, l in enumerate(ls):
        if l.startswith("|") and i + 1 < len(ls) and ls[i+1].startswith("|") and set(ls[i+1].replace("|", "").replace("-", "").replace(" ", "").replace(":", "")) == set():
            ls[i+1] = "| 不是分隔行 | 也不是 |"; return chr(10).join(ls)
    raise SystemExit("no separator row in SPEC")

mk("D4 第二行不是分隔行（SPEC）", SPEC, d4)
def run():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", T], cwd=R, env=env, capture_output=True, text=True)
    ls = [x for x in r.stdout.splitlines() if x.strip()]
    return ("FAIL" if r.returncode else "pass"), (ls[-1][:70] if ls else "")
def with_files(changes):
    saved = {p: ORIG[p] for p in changes}
    try:
        for p, new in changes.items(): open(os.path.join(R, p), "wb").write(new.encode("utf-8"))
        return run()
    finally:
        for p, b in saved.items(): open(os.path.join(R, p), "wb").write(b)
lines = ["# recheck-5：文档守卫的变异 × 注入的缺陷（review-r38b）；检出 %s" % os.path.basename(R)]
v, tail = with_files({}); lines.append("原样、不改文档: %s %s" % (v, tail))
for dn, (dp, df) in D.items():
    v, tail = with_files({dp: df()}); lines.append("原样守卫 + %s: %s %s" % (dn, v, tail))
for gm, gf in GM.items():
    mt = gf()
    v0, tail0 = with_files({T: mt}); row = ["%s | 真文档: %s" % (gm, v0)]
    for dn, (dp, df) in D.items():
        v, tail = with_files({T: mt, dp: df()}); row.append("%s: %s" % (dn.split(" ")[0], v))
    lines.append(" | ".join(row)); print(lines[-1], flush=True)
open(OUT, "w").write("\n".join(lines) + "\n")
for p, b in ORIG.items(): assert open(os.path.join(R, p), "rb").read() == b, p
print("restored:", repr(subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout))

