#!/usr/bin/env python3
"""mk37.py 第二次改（第二个提交）：整段只读审查 review46-1 的处置进页——守卫范围放宽（B1）、这一页自己漏写的三个目录（B2）、
「四页误报」的更正（B3）、清单那一行的半句（B6）、表里脚本名带页目录（B9）、四个 mk 脚本的退出码（B9 第 3 条）、reviews/ 入库。"""
import io
p = "/tmp/r45-run/mk37.py"; s = io.open(p, encoding="utf-8").read(); NL = chr(10)
def rep(o, n):
    global s
    assert s.count(o) == 1, (o[:60], s.count(o))
    s = s.replace(o, n)
rep("并进阶段收尾这一笔（证据就是这一页）。", "并进阶段收尾这一笔（证据就是这一页）。\n第二个提交记整段只读审查（review46-1）的处置：守卫的范围放宽、这一页自己漏写的三个目录、四份生成脚本的退出码（3b 节）。")
rep('"pre-merge-80.sh")}', '"pre-merge-80.sh", "patch-test2.py", "patch-test2b.py", "patch-test2c.py", "patch-readmes2.py", "patch-mk-exit.py", "patch-mk-exit-b.py")}')
rep('"pytest-first.out": W + "pytest-a.txt",',
    '"pytest-first.out": W + "pytest-a.txt",' + NL +
    '             "tdd/scope2-red-on-ba8a23b7.out": W + "tdd/scope2-red-on-ba8a23b7.out", "tdd/scope2-green.out": W + "tdd/scope2-green.out", "tdd/m35-regen.out": W + "tdd/m35-regen.out",' + NL +
    '             "tdd/exit-before.out": W + "tdd/exit-before.out", "tdd/exit-after.out": W + "tdd/exit-after.out",' + NL +
    '             "reviews/review46-1.md": W + "review46-1.md", "reviews/review46-1-prompt.md": W + "review46-1-prompt.md", "reviews/first_version_probe.py": W + "first_version_probe.py",')
rep("assert NKD == 47, NKD", "assert NKD == 53, NKD      # 第二版（范围放宽之后）：表里六页 53 处")
rep("assert (NALL, NDALL, NFIX, NFIXD, NKD) == (12, 58, 6, 11, 47), (NALL, NDALL, NFIX, NFIXD, NKD)",
    "NKD1 = sum(len(THEN[k]) for k in THEN if k in KG); assert NKD1 == 47, NKD1      # 第一版（只认四类名字）的时候表里六页的处数" + NL +
    "assert (NALL, NDALL, NFIX, NFIXD, NKD1) == (12, 58, 6, 11, 47), (NALL, NDALL, NFIX, NFIXD, NKD1)")
rep('+ [(k, None) for k in sorted(OWN) if k.startswith("patches/") or k.startswith("premerge/")]',
    '+ [(k, None) for k in sorted(OWN) if k not in {rel for rel, _ in SRC}]')
