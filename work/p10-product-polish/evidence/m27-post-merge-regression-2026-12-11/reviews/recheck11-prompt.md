你是只读审查者。只读、不改任何文件、不提交、不推送、不碰主工作区 /home/lingxufeng/bot，也不碰 /tmp/bot-wt/ 下任何检出和 /tmp/r38-run/ 下的文件（可以读）。中文。这一轮请短：只核下面点到的地方。

## 背景
仓库 CrepuscularIRIS/Hivebot，分支 p10-r38-log，头 53a39d86（日志 PR #71，第 6 个提交），上一个提交 69bdfc30。只收证据、补文档，不动代码。
- 可以读的检出：/tmp/bot-wt/r38log（就在 53a39d86 上；只读，别在里面跑会写文件的命令）。
- 要跑文档脚本做验证，请自己另拿一份带历史的副本，例如：
    mkdir -p /tmp/r38-review5 && git init -q /tmp/r38-review5/repo && git -C /tmp/r38-review5/repo fetch -q /tmp/bot-wt/r38log p10-r38-log && git -C /tmp/r38-review5/repo checkout -q FETCH_HEAD
  （之后要回到某个提交的文档状态，在那个副本里 git checkout <提交> -- <文件> 即可。）
- 文档脚本：work/p10-product-polish/evidence/m26-clone-source-2026-12-11/patches/docs-r38o.py（下称 docs-r38o.py）。它读 /tmp/r38-run/m27-README.md（m27 干净的 README，mk27readme2.py 的产物；别改它），并用 git show 读 d70740c8、69bdfc30 里的文件。用法：python3 docs-r38o.py <仓库> [--write] [--strict-first]。
- 第十次复核的结论：work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/reviews/recheck-10.md。
- 结论写到 /tmp/r38-review5/第十一次复核.md。

## 任务：第十一次只读复核——只看第十次复核 2 条必改、5 条不阻塞的处置（提交 53a39d86）
必改 1（段尾的记号）：work/LOG.md 里第八次复核那一段的段尾现在是不是「（这段记在 H-213 里。）」、没有多余的加粗记号；第十次点名的五处「写着已去掉／都处置了」的说法（ACCEPTANCE、KNOWN-ISSUES、work/LOG.md 的处置段、PR 正文、69bdfc30 的提交说明）现在是不是属实——其中提交说明改不了，看 PR 正文里有没有更正（gh pr view 71 --repo CrepuscularIRIS/Hivebot --json body --jq .body）。
必改 2（三处说法）：AI-HALLUCINATION-LOG.md 里 H-213 第 7 格、H-214 第 3、7 格现在的说法是不是实情；入库的 docs-r38n.py 是不是确实没有再改（git diff d70740c8..53a39d86 -- work/p10-product-polish/evidence/m26-clone-source-2026-12-11/patches/docs-r38n.py）。
不阻塞 1：m26 的 README 文件表 patches 那一行里的补丁名，对着 m26/patches/ 的实际文件核（点名的都要在；m26 里不该有 patch-o*.py）。
不阻塞 2：work/LOG.md 第八次那一段的「三条都改了」那一句。
不阻塞 3：「三份文档里写着六处都写了」这类说法还剩不剩（H-214 第 4 格、work/LOG.md、m27 的 README 第九次那一段）；第十次说字面这样写的只有 f3769235 的提交说明和 H-213 第 7 格——请对着 f3769235、d70740c8 两个提交里的文档自己数一遍。
不阻塞 4：m27/patches/patch-p9.py、patch-o3.py 是不是拿掉了；patch-p12.py 是不是留着原样（work/LOG.md 的处置段说了会这样）。
不阻塞 5：docs-r38o.py 的 m26 文件数是不是数 git 跟踪的文件；和磁盘上的数对不对得上。
工具上的说法（work/LOG.md 第十次复核的处置段、H-215 第 7 格、提交说明），请实测：
  (a) 那一对错的锚点（旧「文档守卫 34 passed。（这段记在 H-213 里。）」→ 新「文档守卫 34 passed。（这段记在 H-213 里）」）现在放进 fwd 是不是报错；
  (b) 从 d70740c8 的文档状态（work/LOG.md、docs/product/AI-HALLUCINATION-LOG.md、docs-public/RELEASE-NOTES.md、docs/product/ACCEPTANCE.md、docs/product/KNOWN-ISSUES.md、m26 的 README.md 这六个文件）带 --strict-first 起跑，是不是每一处都是「已改」或「新加」（没有「已有」）；再干跑一遍是不是七个文件都「内容没变」；
  (c) 从 69bdfc30 的文档状态直接跑，七个文件和 (b) 的结果是不是逐字节相同；
  (d) 新加的 H-215 那一行是不是 8 格、分类行加起来等于主表行数（215）。
另外顺手核：两个证据目录的 SHA256SUMS 列全（sha256sum -c --quiet，rc=0）；三个文档守卫（product_docs_tables_test.py、evidence_checksums_test.py、newcomer_docs_test.py）在只读检出上跑一遍（env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR，-p no:cacheprovider）；69bdfc30..53a39d86 新增的行里没有凭证；提交说明（git log -1 --format=%B 53a39d86）和实际改动对不对得上；凡是这次新写的、提到「第十次复核」的句子，逐句对着 recheck-10.md 核。

## 输出格式（写到文件，并在最后回复里给同样的内容）
1. 结论：通过 / 不通过。
2. 必改（每条：文件:行号 + 原文 + 应改成什么 + 依据）。
3. 不阻塞（同上）。
4. 你核过没问题的（列清单，带数字）。
5. 你没核的。
