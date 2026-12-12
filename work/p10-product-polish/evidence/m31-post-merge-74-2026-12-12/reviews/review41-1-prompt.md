请对 PR #75（第 41 轮第一笔）做一次只读审查。规矩：只读；不用 sudo、pkill、killall；凭证不打印、不读 ~/.dsh 里的文件；不跑全量、验收清单、20 单元、演示；草稿放 /tmp/r41-review/ 下（自己建），不在被审的检出里留东西。请用中文。

## 被审对象
- PR：https://github.com/CrepuscularIRIS/Hivebot/pull/75，两个提交：9eb7fa4d（m30 的 patches/docs-r40f.py 用法行改正，4 个文件）、301be4ee（证据页 m31 + 五个文档）。上一个提交（主线）是 51523a64（PR #74 的合并提交）。
- 检出：/tmp/bot-wt/r41-review（我建好了，在 301be4ee）。先核 git -C /tmp/bot-wt/r41-review rev-parse --short=8 HEAD 是 301be4ee、git status --porcelain 没有输出。不是就停下，把看到的写进结论。要重放什么就在一份拷贝里做（cp -r 到 /tmp/r41-review/copy），别动这个检出。
- 先看：git -C /tmp/bot-wt/r41-review diff --stat 51523a64 301be4ee；两个提交的说明 git show -s --format=%B 9eb7fa4d、301be4ee；证据页 work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/README.md。

## 这个 PR 说什么
1. PR #74 合并：合并提交 51523a64（06:17:34；父提交 c9c39f0e 和 23f98d44，树和 23f98d44 的相同）。合并后在它的干净检出上回测：定向 76 passed, 7 subtests passed in 5.49s；全量 470 passed, 11 subtests passed in 218.41s；model_check pass=15 fail=0；m30 入库的核对脚本（六步）PASS；六个证据目录 sha256sum -c 都是 rc=0。
2. 截图入库 20 张（第 40 轮验收清单在 9cb10cef 上那一遍留下的），README 第 3 节有逐张的说明。
3. 改掉 m30 的 docs-r40f.py 第 4 行的用法（docs-r40e.py → docs-r40f.py，只动说明）；核对脚本在那一笔的干净检出上重跑 PASS。
4. 幻觉日志 H-231（上面那个用法行）、H-232（第 40 轮收尾清理时删了入库脚本还要读的原件 /tmp/r39-run/postmerge40b/verify2/verify.out，报了一次假的 FAIL；从库里 m30 的 verify-2.out 恢复）。
5. 文档：work/LOG.md（第 40 轮补第五个提交的复查结果和合并；新开第 41 轮一节）、PLAN、ACCEPTANCE、更新说明。

## 请核这些（能重算的重算）
- 数：m31 的 pytest.txt、model-check.txt、targeted.txt、verify-m30-six-step.out、driver.out 和文档里引的数对不对；pr-merge.json 和 git（父提交、树）对不对；git log 里合并提交的时刻带着提交自己的时区（README 第 1 节有一句说明）——文档里写的 06:17:34 对不对。
- 截图：shots/ 下是不是 20 张、尺寸和 README 表里写的一样（foot 三张 1319×859，其余 1320×860）；mk31.py 里 SHOT_SHA 的二十个值和文件对不对。请至少亲眼打开这几张，核 README 里对应那一行说的话：clean-install/01-first-screen.png（左栏只有 Chief、没有「SuperAgent 记账」）、clean-install/02-first-screen-with-key.png（左栏有「SuperAgent 记账」）、demo/after-uninstall-1.png（没有「SuperAgent 记账」了）、fi/03-wrong-key.png（「refused this request (400)」「No connected db.」）、foot/02-plugins.png（Installed plugins 里有 SuperAgent，开关开着）。
- m30 的改动：git diff 51523a64 9eb7fa4d 是不是只有那 4 个文件、docs-r40f.py 是不是只改了第 4 行；python3 work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/mk30.py <拷贝的检出> 干跑是不是「一样」；想重放就跑 bash work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/patches/verify-r40.sh <拷贝> /tmp/r41-review/verify-m30（要 /tmp/r39-run 在）。它依赖的原件 /tmp/r39-run/postmerge40b/verify2/verify.out 是从库里 m30 的 verify-2.out 恢复的——核这两个文件是不是逐字节相同，文档里对这件事的说法（work/LOG.md 第 41 轮「又出的错」、H-232、m31 README 第 4 节）准不准。
- 文档：work/LOG.md 第 40 轮末尾（「处置（第五个提交）」那一段、「合并（PR #74；作者）」那一段）和第 41 轮一节；PLAN 的「主工作区快进到 51523a64」「第 40 轮的收尾」「第 41 轮」「运行目录归档」四行；ACCEPTANCE 的 pytest 那一行（「整遍跑过的七次」的先后、51523a64 那一次）和 §4 的 m31 行；更新说明最上面一节的「合并」「作者的更正」「只读审查」三条；幻觉日志 H-231、H-232、分类表（事实记错 40、工具误用 80）、版本行。这些话和事实、和 m31 里的文件对不对得上。
- 这一轮的核对脚本：bash work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/patches/verify-r41.sh <拷贝> /tmp/r41-review/verify（五个文档从 51523a64 重放；跑完 git status --porcelain 应该是空的）。入库脚本 build-41.sh 里「目标路径在 HEAD 里有了就不放」那一段，可以在拷贝里试它挡不挡得住。
- 三个文档守卫（scripts/tests/product_docs_tables_test.py、evidence_checksums_test.py、newcomer_docs_test.py）可以跑：env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider <这三个文件>。

## 怎么写
- 分类：阻塞合并、记录不阻塞。只报能拿出证据的，每条带文件、行号、证据（命令和输出）。没核的也列出来。
- 写进 /tmp/r41-review/review-1.md（不超过 120 行）：第一行写被审的提交和检出是否干净；结论（通过／不通过）、两类各几条；每条一段；再列「核过没问题的」「没核的」。
- 发给我的最后一条消息：结论、两类各几条、各条标题一行、结论文件路径。
