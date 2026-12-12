# m37 · 第 45 轮：PR #79 的合并记录和合并后的回测；K-086 落成文档守卫（PR #80 的第一笔）

基座 DS-Bot 0.4.7（这一笔没动产品代码、安装器、教程和插件，回测测的是主线合并之后的样子）。这一页记两样。一是 PR #79（第 44 轮第一笔，证据 m36）的合并和合并之后的回测——PR #79 合并之后没有再另开「只记上一次合并」的 PR（那样一轮套一轮），并进阶段收尾这一笔记。二是 K-086 落成文档守卫：`scripts/tests/evidence_readme_sources_test.py` 的先红后绿，连同补齐的六个旧页。读数都是 `patches/mk37.py` 从输出文件和 git 里读的。阶段收尾的其余部分（只读审查整段分支、阶段报告、work/HANDOFF.md）在 PR #80 后面的提交里，这一页到时重出。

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
| m1 到 m36 的清单 | 13 个目录 `sha256sum -c` 都是 rc=0 | `sums.txt` |
| 改动范围 | `scripts/`、`app/` 相对 `f095e31f` 的改动 `[]`；不在证据目录和六个文档里的改动数 0 | `driver.out` |

入库的验收清单没有重跑，理由同 m36 第 3 节：相对 `f095e31f` 的全部改动只有 m35、m36 和六个文档，清单的第 2 到 12 步、它调的脚本和演示脚本都不读它们；第 1 步的全量 pytest 读文档和清单，那一步就是上面跑过的全量。整份驱动输出（10 行）在 `driver.out`，末两行 `POST-MERGE RESULT: PASS`、`driver rc=0`。

## 3. K-086 落成文档守卫（先红后绿）

**规矩。** 每个证据页 `patches/` 里名字是 `mk*.py`、`ext-test*.py`、`verify-*.sh`、`bwrap-verify*.sh` 的脚本写到的每一个 /tmp 顶层目录，README 的「复现」一节都要写到（没有「复现」一节的页查整个 README）；mktemp 的模板不算。别的脚本（`build-*.sh`、`accept-run.sh`）不在内，README 不叫人重跑它们。

**红。** 写成之后第一遍跑在 `f86ad56a` 的树上：1 failed、4 passed，报出 13 页（`tdd/red-first-version.out`）。其中 4 页是误报：第一版把代码块里以井号开头的注释行当成标题，「复现」一节在第一条注释处就断了（H-286）；改准之后把最终的测试原样放到 `f86ad56a` 的干净检出里跑（`tdd/red-on-f86ad56a.out`）：还是 1 failed、4 passed，报出表里没有的 6 页——`m20`、`m29`、`m30`、`m32`、`m33`、`m34`；连同补不了的 6 页，一共 12 页、58 处（这个数是脚本用同一个查法去查 `f86ad56a` 里的页数出来的）。

**补。** 能补的 6 页、11 处当场补齐：`m29`、`m30`、`m32`、`m33`、`m34` 五页的 README 是各自的 mk 脚本生成的，改原件（`patches/patch-mk-old.py`，改之前先断言原件和树里入库的那一份逐字节相同）再带 --write 重出，每页只动 README、mk 脚本和 SHA256SUMS 三个文件；`m20` 的 README 不是脚本生成的，手补一句。五页重出之后只比对还是「这一页和重出来的一样」，六个清单 `sha256sum -c` 都是 rc=0，清单重出的方法先在没动过的 m31 上验过（`patches/k086-regen.sh`，`tdd/regen.out`；它自己的第一遍 FAIL——目录名抄错、把「检出是干净的」当成了前提——记 H-288，`tdd/regen-first-run.out`）。

**补不了的六页**记在测试的 `KNOWN_GAPS` 里（6 页、47 处；表和树里实际缺的逐项一样才过，修好一页就删一行，新页不在这张表里）。它们是规矩之前写的，README 是 mk 脚本生成的，而重出要读的原件已经清掉——`patches/old-gen-probe.sh` 在干净检出里逐个只比对跑过（`tdd/old-gen-probe.out`），10 个生成脚本都是 rc=1：

