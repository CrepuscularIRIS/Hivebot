# m37 · 第 45 轮：PR #79 的合并记录和合并后的回测；K-086 落成文档守卫；整段只读审查的处置（PR #80）

基座 DS-Bot 0.4.7（这一笔没动产品代码、安装器、教程和插件，回测测的是主线合并之后的样子）。这一页记两样。一是 PR #79（第 44 轮第一笔，证据 m36）的合并和合并之后的回测——PR #79 合并之后没有再另开「只记上一次合并」的 PR（那样一轮套一轮），并进阶段收尾这一笔记。二是 K-086 落成文档守卫：`scripts/tests/evidence_readme_sources_test.py` 的先红后绿，连同补齐的六个旧页。读数都是 `patches/mk37.py` 从输出文件和 git 里读的。整段只读审查（review46-1）的结论在 reviews/ 里，处置在 3b 节；阶段报告和交接（work/p10-product-polish/STAGE-REPORT-2026-12-12.md、work/HANDOFF.md）和这一页在同一个提交里。

## 1. 合并（PR #79）

- 命令：`gh pr merge 79 --merge`；gh 自己的输出没有留，只有外面记的退出码那一行（`pr-merge.txt`）。
- gh 记的（`pr-merge.json`）：`mergedAt 2026-12-12T23:00:31Z`，当地 18:00:31；头 `c9d647ec`；合进 `main`；状态 `MERGED`。
- 合并提交 `f86ad56a`：父提交 `f095e31f`（PR #78 的合并提交）和 `c9d647ec`；树和 `c9d647ec` 的相同；提交时刻 `2026-12-13T07:00:30+08:00`（`merge.txt` 是脚本用 git 和 gh 的记录生成的）。
- PR #79 一共三个提交，从新到旧 `c9d647ec`、`038728a7`、`6db1ddb7`；相对 `f095e31f` 改了 40 个文件 = m36 32 + m35 2 + 六个文档 6；`scripts/`、`app/` 一个文件都没动。

## 2. 合并后的回测（都在 `f86ad56a` 的干净检出上）

驱动是作者写的 `patches/post-merge-79.sh`（游离检出 /tmp/bot-wt/r45pm79，跑之前 `git status --porcelain` 为空；输出写 /tmp/r44-run/postmerge79/）。全量 pytest 起跑 2026-12-12 18:00:49，收 18:04:33（驱动输出末行）。

| 步骤 | 读数 | 原件 |
|---|---|---|
| 全量 `python3 -m pytest -q -p no:cacheprovider scripts/tests` | `478 passed, 11 subtests passed in 218.16s (0:03:38)`；退出码 0 | `pytest.txt` |
| model_check | `pass=15 fail=0`；退出码 0 | `model-check.txt` |
| 三个文档守卫 | `37 passed in 2.30s`；退出码 0 | `doc-guards.txt` |
| m36 入库的 `verify-r42.sh` | PASS：三个文档脚本严跑、最后一个再干跑，六个文档和提交里的逐字节相同，m36 重出一样（129 行，32 个文件），两页的 `ext-test.py` PASS | `verify.txt`、`verify/verify.out` |
| m1 到 m36 的清单 | 13 个目录 `sha256sum -c` 都是 rc=0；名单沿用上一页，带清单的证据目录一共 48 个，其余的由 `scripts/tests/evidence_checksums_test.py` 的 `test_every_manifest_verifies_inside_its_own_directory` 管 | `sums.txt` |
| 改动范围 | `scripts/`、`app/` 相对 `f095e31f` 的改动 `[]`；不在证据目录和六个文档里的改动数 0 | `driver.out` |

入库的验收清单没有重跑，理由同 m36 第 3 节：相对 `f095e31f` 的全部改动只有 m35、m36 和六个文档，清单的第 2 到 12 步、它调的脚本和演示脚本都不读它们；第 1 步的全量 pytest 读文档和清单，那一步就是上面跑过的全量。整份驱动输出（10 行）在 `driver.out`，末两行 `POST-MERGE RESULT: PASS`、`driver rc=0`。

## 2b. 这一笔第一个提交合并之前的整遍（`ba8a23b7` 的干净检出上）

