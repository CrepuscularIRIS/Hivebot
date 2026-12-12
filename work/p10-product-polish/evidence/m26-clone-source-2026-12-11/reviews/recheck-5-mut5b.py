import os, re, subprocess, sys
R = "/tmp/bot-wt/r38-review6"
T = "scripts/tests/product_docs_tables_test.py"; SPEC = "docs/product/SPEC.md"; HL = "docs/product/AI-HALLUCINATION-LOG.md"; PLAN = "work/p10-product-polish/PLAN.md"
env = dict(PATH=os.environ["PATH"], HOME="/tmp/r38-review2/home", LANG="C.UTF-8", TMPDIR="/tmp/r38-review2/tmp", PYTHONDONTWRITEBYTECODE="1")
O = {p: open(os.path.join(R, p), "rb").read() for p in (T, SPEC, HL, PLAN)}
def run():
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", T], cwd=R, env=env, capture_output=True, text=True)
    ls = [x for x in r.stdout.splitlines() if x.strip()]
    return ("FAIL" if r.returncode else "pass") + ("" if r.returncode else "") , (ls[-1][:60] if ls else "")
def with_files(ch):
    try:
        for p, n in ch.items(): open(os.path.join(R, p), "wb").write(n.encode("utf-8"))
        return run()
    finally:
        for p, b in O.items(): open(os.path.join(R, p), "wb").write(b)
t = O[T].decode("utf-8")
sep_old = '        if len(rows) < 2 or not re.fullmatch("[|]([ ]*:?-+:?[ ]*[|])+", rows[1][1].strip()):'
assert t.count(sep_old) == 1
GM3 = t.replace(sep_old, "        if len(rows) < 2:")
esc_old = '    text = re.sub(re.escape(chr(92) + "|"), "", line.strip())'
assert t.count(esc_old) == 1
GM4 = t.replace(esc_old, "    text = line.strip()")
def d4():
    ls = O[SPEC].decode("utf-8").split("\n")
    for i, l in enumerate(ls):
        if l.startswith("|") and ls[i+1].startswith("|") and set(ls[i+1].replace("|", "").replace("-", "").replace(" ", "").replace(":", "")) == set():
            ls[i+1] = "| 不是分隔行 | 也不是 |"; return "\n".join(ls)
def d1():
    s = O[HL].decode("utf-8"); k = s.index("dsbot( \\|$)"); return s[:k] + "dsbot( |$)" + s[k+11:]

def d5():   # 分隔行少一格：两列的表，分隔行只写一列
    ls = O[PLAN].decode("utf-8").split("\n")
    for i, l in enumerate(ls):
        if l.startswith("|") and ls[i+1].startswith("|") and re.fullmatch("[|]([ ]*:?-+:?[ ]*[|])+", ls[i+1].strip()) and len(ls[i+1].split("|")) > len(l.split("|")) - 0 and ls[i+1].count("-") >= 1:
            cells = ls[i+1].strip().strip("|").split("|")
            if len(cells) >= 2:
                ls[i+1] = "|" + "|".join(cells[:-1]) + "|"; return "\n".join(ls)
    raise SystemExit("no sep row")
out = []
for name, mt in (("GM3 缺分隔行那一条不查", GM3), ("GM4 转义的竖线也算分隔符", GM4)):
    row = [name, "真文档:" + with_files({T: mt})[0], "D4:" + with_files({T: mt, SPEC: d4()})[0])})[0]]
    out.append(" | ".join(row)); print(out[-1], flush=True)
print("原样 | 真文档:" + with_files({})[0])
for p, b in O.items(): assert open(os.path.join(R, p), "rb").read() == b
print("restored:", repr(subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout))