rep('NALL2 = len([f for f in git("diff", "--name-only", MC, C1).split(NL) if f])' + NL, 'NALL2 = len([f for f in git("diff", "--name-only", MC, C1).split(NL) if f])' + NL + r'''# ---------------- 事实：第二个提交（只读审查 review46-1 的处置）
def wide_at(rev):      # 第二版的口径连「复现」点到的脚本一起查，所以把每页的 patches/、scripts/ 和 README 整个从 git 里取到临时目录（不碰检出）
    names = [x for x in git("ls-tree", "-r", "--name-only", rev, "--", EVD).split(NL) if x]
    pages = sorted(set(x[len(EVD):].split("/")[0] for x in names if "/patches/" in x or "/scripts/" in x or x.endswith("/README.md")))
    tot = {}
    with tempfile.TemporaryDirectory(dir="/tmp") as td:
        for pg in pages:
            for x in names:
                rel = x[len(EVD):]
                if rel.startswith(pg + "/") and ("/patches/" in rel or "/scripts/" in rel or rel == pg + "/README.md"):
                    dst = os.path.join(td, rel); os.makedirs(os.path.dirname(dst), exist_ok=True)
                    open(dst, "wb").write(subprocess.check_output(["git", "-C", ROOT, "show", rev + ":" + x]))
            tot[pg] = mod.undisclosed(pathlib.Path(td) / pg)
    return {k: v for k, v in tot.items() if v}
W0 = wide_at(MC); W1 = wide_at(C1)
assert (len(W0), sum(len(v) for v in W0.values())) == (16, 69), (len(W0), sum(len(v) for v in W0.values()))
assert (len(W1), sum(len(v) for v in W1.values())) == (10, 58), (len(W1), sum(len(v) for v in W1.values()))
WNEW = sorted(k for k in W1 if k not in KG); assert [k[:3] for k in WNEW] == ["m22", "m35", "m7-", "m8-"], WNEW
NADD = {k[:3]: len(W1[k]) for k in KG}; assert NADD == {"m23": 3, "m24": 9, "m25": 5, "m26": 24, "m27": 3, "m28": 9}, NADD
NDW1 = sum(len(v) for v in W1.values())
NOW = mod.gaps(); assert sorted(NOW) == sorted(KG) and sum(len(v) for v in NOW.values()) == 53, NOW
NPAGES = len(mod.pages_with_scripts(mod.EVIDENCE)); assert NPAGES == 33, NPAGES
NPAGES1 = sorted(p.name[:3] for p in mod.EVIDENCE.iterdir() if p.is_dir() and (p / "patches").is_dir() and any(mod.SCRIPT.match(q.name) for q in (p / "patches").iterdir() if q.is_file()))
assert NPAGES1 == ["m20", "m23", "m24", "m25", "m26", "m27", "m28", "m29", "m30", "m31", "m32", "m33", "m34", "m35", "m36"], NPAGES1
S2R = own_rd("tdd/scope2-red-on-ba8a23b7.out").rstrip(NL).split(NL); S2RT = NL.join(S2R)
assert "3 failed, 2 passed" in S2R[-1] and all("'" + k in S2RT for k in WNEW), S2R[-1]
S2G = own_rd("tdd/scope2-green.out").rstrip(NL).split(NL); assert S2G[-1].startswith("5 passed in "), S2G[-1]; GS2N = S2G[-1]
M35 = own_rd("tdd/m35-regen.out").rstrip(NL).split(NL); assert M35 == ["这一页和重出来的一样（199 行，54 个文件）"], M35
XB = own_rd("tdd/exit-before.out").rstrip(NL).split(NL); XA = own_rd("tdd/exit-after.out").rstrip(NL).split(NL)
assert [l[3:6] for l in XA if l.startswith("== ")] == ["m30", "m32", "m33", "m34"] and [l for l in XB if l.startswith("== ")] == [l for l in XA if l.startswith("== ")]
assert sum(1 for l in XB if "README 多了一行之后：rc=0；这一页写了" in l) == 4 and sum(1 for l in XA if "README 多了一行之后：rc=1；这一页和重出来的不一样" in l) == 4, (len(XB), len(XA))
assert sum(1 for l in XA if "rc=0；这一页和重出来的一样" in l) == 8, XA
EX = ["m30", "m32", "m33", "m34"]
for k in EX:      # 改过的四份脚本：树里的和提交 ba8a23b7 里的不一样，收尾那一句在
    new = git("show", C1 + ":" + EVD + [x for x in git("ls-tree", "--name-only", C1, "--", EVD).split(NL) if x.startswith("m" + k[1:])][0] + "patches/mk" + k + ".py")
    assert 'sys.exit(1)      # 只比对而不一致' not in new, k
    assert 'sys.exit(1)      # 只比对而不一致：退出码不能是 0' in rd(ROOT + "/" + EVD + [x for x in os.listdir(ROOT + "/" + EVD) if x.startswith(k + "-")][0] + "/patches/mk" + k + ".py"), k
RV = own_rd("reviews/review46-1.md").rstrip(NL).split(NL); assert RV[0] == "通过；阻塞 0 条、不阻塞 9 条。" and len(RV) == 134 and sum(1 for l in RV if l.startswith("## B")) == 9, (RV[0], len(RV))
def sha16f(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
RS = sha16f(D + "reviews/review46-1.md"); assert RS == "878d619f20531ce5", RS
assert sha16f(D + "reviews/first_version_probe.py") == "614a9a2132183d2c" and sha16f(D + "reviews/review46-1-prompt.md") == "525a84cb6e7f95af"
NM35 = len([f for f in git("diff", "--name-only", C1, "HEAD").split(NL) if f]) if False else 0      # 这一笔还没有提交，改动数在文档里写（docs-r45b.py）
''')
rep("阶段收尾的其余部分（只读审查整段分支、阶段报告、work/HANDOFF.md）在 PR #80 后面的提交里，这一页到时重出。",
    "整段只读审查（review46-1）的结论在 reviews/ 里，处置在 3b 节；阶段报告和交接（work/p10-product-polish/STAGE-REPORT-2026-12-12.md、work/HANDOFF.md）和这一页在同一个提交里。")