驱动是作者写的 `patches/pre-merge-80.sh`（游离检出 /tmp/bot-wt/r46pm80，跑之前 `git status --porcelain` 为空；输出写 /tmp/r45-run/premerge80/）。全量 pytest 起跑 2026-12-12 18:49:45，收 18:53:29。第一个提交相对 `f86ad56a` 改了 57 个文件；`scripts/`、`app/` 里只多了一条测试（`scripts/tests/evidence_readme_sources_test.py`）；不在证据目录、六个文档和这一条测试里的改动数 0——入库的验收清单不用重跑的依据（清单上一次整遍跑是 PR #77 合并之后，见 m35）。

| 步骤 | 读数 | 原件 |
|---|---|---|
| 全量 | `483 passed, 11 subtests passed in 217.19s (0:03:37)`；退出码 0——带着 K-086 那条守卫的 483 条第一次整遍全过 | `premerge/pytest.txt` |
| model_check | `pass=15 fail=0`；退出码 0 | `premerge/model-check.txt` |
| 四个文档守卫 | `42 passed in 2.42s`；退出码 0 | `premerge/doc-guards.txt` |
| m37 入库的 `verify-r43.sh` | PASS（六个文档重放后和提交里的逐字节相同、m37 重出一样、守卫 5 passed、`k086-regen.sh` PASS） | `premerge/verify.txt` |
| 清单 | 15 个目录 `sha256sum -c` 都是 rc=0 | `premerge/sums.txt` |
| 汇总 | 11 行，末两行 `PRE-MERGE RESULT: PASS`、`driver rc=0` | `premerge/driver.out` |

## 3. K-086 落成文档守卫（先红后绿）

**规矩。** 每个证据页 `patches/` 里名字是 `mk*.py`、`ext-test*.py`、`verify-*.sh`、`bwrap-verify*.sh` 的脚本写到的每一个 /tmp 顶层目录，README 的「复现」一节都要写到（没有「复现」一节的页查整个 README）；mktemp 的模板不算。别的脚本（`build-*.sh`、`accept-run.sh`）第一版不查——只读审查指出「复现」一节其实叫人重跑这类脚本（review46-1 的 B1），第二个提交把范围放宽，见 3b 节。

**红。** 写成之后第一遍跑在 `f86ad56a` 的树上：1 failed、4 passed，报出 13 页（`tdd/red-first-version.out`）。其中整页误报的只有 m31，m26、m27、m28、m29、m30 另多报了 11 处（共 15 处；只读审查 review46-1 的 B3 更正，记 H-289）：第一版把代码块里以井号开头的注释行当成标题，「复现」一节在第一条注释处就断了（H-286）；改准之后把最终的测试原样放到 `f86ad56a` 的干净检出里跑（`tdd/red-on-f86ad56a.out`）：还是 1 failed、4 passed，报出表里没有的 6 页——`m20`、`m29`、`m30`、`m32`、`m33`、`m34`；连同补不了的 6 页，一共 12 页、58 处（这个数是脚本用同一个查法去查 `f86ad56a` 里的页数出来的）。

**补。** 能补的 6 页、11 处当场补齐：`m29`、`m30`、`m32`、`m33`、`m34` 五页的 README 是各自的 mk 脚本生成的，改原件（`patches/patch-mk-old.py`，改之前先断言原件和树里入库的那一份逐字节相同）再带 --write 重出，每页只动 README、mk 脚本和 SHA256SUMS 三个文件；`m20` 的 README 不是脚本生成的，手补一句。五页重出之后只比对还是「这一页和重出来的一样」，六个清单 `sha256sum -c` 都是 rc=0，清单重出的方法先在没动过的 m31 上验过（`patches/k086-regen.sh`，`tdd/regen.out`；它自己的第一遍 FAIL——目录名抄错、把「检出是干净的」当成了前提——记 H-288，`tdd/regen-first-run.out`）。

**补不了的六页**记在测试的 `KNOWN_GAPS` 里（6 页、47 处——第一版的口径，第二版是 53 处，见 3b 节；表和树里实际缺的逐项一样才过，修好一页就删一行，新页不在这张表里）。它们是规矩之前写的，README 是 mk 脚本生成的，而重出要读的原件已经清掉——`patches/old-gen-probe.sh` 在干净检出里逐个只比对跑过（`tdd/old-gen-probe.out`），10 个生成脚本都是 rc=1：

