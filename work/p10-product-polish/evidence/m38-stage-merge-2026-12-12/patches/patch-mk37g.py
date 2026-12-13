#!/usr/bin/env python3
"""给 m37 的三个脚本改几处（收尾那一笔）：
- mk37.py：3c 节那一句（第三次复查 review46-3 的 N4）——docs-r45b.py 改的不是一处文字，是四处（为守卫改的一处，跟着 34 页和更新说明的说法改的三处）；
  两处「要查的页数」改成只数到 m37（加了 m38 之后不改变那一页里的数）；
- docs-r45b.py、docs-r45c.py：「要查的页 34 页」那个读数同样只数到 m37——这两个脚本以后每次核对都要重放，数不能跟着树长。
用法：patch-mk37g.py <检出>（改检出里 m37/patches/ 下的三个文件；跑完再重出 m37）。"""
import io, sys
R = sys.argv[1].rstrip("/")
PD = R + "/work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/"
FILT = 'len([p for p in mod.pages_with_scripts(mod.EVIDENCE) if int(p.name[1:p.name.index("-")]) <= 37])'
JOBS = {
    "mk37.py": [
        ('" 因此改了一处文字，六个文档重放了一遍。")',
         '" 因此改了四处文字——为守卫改的这一处，跟着 34 页和更新说明的说法改的三处（第三次复查 review46-3 的 N4）——六个文档重放了一遍。")'),
        ('NPAGES = len(mod.pages_with_scripts(mod.EVIDENCE)); assert NPAGES == 34, NPAGES      # 34：第三个提交补上只写文件名点到的脚本',
         'NPAGES = ' + FILT + '; assert NPAGES == 34, NPAGES      # 34：第三个提交补上只写文件名点到的脚本；只数到这一页，后面再加页不改变这里的数（收尾那一笔改的）'),
        ('NPAGES1 = sorted(p.name[:3] for p in mod.EVIDENCE.iterdir() if p.is_dir() and (p / "patches").is_dir() and any(',
         'NPAGES1 = sorted(p.name[:3] for p in mod.EVIDENCE.iterdir() if p.is_dir() and (p / "patches").is_dir() and int(p.name[1:p.name.index("-")]) <= 37 and any('),
    ],
    "docs-r45b.py": [("len(mod.pages_with_scripts(mod.EVIDENCE))", FILT)],
    "docs-r45c.py": [("len(mod.pages_with_scripts(mod.EVIDENCE))", FILT)],
}
for name, pairs in JOBS.items():
    p = PD + name; s = io.open(p, encoding="utf-8").read()
    done = [n in s for o, n in pairs]
    if all(done):
        print(name + "：已经改过"); continue
    for (o, n), d in zip(pairs, done):
        if d: continue
        assert s.count(o) == 1, (name, o[:40], s.count(o)); s = s.replace(o, n)
    io.open(p, "w", encoding="utf-8").write(s); print(name + "：改了 %d 处" % done.count(False))
