#!/usr/bin/env python3
"""给 m38 里的四个脚本改说明和提示句（第二次确认 review46-5 的第 1、4、5 条；都不改它们生成或核对的文档）：
- mk38.py 的说明：清单上一遍所在的提交 f095e31f → 4eedec91（README 里第二个提交已经改对，说明漏了）；
- pre-merge-81.sh 的提示句：照 grep 的名单说（还放行了那一条测试、LEARNINGS.md、T28b.md 的回执——那一笔没动它们）；
- build-57.sh 的一行注释：HEAD 是这一笔的第一个提交，不是 PR #80 的合并提交；
- docs-r46a.py 的一行备注：待办顺序在交接第 4 节，不是 §6；
- mk38.py 数带清单的证据目录时数的是全树（加了 m39 就多一个，重出失败）：改成只数到 m38（m37 的生成脚本第 45 轮为同一个错这样改过；不是确认指出的，是第 46 轮入库时自己碰到的）。
用法：patch-m38b.py <检出>（改检出里 m38/patches/ 下的四个文件；跑完再重出 m38）。原件在 /tmp/r46-run，要同步。"""
import io, sys
R = sys.argv[1].rstrip("/")
PD = R + "/work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/patches/"
JOBS = {
    "mk38.py": [("第 1 步的全量 pytest 读六个文档和证据目录的清单，那一步在合并提交上跑过了（第 2 节）；清单在 f095e31f 上跑过两遍（m35）。",
                 "第 1 步的全量 pytest 读六个文档和证据目录的清单，那一步在合并提交上跑过了（第 2 节）；清单在 4eedec91 上跑过两遍（m35）。"),
                ('NMAN = len(glob.glob(ROOT + "/" + EVD + "*/SHA256SUMS")); assert NMAN - (1 if os.path.isfile(D + "SHA256SUMS") else 0) == 48, NMAN      # 这一带清单的证据目录：PR #80 合并之后是 48 个，这一页入库之后 49 个',
                 'NMAN = len([p for p in glob.glob(ROOT + "/" + EVD + "*/SHA256SUMS") if not (re.match(r"m(\\d+)-", p.split("/")[-2]) and int(re.match(r"m(\\d+)-", p.split("/")[-2]).group(1)) > 38)]); assert NMAN - (1 if os.path.isfile(D + "SHA256SUMS") else 0) == 48, NMAN      # 这一带清单的证据目录：PR #80 合并之后是 48 个，这一页入库之后 49 个；只数到这一页，后面再加的 m39 起的页不算（product-audit-047 这样不带 m 编号的目录照算；第 46 轮补的）')],
    "pre-merge-81.sh": [("不在证据目录、六个文档和这一笔顺手改的阶段报告、交接里的个数：$NCRIT（0 就是清单不用重跑的依据；相对 PR #80 的合并提交，scripts/、app/ 一个文件都没动）",
                         "不在证据目录、六个文档、阶段报告和交接里的个数：$NCRIT（0 就是清单不用重跑的依据；grep 的名单还放行了那一条测试、LEARNINGS.md 和 T28b.md 的回执——这一笔没动它们；相对 PR #80 的合并提交，scripts/、app/ 一个文件都没动）")],
    "build-57.sh": [("# 1) 前提：HEAD 是 PR #80 的合并提交；工作树里的改动只许在证据目录、六个文档、work/ 下的四份、docs、docs-public 里",
                     "# 1) 前提：HEAD 是这一笔的第一个提交 e1f4c624（下一行要求它）；工作树里的改动只许在证据目录、六个文档、work/ 下的四份、docs、docs-public 里")],
    "docs-r46a.py": [('"交接 §6：待办第 1 条跟上"', '"交接第 4 节：待办第 1 条跟上"')],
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
