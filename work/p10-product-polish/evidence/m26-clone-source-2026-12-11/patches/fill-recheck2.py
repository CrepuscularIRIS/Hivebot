#!/usr/bin/env python3
"""复核者（review-r38b）看过处置、K-081 和最后一批文档之后的结论补进三处。
用法：python3 fill-recheck2.py <分支工作树>    文字放在 /tmp/r38-run/recheck2-text.json：
  verdict 一句话结论；readme 补在 m26 README「只读审查」一节末尾；log 补在 work/LOG.md 第 38 轮末尾；pr 补在 PR 正文「只读审查」一节末尾。
文字里用 {M} 代表文档提交号（这里只接受 6e5d3d69）、{P} 代表补结论的提交号占位（由调用者先填）。"""
import io, json, sys
from pathlib import Path
R = Path(sys.argv[1]).resolve()
T = json.load(io.open("/tmp/r38-run/recheck2-text.json", encoding="utf-8"))
M = T.get("commit", "6e5d3d69")
assert len(M) == 8 and all(c in "0123456789abcdef" for c in M), M
def sub(s): return s.replace("{M}", M)
E = R / "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md"
L = R / "work/LOG.md"
P = Path("/tmp/r38-run/pr-body.md")
e, l, p = (x.read_text(encoding="utf-8") for x in (E, L, P))
A = "\n\n## 没做的\n"
assert e.count(A) == 1 and p.count(A) == 1, (e.count(A), p.count(A))
assert l.endswith("\n") and "**第五遍（作者；" in l[-3000:]
e = e.replace(A, "\n\n" + sub(T["readme"]).strip() + A)
p = p.replace(A, "\n\n" + sub(T["pr"]).strip() + A)
l = l + "\n" + sub(T["log"]).strip() + "\n"
for s, name in ((T["readme"], "readme"), (T["log"], "log"), (T["pr"], "pr")):
    assert "@@" not in s and "{" not in s.replace("{M}", ""), name
if "--write" in sys.argv:
    E.write_text(e, encoding="utf-8"); L.write_text(l, encoding="utf-8"); P.write_text(p, encoding="utf-8")
    print("写了三处")
else:
    print("干跑：三处的锚点都对；README +%d 字" % len(T["readme"]))