| 脚本 | 停在 |
|---|---|
| `mk23.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/r36-postmerge/out' |
| `mk24.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r37-soak/soak-out' |
| `mk25.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r37-postmerge' |
| `mk25.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r37-postmerge' |
| `mk25readme.py` | IndexError: list index out of range |
| `mk26.py` | AssertionError: /tmp/bot-r38-accept/summary.txt |
| `mk26readme.py` | SyntaxError: invalid character '（' (U+FF08) |
| `mk27.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/bot-r38-postmerge' |
| `mk27readme.py` | IndexError: list index out of range |
| `mk28.py` | FileNotFoundError: [Errno 2] No such file or directory: '/tmp/r39-review1/review-1.md' |

**绿。** `5 passed`（`tdd/green.out`）。两个变异（`patches/k086-mutate.py`；`tdd/mutate.out`）：删掉表里 m28 那一行 → 红，报的是 m28；把 m34 的 README 换回改之前的 → 红，报的是 m34；还原之后绿。

**全量。** 带着这条守卫的第一遍全量（施工的检出里，六个文档还没跟上）：`1 failed, 482 passed, 11 subtests passed in 217.75s (0:03:37)`，挂的是核对 ACCEPTANCE 里 pytest 那一行的守卫——收集到的条数从 478 变成 483。四个文档守卫的读数不在这一页里，在提交说明里（入库脚本跑的）。

## 4. 没做的

- 没有把 m23 到 m28 六页的 README 补齐（原件清掉了，见上）；它们的文件和清单不受影响。
- 这一条守卫只查「写没写到」，不查脚本是不是真的有回退——回退是 m35、m36 两页各自的 `ext-test.py` 核的。
- 全量 pytest 的整遍通过读数在提交之后才有（提交之前先核对那一段、合并后的回测），这一页里只有第一遍的那一份。

## 5. 文件表（31 个文件，另有本页和 SHA256SUMS）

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
| `patches/docs-r45a.py` | 这一笔的文档脚本 |
| `patches/k086-mutate.py` | 守卫的两个变异 |
| `patches/k086-regen.sh` | 五个重出的页只比对、六个清单校验、m31 的清单方法核对 |
| `patches/mk37.py` | 入库和写这一页 |
| `patches/msg-r45a.txt` | 这一笔的提交说明 |
| `patches/old-gen-probe.sh` | 规矩之前写的页的生成脚本逐个只比对跑 |
| `patches/patch-mk-old.py` | 给 m29、m30、m32、m33、m34 五页的生成脚本的原件打补丁 |
| `patches/verify-r43.sh` | 这一笔的核对脚本 |

## 复现

在这个提交的干净检出里（要 /tmp/r44-run 在——PR #79 回测的原件和驱动都在它下面，没有回退；这一笔自己的脚本、说明和先红后绿的输出的原件在 /tmp/r45-run 里：在就和树里入库的那一份逐字节比，不在就只用树里的。`patches/k086-regen.sh` 要 /tmp/r39-run、/tmp/r42-run、/tmp/r43-run 在——五个重出的页的原件在那下面）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_readme_sources_test.py      # K-086 的守卫：5 passed
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/verify-r43.sh . /tmp/m37-verify   # 六个文档退回 f86ad56a，重放 docs-r45a.py（先严跑再干跑），要和提交里的逐字节相同；m37 重出一样；守卫和 k086-regen.sh
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/k086-regen.sh .   # 五个重出的页只比对、六个清单、m31 的方法（几秒钟到一分钟）
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/old-gen-probe.sh .   # 规矩之前写的页的生成脚本逐个只比对跑（都是 rc=1；约半分钟）
bash work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/post-merge-79.sh f86ad56a   # 第 2 节整个再跑一遍（约 5 分钟；会开游离检出 /tmp/bot-wt/r45pm79、写 /tmp/r44-run/postmerge79/——会把这一遍的原件盖掉，要留就先拷走）
```

m37 里的文件重出：`python3 work/p10-product-polish/evidence/m37-stage-close-2026-12-12/patches/mk37.py .`（不带 --write 只比对）。

