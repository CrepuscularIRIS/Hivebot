请对 PR #74（第 40 轮）做一次只读审查。规矩不变：只读；不用 sudo、不用 pkill/killall；凭证不打印、不落盘；不跑全量、不跑入库的验收清单、不跑 20 单元和演示（全量和清单作者已经在另一个干净检出上起跑了，结果出来会补在收尾那一笔里）；探针和拷贝放 /tmp/r40-review1/ 下。请用中文。

## 被审对象
- 仓库 CrepuscularIRIS/Hivebot，分支 p10-r40-fixes，提交 `9cb10cef`（基于 PR #73 的合并提交 `c9c39f0e`）。检出在 /tmp/bot-wt/r40-review1（游离在 9cb10cef）。先核：`git -C /tmp/bot-wt/r40-review1 rev-parse --short=8 HEAD` 是 9cb10cef、`git -C /tmp/bot-wt/r40-review1 status --porcelain` 没有输出。不是就停下，把看到的写进结论。
- 看改动：`git -C /tmp/bot-wt/r40-review1 diff --stat c9c39f0e 9cb10cef`、`git -C /tmp/bot-wt/r40-review1 diff c9c39f0e 9cb10cef -- scripts work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts`。提交说明：`git -C /tmp/bot-wt/r40-review1 show -s --format=%B 9cb10cef`。

## 这一笔说自己做了什么
1. **K-085 修掉**：判据脚本 clone 失败时，git 的报错先过 `scripts/lib/clone-source.sh` 新加的 `clone_stderr_safe`——报错里同一串非空白字符里 `://` 后面有 @、? 或 # 的不收，改收一句；读不到报错文件也不收。`ac1-walk.sh`（在 `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/`）和 `scripts/demo/demo-run.sh` 的 clone 失败那一行改成「地址不进输出，**或者**报错不安全，就换掉报错」；`ac1-lib.sh` 取库时三个函数都要认。`scripts/tests/clone_source_test.py` 从 29 条到 38 条。
2. **K-084 钉住**：`scripts/tests/product_docs_tables_test.py` 多一条——读 PLAN 和更新说明的时候各塞一张坏表，查一遍必须报出来，并钉住真正查表的那一条用的就是 `problems_in_scope()`。
3. 收第 39 轮的尾：日志提交第二个提交（3f4d5fab）的复查结论入 m30 的 reviews/；m29 的 README 改一句。文档跟着改（KNOWN-ISSUES、ACCEPTANCE、PLAN、更新说明、work/LOG.md、幻觉日志 H-224）。证据页 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。

## 请核的
A. **K-085 的改法对不对、够不够**（最重要）：
- 那一行的布尔逻辑（`[ rc = 0 ] || { … && …; } || …`）在三种情形下各走哪一支：clone 成功；地址可以写且报错安全；地址不进输出或报错不安全。两份脚本有没有 `set -e` 之类让中间那一支提前退出。
- `clone_stderr_safe` 的正则 `://[^[:space:]]*@|://[^[:space:]]*[?#]`：哪些带着令牌的报错它认不出来（漏），哪些不带令牌的报错会被它误判成不安全（误伤，排错的话少了）。请拿真 git 试（在本机起一个小的 HTTP 服务器做重定向、或用 file:// 和本地路径造失败都行；不要连外网），至少对这几种报错给出判断和证据：服务器 301/302 到带令牌的地址；仓库不存在；口令不对；用户名口令在地址里但口令错；地址的路径段里带令牌。
- 路径段里带令牌的地址：文档里写的是「看不出来，没有防护」。这句话对不对？如果其实是能看出来的（比如重定向后的地址在报错里），指出来。
- 测试是不是真的在跑两份脚本里新改的那一行（不是只做字符串断言）；先红后绿的记录（m30 的 tdd/red-20.txt、green-20.txt）和代码对不对得上。
- 清单和演示的成功路径有没有被这一笔动到。

B. **K-084**：新加的守卫在两种改法下会不会红（m30 的 patches/mut-20.sh 可以在拷贝里重跑）；它自己有没有恒真的断言。

C. **证据页和文档**：
- m30 的 README 里的话和文件对不对：文件表和目录里的文件是不是对得上；`tdd/` 四份输出的尾行和 README 里引的数是不是一致；SHA256SUMS 是不是列全（`sha256sum -c`）。
- `patches/mk30.py` 不带 `--write` 重出这一页，是不是逐字节相同（输出会打「这一页和重出来的一样」）。
- `patches/docs-r40a.py`：在一份拷贝里把六个文档 `git checkout c9c39f0e -- …` 之后带 `--strict-first --write` 跑，结果要和提交里的六个文档逐字节相同；再干跑一遍应该全是「已有」。
- 各份文档里的数：测试收集数（`python3 -m pytest --collect-only -q scripts/tests | tail -n 1`）、ACCEPTANCE 的 pytest 行、幻觉日志 224 条和分类合计、KNOWN-ISSUES 里 K-084、K-085 是不是从第一节挪到了第三节、PLAN 和更新说明里这一轮的话和事实对不对。
- 有没有把话说过头：例如「不再只是推的」「读不到报错文件也不收」「三个函数都要认」。

## 怎么写
- 分两类：**阻塞合并**（改动的行里有和事实对不上的话、正确性或安全问题）；**记录不阻塞**（其余）。只报能拿出证据的，每条带文件、行号、证据。
- 写进 /tmp/r40-review1/review-1.md：第一行写被审的提交和工作区是否干净；结论（通过／不通过）、两类各几条；每条带文件、行号、证据；再列「核过没问题的」「没核的」。不超过 250 行。
- 发给我的最后一条消息：结论、两类各几条、各条标题一行、结论文件路径。