rep('K-086 落成文档守卫（PR #80 的第一笔）")', 'K-086 落成文档守卫；整段只读审查的处置（PR #80）")')
rep('+ " 个目录 " + T("sha256sum -c") + " 都是 rc=0 | " + T("sums.txt") + " |")',
    '+ " 个目录 " + T("sha256sum -c") + " 都是 rc=0；名单沿用上一页，带清单的证据目录一共 48 个，其余的由 " + T("scripts/tests/evidence_checksums_test.py") + " 的 " + T("test_every_manifest_verifies_inside_its_own_directory") + " 管 | " + T("sums.txt") + " |")')
rep('+ T("accept-run.sh") + "）不在内，README 不叫人重跑它们。")',
    '+ T("accept-run.sh") + "）第一版不查——只读审查指出「复现」一节其实叫人重跑这类脚本（review46-1 的 B1），第二个提交把范围放宽，见 3b 节。")')
rep("其中 4 页是误报：第一版把", "其中整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处（共 15 处；只读审查 review46-1 的 B3 更正，记 H-289）：第一版把")
rep("# 第一版报出的页数（误报的 4 页也在内）", "# 第一版报出的页数（多报的 15 处也在内）")
rep('str(NKG) + " 页、" + str(NKD) + " 处；表和树里实际缺的逐项一样才过', 'str(NKG) + " 页、" + str(NKD1) + " 处——第一版的口径，第二版是 " + str(NKD) + " 处，见 3b 节；表和树里实际缺的逐项一样才过')
rep('A("| 脚本 | 停在 |")', 'PG = ["m23", "m24", "m24", "m25", "m25", "m26", "m26", "m27", "m27", "m28"]      # old-gen-probe.sh 的循环顺序：表里的脚本名带上页目录（两份 mk25.py）\nA("| 脚本 | 停在 |")')
rep('for l in RP[:10]:\n    A("| " + T(l.split(" rc=")[0]) + " | "', 'for i, l in enumerate(RP[:10]):\n    A("| " + T(PG[i] + "/" + l.split(" rc=")[0]) + " | "')
rep('A("## 4. 没做的")', r'''A("## 3b. 只读审查之后的加固（review46-1 的 B1、B2、B3、B9；第二个提交）")
A("")
A("整段只读审查的结论在 " + T("reviews/review46-1.md") + "（134 行，sha256 前 16 位 " + T(RS) + "；任务书 " + T("reviews/review46-1-prompt.md") + "）：通过，阻塞 0 条、不阻塞 9 条。和这一页有关的三条，处置如下；其余几条改在六个文档里（work/LOG.md 第 45 轮「处置」一段）。")
A("")
A("**B1 范围放宽。** 第一版只认四类名字，" + T("accept-run.sh") + "、" + T("rerun-*.sh") + " 这些 README 的「复现」其实叫人重跑的脚本没人管，更新说明里「不会再卡在没写的目录上」说满了。第二个提交把范围放宽成：「复现」一节的命令行点到的脚本（放在这一页的 " + T("patches/") + " 或 " + T("scripts/") + " 下）也查；写没写到按名字的前后界算；注释行里提到的、通配的、mktemp 模板不算读（" + T("patches/patch-test2.py") + "、" + T("patches/patch-test2b.py") + "、" + T("patches/patch-test2c.py") + "）。要查的页从 " + str(len(NPAGES1)) + " 页变成 " + str(NPAGES) + " 页。把第二版的测试原样放到第一个提交的树上跑（" + T("tdd/scope2-red-on-ba8a23b7.out") + "）：3 failed、2 passed，" + str(len(W1)) + " 页、" + str(NDW1) + " 处——表里的六页各多出新缺的目录（" + "、".join(T(k) + " " + str(NADD[k]) + " 处" for k in ["m23", "m24", "m25", "m26", "m27", "m28"]) + "），另有四页是表里没有的：" + "、".join(T(x[:3]) + " " + str(len(W1[x])) + " 处" for x in WNEW) + "。")
A("")
A("四页当场补齐：" + T("m7-verdict") + "、" + T("m8") + "、" + T("m22") + " 的 README 是手写的，各补一句（" + T("patches/patch-readmes2.py") + "；" + T("m8") + " 的 " + T("scripts/eval-049.sh") + " 读 /tmp/bot-demo-049、/tmp/dsbot-trial-049，还借 /tmp/bot-demo-047 的运行时；" + T("m22") + " 的 " + T("patches/rerun2.sh") + " 写死 /tmp/bot-demo-047；" + T("m7-verdict") + " 的 " + T("scripts/negmatrix.sh") + " 自己建 /tmp/negmatrix-nope、每次先 rm -rf 它）；" + T("m35") + " 的 README 是 " + T("mk35.py") + " 生成的，脚本补一句、重出（" + T("tdd/m35-regen.out") + "：" + T(M35[0]) + "）。表里六页每一行加上新缺的目录（现在 " + str(NKG) + " 页、" + str(NKD) + " 处）。补完 " + T(GS2N) + "（" + T("tdd/scope2-green.out") + "）。")
A("")
A("**B2 这一页自己漏写的三个目录。** " + T("patches/k086-regen.sh") + " 带着 m29、m30、m32 的生成脚本重出，那三份还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run，「复现」一节原来没写（审查者用 bwrap 把目录挡成空的实测，三个各停在一处）。已补在「复现」一节和两份脚本的头注释里。守卫拦不住这一种（脚本调到的别的脚本读什么不追），所以写在「没做的」里。")
A("")
A("**B3 更正。** 第 3 节「红」那一段原来写「其中 4 页是误报」，不对：整页误报的只有 m31，另五页是多报了几处，m33 没有多报（审查者用 " + T("reviews/first_version_probe.py") + " 把第一版的查法复原、逐页数出来的：13 页 73 处 = 58 + 15）。已改，记 H-289。")
A("")
A("**B9 第 3 条 四份生成脚本的退出码。** " + "、".join(T(x + "/patches/mk" + x + ".py") for x in EX) + " 只比对而不一致的时候原来打印「这一页写了」、退出码 0——单独照 README 跑、只看退出码的人会被骗（入库的核对脚本认的是「这一页和重出来的一样」那一句，拦得住）。改成和 " + T("mk29.py") + " 一样：不带 --write 而不一致就打印「和重出来的不一样」、" + T("sys.exit(1)") + "（" + T("patches/patch-mk-exit.py") + "、" + T("patches/patch-mk-exit-b.py") + "；/tmp 下重出用的原件一起改）。实证：给每页的 README 临时加一行再只比对——改之前四份都是 rc=0（" + T("tdd/exit-before.out") + "），改之后四份都是 rc=1，还原之后都是 rc=0（" + T("tdd/exit-after.out") + "）。四页的 README 没变，只换了脚本和清单；" + T("patches/k086-regen.sh") + " 还是 PASS。")
A("")
A("## 4. 没做的")''')
rep('A("- 没有把 m23 到 m28 六页的 README 补齐（原件清掉了，见上）；它们的文件和清单不受影响。")',
    'A("- 没有把 m23 到 m28 六页的 README 补齐（原件清掉了，见上；第一版口径 47 处，第二版 53 处）；它们的文件和清单不受影响。")' + NL +
    '    A("- 守卫不追传递依赖（脚本调到的别的脚本读什么），也看不见拼出来的路径：" + T("post-merge-*.sh") + " 调的 " + T("accept-run.sh") + " 写死的 /tmp/bot-demo-047、这一页 " + T("patches/k086-regen.sh") + " 带的那三份生成脚本读的三个目录，靠各页 README 自己写一句。")')