| 脚本 | 停在 |
|---|---|
| `m23/mk23.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/r36-postmerge/out' |
| `m24/mk24.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r37-soak/soak-out' |
| `m24/mk25.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r37-postmerge' |
| `m25/mk25.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r37-postmerge' |
| `m25/mk25readme.py` | IndexError: list index out of range |
| `m26/mk26.py` | AssertionError: /tmp/bot-r38-accept/summary.txt |
| `m26/mk26readme.py` | SyntaxError: invalid character '（' (U+FF08) |
| `m27/mk27.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r38-postmerge' |
| `m27/mk27readme.py` | IndexError: list index out of range |
| `m28/mk28.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/r39-review1/review-1.md' |

**绿。** `5 passed`（`tdd/green.out`）。两个变异（`patches/k086-mutate.py`；`tdd/mutate.out`）：删掉表里 m28 那一行 → 红，报的是 m28；把 m34 的 README 换回改之前的 → 红，报的是 m34；还原之后绿。

**全量。** 带着这条守卫的第一遍全量（施工的检出里，六个文档还没跟上）：`1 failed, 482 passed, 11 subtests passed in 217.75s (0:03:37)`，挂的是核对 ACCEPTANCE 里 pytest 那一行的守卫——收集到的条数从 478 变成 483。四个文档守卫的读数不在这一页里，在提交说明里（入库脚本跑的）。

## 3b. 只读审查之后的加固（review46-1 的 B1、B2、B3、B9；第二个提交）

整段只读审查的结论在 `reviews/review46-1.md`（134 行，sha256 前 16 位 `878d619f20531ce5`；任务书 `reviews/review46-1-prompt.md`）：通过，阻塞 0 条、不阻塞 9 条。和这一页有关的四条，处置如下；其余几条改在六个文档里（work/LOG.md 第 45 轮「处置」一段）。

**B1 范围放宽。** 第一版只认四类名字，`accept-run.sh`、`rerun-*.sh` 这些 README 的「复现」其实叫人重跑的脚本没人管，更新说明里「不会再卡在没写的目录上」说满了。第二个提交把范围放宽成：「复现」一节的命令行点到的脚本（放在这一页的 `patches/` 或 `scripts/` 下）也查；写没写到按名字的前后界算；注释行里提到的、通配的、mktemp 模板不算读（`patches/patch-test2.py`、`patches/patch-test2b.py`、`patches/patch-test2c.py`）。只认四类名字的时候要查 16 页（m20、m23 到 m37），现在 34 页（第二个提交放宽之后是 33 页，复查补上只写文件名点到的脚本之后 34 页）。把第二版的测试原样放到第一个提交的树上跑（`tdd/scope2-red-on-ba8a23b7.out`）：2 failed、3 passed（红在「最新的两页」和「表外的页」那两条；表和树一致那一条是绿的，因为表里已经加上了新缺的目录），10 页、58 处——表里的六页各多出新缺的目录（`m23` 3 处、`m24` 9 处、`m25` 5 处、`m26` 24 处、`m27` 3 处、`m28` 9 处），另有四页是表里没有的：`m22` 1 处、`m35` 1 处、`m7-` 1 处、`m8-` 2 处。

四页当场补齐：`m7-verdict`、`m8`、`m22` 的 README 是手写的，各补一句（`patches/patch-readmes2.py`；`m8` 的 `scripts/eval-049.sh` 读 /tmp 下的 bot-demo-049、dsbot-trial-049 两个目录，还借 bot-demo-047 的运行时；`m22` 的 `patches/rerun2.sh` 写死 bot-demo-047；`m7-verdict` 的 `scripts/negmatrix.sh` 自己建 negmatrix-nope 这个目录（/tmp 下）、每次先 rm -rf 它）；`m35` 的 README 是 `mk35.py` 生成的，脚本补一句、重出（`tdd/m35-regen.out`：`这一页和重出来的一样（199 行，54 个文件）`）。表里六页每一行加上新缺的目录（现在 6 页、53 处）。补完 `5 passed in 0.16s`（`tdd/scope2-green.out`）。

