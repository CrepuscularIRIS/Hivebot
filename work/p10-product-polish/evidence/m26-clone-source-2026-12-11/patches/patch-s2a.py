#!/usr/bin/env python3
"""提交 S2 之前的补丁：PR 正文里也有「把第九遍写成第八遍」（mkprbody4.py 取错了段），记进 H-207、LOG 和证据页的处置表；
docs-r38j.py 是就地改的脚本，不能再跑一遍，所以这一处单独打补丁。用法：python3 patch-s2a.py <仓库> [--write]"""
import io, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
E = "work/p10-product-polish/evidence/m26-clone-source-2026-12-11/"
out = {}
def rd(p): return io.open(R + "/" + p, encoding="utf-8").read()
def rep(s, old, new):
    assert s.count(old) == 1, (s.count(old), old[:50])
    return s.replace(old, new)
hl = rd("docs/product/AI-HALLUCINATION-LOG.md")
hl = rep(hl, "PLAN 里 K-082 那一行把第九遍写成了第八遍（复核者没点，改守卫时作者自己查出来的） |",
         "PLAN 里 K-082 那一行和 PR #70 的正文把第九遍写成了第八遍、正文里第六遍清单的起始时刻也不对（复核者没点，作者自己查出来的） |")
out["docs/product/AI-HALLUCINATION-LOG.md"] = hl
log = rd("work/LOG.md")
log = rep(log, "顺着守卫又查出 PLAN 里 K-082 那一行把第九遍写成了第八遍（复核者没点，作者自己查出来的，记在 H-207）。",
          "顺着守卫又查出 PLAN 里 K-082 那一行把第九遍写成了第八遍；发 PR 正文的时候又查出正文里也是这样、第六遍清单的起始时刻也不对（mkprbody4.py 取错了段；复核者没点，作者自己查出来的，记在 H-207，mkprbody5.py 改正）。")
out["work/LOG.md"] = log
rdm = rd(E + "README.md")
rdm = rep(rdm, "| 改了两处。LOG 那一段的起跑时刻也取错了（写成第一段变异结束的 17:18:48，实际是 17:05:22），一并改了 |",
          "| 改了两处。LOG 那一段的起跑时刻也取错了（写成第一段变异结束的 17:18:48，实际是 17:05:22），一并改了；PR #70 的正文里第六遍清单的起始时刻也错了，改正 |")
rdm = rep(rdm, "顺着守卫又查出 PLAN 里 K-082 那一行把第九遍写成了第八遍，也改了（H-207）。",
          "顺着守卫又查出 PLAN 里 K-082 那一行、PR #70 的正文都把第九遍写成了第八遍，也改了（H-207）。")
out[E + "README.md"] = rdm
for p, s in out.items():
    print(p, "+%d" % (s.count(chr(10)) - rd(p).count(chr(10))))
    if WRITE:
        io.open(R + "/" + p, "w", encoding="utf-8").write(s)
print("已写" if WRITE else "干跑", len(out))