rep('"premerge/doc-guards.txt": "四个文档守卫的输出", "premerge/verify.txt": "m37 的核对脚本那一步的输出", "premerge/sums.txt": "15 个目录的清单校验"}',
    '"premerge/doc-guards.txt": "四个文档守卫的输出", "premerge/verify.txt": "m37 的核对脚本那一步的输出", "premerge/sums.txt": "15 个目录的清单校验",' + NL +
    '         "patch-test2.py": "守卫放宽范围（第一份补丁）", "patch-test2b.py": "造假页那几步改对", "patch-test2c.py": "注释行、通配不算读；表里六页补上新缺的目录",' + NL +
    '         "patch-readmes2.py": "m7-verdict、m8、m22 的 README 和 m35 的 mk35.py 各补一句", "patch-mk-exit.py": "mk30、mk32 的收尾改成不一致就退出码 1", "patch-mk-exit-b.py": "mk33、mk34 的收尾（同上）",' + NL +
    '         "tdd/scope2-red-on-ba8a23b7.out": "第二版的守卫在第一个提交的树上跑（红）", "tdd/scope2-green.out": "第二版补完之后的绿", "tdd/m35-regen.out": "m35 重出之后只比对",' + NL +
    '         "tdd/exit-before.out": "四份生成脚本改之前：README 多一行，退出码还是 0", "tdd/exit-after.out": "四份生成脚本改之后：退出码 1，还原之后 0",' + NL +
    '         "reviews/review46-1.md": "整段只读审查的结论（审查者写的；原件在 /tmp/r45-review，这里留一份）", "reviews/review46-1-prompt.md": "审查任务书", "reviews/first_version_probe.py": "审查者复原第一版查法的脚本（B3 的证据）"}')
rep('+ " 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面）：")',
    '+ " 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面；它们带着自己那一页的生成脚本，还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run（只读审查 review46-1 的 B2）；审查结论的原件在 /tmp/r45-review）：")')
io.open(p, "w", encoding="utf-8").write(s)
print("patch-mk37d 写回", s.count(NL), "行")