**B2 这一页自己漏写的三个目录。** `patches/k086-regen.sh` 带着 m29、m30、m32 的生成脚本重出，那三份还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run，「复现」一节原来没写（审查者用 bwrap 把目录挡成空的实测，三个各停在一处）。已补在「复现」一节和两份脚本的头注释里。守卫拦不住这一种（脚本调到的别的脚本读什么不追），所以写在「没做的」里。

**B3 更正。** 第 3 节「红」那一段原来写「其中 4 页是误报」，不对：整页误报的只有 m31，另五页是多报了几处，m33 没有多报（审查者用 `reviews/first_version_probe.py` 把第一版的查法复原、逐页数出来的：13 页 73 处 = 58 + 15）。已改，记 H-289。

**B9 第 3 条 四份生成脚本的退出码。** `m30/patches/mk30.py`、`m32/patches/mk32.py`、`m33/patches/mk33.py`、`m34/patches/mk34.py` 只比对而不一致的时候原来打印「这一页写了」、退出码 0——单独照 README 跑、只看退出码的人会被骗（入库的核对脚本认的是「这一页和重出来的一样」那一句，拦得住）。改成和 `mk29.py` 一样：不带 --write 而不一致就打印「和重出来的不一样」、`sys.exit(1)`（`patches/patch-mk-exit.py`、`patches/patch-mk-exit-b.py`；/tmp 下重出用的原件一起改）。实证：给每页的 README 临时加一行再只比对——改之前四份都是 rc=0（`tdd/exit-before.out`），改之后四份都是 rc=1，还原之后都是 rc=0（`tdd/exit-after.out`）。四页的 README 没变，只换了脚本和清单；`patches/k086-regen.sh` 还是 PASS。

## 3c. 复查（review46-2）的处置（第三个提交）

第二个提交请同一位审查者复查，结论在 `reviews/review46-2.md`（86 行，sha256 前 16 位 `929c7e07449a7199`；任务书 `reviews/review46-2-prompt.md`）：通过；阻塞 0 条、不阻塞 10 条。九条的处置属实八条，B1、B8、B9 第 2 条部分属实。十条都在第三个提交处置；和这一页有关的是：

- **C2 这一页第 1 节的算式。** 原来是「40 = m36 32 + m35 0 + 6」，加起来不对：`patches/mk37.py` 里留了一行死代码把算好的 m35 改动数盖成 0（H-296）。删掉，重出；文档脚本里加了一条断言。
- **C7 守卫只认带目录前缀的写法。** 只写文件名点到的脚本不在范围。第三个提交补上（`BARE` 正则，文件要在这一页的 `patches/` 或 `scripts/` 下）：要查的页 34 页，表没变。第三版的测试放到第二个提交的树上跑是 `1 failed, 4 passed in 0.29s`——红在这一页自己的 `docs-r45b.py`，它生成的幻觉日志那一行写着那个目录的全名；改掉那一行文字之后 `5 passed in 0.19s`（`tdd/scope3-red-on-0a080610.out`、`tdd/scope3-green.out`）。`docs-r45b.py` 因此改了四处文字——为守卫改的这一处，跟着 34 页和更新说明的说法改的三处（第三次复查 review46-3 的 N4）——六个文档重放了一遍。
- **C3、C8、C9 测试的说明和这一页里的三处。** 测试的说明里留着占位没填；3b 节「四份生成脚本的退出码」那一句把文件名拼错；3b 节开头写「三条」，实为四条。都改了（H-297）。
- **C1、C4、C5、C6、C10 改在六个文档、阶段报告和交接里**（`work/LOG.md` 第 45 轮「复查」一段）。
- **顺带看到的**：`work/tickets/receipts/T28b.md` 里一段没合并干净的冲突块（第 27 到 43 行：HEAD 一侧 14 行、feat/T28b 一侧是空的；2026-11 的回执）——保留 HEAD 一侧，删三行标记（复查只看到末尾的两行，其实上面还有一行）。

## 4. 没做的

- 没有把 m23 到 m28 六页的 README 补齐（原件清掉了，见上；第一版口径 47 处，第二版 53 处）；它们的文件和清单不受影响。
- 守卫不追传递依赖（脚本调到的别的脚本读什么），也看不见拼出来的路径：`post-merge-*.sh` 调的 `accept-run.sh` 写死的 bot-demo-047、这一页 `patches/k086-regen.sh` 带的那三份生成脚本读的三个目录，靠各页 README 自己写一句。
- 这一条守卫只查「写没写到」，不查脚本是不是真的有回退——回退是 m35、m36 两页各自的 `ext-test.py` 核的。
- 第二个提交合并之前的整遍读数不进这一页（它在这个提交之后才跑；并进合并之后的那一次文档更新）；这一页里只有第一个提交的那一份（第 2b 节）。

