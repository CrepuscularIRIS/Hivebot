第五次复核，很短（15 分钟以内）：只看 PR #70 最后一个提交 62818493（b33d3703..62818493，只动文档和 scripts/tests/product_docs_tables_test.py 一个测试文件）和 PR #70 的正文。结论写到 /tmp/r38-review2/recheck-5.md（开头一段写「通过 / 不通过」，必改、不阻塞分列，每条附文件和行号）。

检出（游离；不要碰 /tmp/bot-wt/r38）：
    git -C /home/lingxufeng/bot worktree add --detach /tmp/bot-wt/r38-review6 62818493
审完自己把这个 worktree 删掉；跑测试前先 unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR，HOME 和临时目录放在 /tmp/r38-review2/home、/tmp/r38-review2/tmp。不打印凭证，不改任何被审的文件。

请核：
1. 你第四次的 5 条改到位没有：
   - 第 1 条：证据页 README（work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md）里第六遍清单的时间窗，和 work/LOG.md 第六遍那一段的起跑时刻、清单的起止——对着 rerun-6-driver.out 和 rerun-accept-6/out/01-pytest.txt 核。
   - 第 2 条：「它的补做 4 项」那一句现在和 mutations/on-a592d613-mut3b.txt 对不对得上。
   - 第 3、4 条：work/p10-product-polish/PLAN.md 第 69 行、docs/product/AI-HALLUCINATION-LOG.md 第 271 行。
   - 第 5 条：docs/product/KNOWN-ISSUES.md 的 K-083 那一行写得对不对（对照你自己的 10 项和输出）。
2. 守卫的改动对不对：scripts/tests/product_docs_tables_test.py 现在按 GFM 数格（行内代码里没转义的竖线也算分隔符，反斜杠加竖线不算），范围加了 PLAN.md 和 docs-public/RELEASE-NOTES.md，测试 11 → 12 条。请实跑它，并再写 5–8 项你自己的变异试试（比如把转义的识别去掉、把范围缩回 docs/product、分隔行的判断放宽）。有没有误伤：七份文档里别的表现在都过，是不是因为本来就没有别的行内代码里带竖线。
3. 新写的几段准不准：README「只读审查」里第四次复核那一段和处置表；AI-HALLUCINATION-LOG 的 H-207、H-208 两行和版本行、分类计数（实数 208 行）；RELEASE-NOTES、ACCEPTANCE 的 pytest 行（456）、PLAN 的 K-083 一行；work/LOG.md 末尾三段。作者自己又查出两处：PLAN 里 K-082 那一行和 PR 正文把第九遍写成了第八遍——现在改对了没有，别处还有没有同样的错（「第八遍」「第九遍」在所有文档和 PR 正文里的用法）。
4. PR #70 的正文（gh pr view 70 --repo CrepuscularIRIS/Hivebot --json body --jq .body）：「数」那一节第八遍、第九遍两条，提交表最后一行，「只读审查」第四次那一段，「没做的」。
5. b33d3703..62818493 新增的行里有没有凭证、占位、坏表；个人路径是不是只在证据目录的 patches/ 和 reviews/ 里。
6. 文件数那一句（README「共 825 个文件，另有本页和 SHA256SUMS（826 行）」）和实数对不对。

不用看：以前四次核过又没改的部分；全量、清单、20 单元不用重跑。