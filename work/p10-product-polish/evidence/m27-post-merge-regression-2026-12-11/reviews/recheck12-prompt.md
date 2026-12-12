你是只读审查者。只读、不改任何文件、不提交、不推送、不碰主工作区 /home/lingxufeng/bot，也不碰 /tmp/bot-wt/ 下任何检出和 /tmp/r38-run/ 下的文件（可以读）。中文。这一轮很短：只核第十一次复核 1 条必改、2 条不阻塞的处置，别的不要重审。

## 背景
仓库 CrepuscularIRIS/Hivebot，分支 p10-r38-log，头 9cc786c8（日志 PR #71 的第 7 个提交），上一个提交 53a39d86。只收证据、补文档，不动代码。
- 可以读的检出：/tmp/bot-wt/r38log（就在 9cc786c8 上；只读，别在里面跑会写文件的命令）。
- 要跑文档脚本，请自己另拿一份带历史的副本，例如：
    mkdir -p /tmp/r38-review6 && git init -q /tmp/r38-review6/repo && git -C /tmp/r38-review6/repo fetch -q /tmp/bot-wt/r38log p10-r38-log && git -C /tmp/r38-review6/repo checkout -q FETCH_HEAD
  要用到的旧提交（d70740c8、69bdfc30、53a39d86）都在这段历史里。文档脚本会读 /tmp/r38-run/m27-README.md（只读它，别改）。
- 文档脚本：work/p10-product-polish/evidence/m26-clone-source-2026-12-11/patches/docs-r38o.py（下称 docs-r38o.py），用法 python3 docs-r38o.py <仓库> [--write] [--strict-first]。
- 第十一次复核的结论：work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11/reviews/recheck-11.md。
- 结论写到 /tmp/r38-review6/第十二次复核.md。

## 任务：第十二次只读复核（只看 53a39d86..9cc786c8）
必改 1（「那一对错锚点现在起不来」说过了）：
  (a) 起跑前那道检查是不是改严了：把那一对错锚点（旧「文档守卫 34 passed。（这段记在 H-213 里。）」→ 新「文档守卫 34 passed。（这段记在 H-213 里）」）放进 fwd（states 给 d70740c8、69bdfc30），不带 --strict-first 是不是也报「锚点对不上」；
  (b) 四处说法改没改准：work/LOG.md 里第十次复核的「处置」那一段、docs-r38o.py 开头的说明、AI-HALLUCINATION-LOG.md 里 H-215 第 7 格、PR #71 正文（gh pr view 71 --repo CrepuscularIRIS/Hivebot --json body --jq .body；53a39d86 那一行的更正）——有没有哪一处还写着或读起来像「起跑前那道检查拦住了那一对」；
  (c) 说过头的两处：「每一处改动起跑前先对一遍」是不是改成了只说带旧文本的替换、并写明哪些不对旧提交（分类行的条数、m27 那一页的插入、文件数那一行）；脚本说明里是不是写明第八次那段取来后换了两句。
不阻塞 1：docs/product/KNOWN-ISSUES.md:109 现在的说法（第八、九次同一位，第十次、第十一次各换了一位）。
不阻塞 2：三处引文——work/LOG.md 第九次复核那一段和 m27 的 README 第九次那一段里关于 f3769235 提交说明和「六处都写了」的句子；H-213 第 7 格、H-214 第 4 格；PR 正文里 69bdfc30 那一行更正的引文是不是 69bdfc30 提交说明的原文（git log -1 --format=%B 69bdfc30）。
工具说法（work/LOG.md 第十一次复核的「处置」段、提交说明 9cc786c8、PR 正文最后一行），请实测：
  (d) 从 d70740c8 的文档状态（work/LOG.md、docs/product/AI-HALLUCINATION-LOG.md、docs-public/RELEASE-NOTES.md、docs/product/ACCEPTANCE.md、docs/product/KNOWN-ISSUES.md、m26 的 README.md 这六个文件）带 --strict-first 起跑，是不是每一处都是「已改」或「新加」（作者说 21 处 = 已改 13 + 新加 8）；再干跑一遍七个文件是不是都「内容没变」；
  (e) 从 69bdfc30 的文档状态、从 53a39d86 的文档状态分别直接跑，七个文件和 (d) 的结果是不是逐字节相同；
  (f) 这一遍脚本的做法：自己写的段落是不是「整段从旧提交里取、换成这一版的整段」（旧段落不再手抄）；swap/fwd 里 states 的校验是不是每个旧提交都必须正好有一个旧文本出现一次。
另外顺手核：H-216 那一行是不是 8 格；分类 7 + 30 + 27 + 76 + 76 = 216、主表 216 行；RELEASE-NOTES「共 216 条」；两个证据目录的 SHA256SUMS 列全（sha256sum -c --quiet，rc=0）；三个文档守卫（product_docs_tables_test.py、evidence_checksums_test.py、newcomer_docs_test.py；跑的时候 env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR，加 -p no:cacheprovider，最好在自己的副本里跑）；53a39d86..9cc786c8 新增的行里没有凭证；提交说明（git log -1 --format=%B 9cc786c8）和实际改动对不对得上；新写的、提到「第十一次复核」的句子逐句对着 recheck-11.md 核；入库的 recheck-11.md 和 /tmp/r38-review5/第十一次复核.md 是不是逐字节相同。

## 输出格式（写到文件，并在最后回复里给同样的内容）
1. 结论：通过 / 不通过。
2. 必改（每条：文件:行号 + 原文 + 应改成什么 + 依据）。
3. 不阻塞（同上）。
4. 你核过没问题的（列清单，带数字）。
5. 你没核的。