## 5. 文件表（69 个文件，另有本页和 SHA256SUMS）

| 文件 | 是什么 |
|---|---|
| `merge.txt` | 合并记录（脚本用 git 和 gh 的记录生成） |
| `pr-merge.json` | gh pr view 的记录 |
| `pr-merge.txt` | gh pr merge 的退出码那一行 |
| `driver.out` | 回测驱动的输出（10 行） |
| `pytest.txt` | 全量 pytest 的输出 |
| `model-check.txt` | model_check 的输出 |
| `doc-guards.txt` | 三个文档守卫的输出 |
| `verify.txt` | m36 的核对脚本那一步的输出 |
| `verify/verify.out` | m36 的核对脚本自己的输出 |
| `sums.txt` | 13 个目录的清单校验 |
| `patches/post-merge-79.sh` | 回测的驱动 |
| `tdd/red-first-version.out` | 守卫第一版的第一遍（带误报） |
| `tdd/red-on-f86ad56a.out` | 最终的守卫在没改的 f86ad56a 树上的红 |
| `tdd/green.out` | 绿 |
| `tdd/mutate.out` | 两个变异和还原 |
| `tdd/mut-1-no-m28-row.out` | 变异一的 pytest 输出 |
| `tdd/mut-2-m34-readme-reverted.out` | 变异二的 pytest 输出 |
| `tdd/mut-0-restored.out` | 还原之后的 pytest 输出 |
| `tdd/old-gen-probe.out` | 规矩之前写的页的生成脚本只比对跑的结果 |
| `tdd/regen-first-run.out` | k086-regen.sh 第一遍（FAIL，脚本自己的两处错） |
| `tdd/regen.out` | 五个重出的页、六个清单、m31 的方法核对 |
| `pytest-first.out` | 带着这条守卫的第一遍全量（1 failed：ACCEPTANCE 的 pytest 行还没跟上） |
| `patches/build-53.sh` | 这一笔的入库脚本 |
| `patches/build-54.sh` | 第二个提交的入库脚本 |
| `patches/build-55.sh` | 第三个提交的入库脚本 |
| `patches/docs-r45a.py` | 这一笔的文档脚本 |
| `patches/docs-r45b.py` | 第二个提交的文档脚本（第三个提交改了一处文字） |
| `patches/docs-r45c.py` | 第三个提交的文档脚本 |
| `patches/k086-mutate.py` | 守卫的两个变异 |
| `patches/k086-regen.sh` | 五个重出的页只比对、六个清单校验、m31 的清单方法核对 |
| `patches/mk37.py` | 入库和写这一页 |
| `patches/msg-r45a.txt` | 这一笔的提交说明 |
| `patches/msg-r45b.txt` | 第二个提交的提交说明 |
| `patches/msg-r45c.txt` | 第三个提交的提交说明 |
| `patches/old-gen-probe.sh` | 规矩之前写的页的生成脚本逐个只比对跑 |
| `patches/patch-manager.py` | 经理的两份文件改准之后放进树 |
| `patches/patch-mk-exit-b.py` | mk33、mk34 的收尾（同上） |
| `patches/patch-mk-exit.py` | mk30、mk32 的收尾改成不一致就退出码 1 |
| `patches/patch-mk-old.py` | 给 m29、m30、m32、m33、m34 五页的生成脚本的原件打补丁 |
| `patches/patch-mk37d.py` | 给 mk37.py 加 3b 节和第二个提交的事实 |
| `patches/patch-mk37e.py` | 给 mk37.py 加第二个提交的脚本和「复现」 |
| `patches/patch-mk37f.py` | 给 mk37.py 删死代码、加 3c 节 |
| `patches/patch-readmes2.py` | m7-verdict、m8、m22 的 README 和 m35 的 mk35.py 各补一句 |
| `patches/patch-test2.py` | 守卫放宽范围（第一份补丁） |
| `patches/patch-test2b.py` | 造假页那几步改对 |
| `patches/patch-test2c.py` | 注释行、通配不算读；表里六页补上新缺的目录 |
| `patches/patch-test3.py` | 守卫第三次改（占位填上、裸名字点到的脚本也算） |
| `patches/pre-merge-80.sh` | 合并之前整遍的驱动 |
| `patches/verify-r43.sh` | 这一笔的核对脚本 |
| `patches/verify-r44.sh` | 第二个提交的核对脚本（六个文档退回 ba8a23b7 重放） |
| `patches/verify-r45.sh` | 第三个提交的核对脚本（依次重放 r45b、r45c） |
| `premerge/doc-guards.txt` | 四个文档守卫的输出 |
| `premerge/driver.out` | 合并之前整遍的驱动输出（11 行） |
| `premerge/model-check.txt` | model_check 的输出 |
| `premerge/pytest.txt` | 全量 pytest 的输出（483 条） |
| `premerge/sums.txt` | 15 个目录的清单校验 |
| `premerge/verify.txt` | m37 的核对脚本那一步的输出 |
| `reviews/first_version_probe.py` | 审查者复原第一版查法的脚本（B3 的证据） |
| `reviews/review46-1-prompt.md` | 审查任务书 |
| `reviews/review46-1.md` | 整段只读审查的结论（审查者写的；原件在 /tmp/r45-review，这里留一份） |
| `reviews/review46-2-prompt.md` | 复查任务书 |
| `reviews/review46-2.md` | 复查的结论（审查者写的；原件在 /tmp/r45-review，这里留一份） |
| `tdd/exit-after.out` | 四份生成脚本改之后：退出码 1，还原之后 0 |
| `tdd/exit-before.out` | 四份生成脚本改之前：README 多一行，退出码还是 0 |
| `tdd/m35-regen.out` | m35 重出之后只比对 |
| `tdd/scope2-green.out` | 第二版补完之后的绿 |
| `tdd/scope2-red-on-ba8a23b7.out` | 第二版的守卫在第一个提交的树上跑（红） |
| `tdd/scope3-green.out` | 第三版补完之后的绿 |
| `tdd/scope3-red-on-0a080610.out` | 第三版的守卫在第二个提交的树上跑（红在 m37） |

## 复现

在这个提交的干净检出里（要 /tmp/r44-run 在——PR #79 回测的原件和驱动都在它下面，没有回退；这一笔自己的脚本、说明和先红后绿的输出的原件在 /tmp/r45-run 里：在就和树里入库的那一份逐字节比，不在就只用树里的。`patches/k086-regen.sh` 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面；它们带着自己那一页的生成脚本，还要读 /tmp/r39-review3、/tmp/r38-run、/tmp/r41-run（只读审查 review46-1 的 B2）；审查结论的原件在 /tmp/r45-review）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py      # K-086 的守卫：5 passed
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r43.sh . /tmp/m37-verify   # 六个文档退回 f86ad56a，重放 docs-r45a.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫和 k086-regen.sh
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/k086-regen.sh .   # 五个重出的页只比对、六个清单、m31 的方法（几秒钟到一分钟）
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/old-gen-probe.sh .   # 规矩之前写的页的生成脚本逐个只比对跑（都是 rc=1；约半分钟）
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/post-merge-79.sh f86ad56a   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r45pm79、写 /tmp/r44-run/postmerge79/——会把这一遍的原件盖掉，要留就先拷走）
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/pre-merge-80.sh ba8a23b7   # 第 2b 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r46pm80、写 /tmp/r45-run/premerge80/——会把这一遍的原件盖掉，要留就先拷走）
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r44.sh . /tmp/m37-verify   # 第二个提交的核对：六个文档退回 ba8a23b7，重放 docs-r45b.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫 5 passed、k086-regen.sh、全部清单、阶段报告和交接在
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r45.sh . /tmp/m37-verify   # 第三个提交的核对：六个文档退回 ba8a23b7，依次重放 docs-r45b.py、docs-r45c.py，要和提交里的逐字节相同；m37 重出一样；守卫、k086-regen.sh、全部清单、阶段报告、交接、T28b 的回执
```

m37 里的文件重出：`python3 work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/mk37.py .`（不带 --write 只比对）。

