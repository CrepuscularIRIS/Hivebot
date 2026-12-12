# m28 · PR #71（第 38 轮的日志）合并之后：主工作区的全量和 model_check（2026-12-12 00:03:45–00:07:24，main `1f3f874c`）

**一句话结论**：457 passed, 7 subtests passed in 218.91s (0:03:38)，model_check pass=15 fail=0。PR #71 只收证据和文档（合并提交的树和被审的 `9cc786c8` 相同；`scripts/`、`app/` 相对 PR #70 的合并提交 `5b536066` 一个字节没动），所以入库的验收清单、20 单元、演示 3 遍没有重跑。这些数是作者跑的；这一页、改文档用的脚本和它改的八个文件，记到这里的时候还没有请复核。

## 怎么做的

| 项 | 内容 |
|---|---|
| 被测 | main 的合并提交 `1f3f874c`（PR #71；5b536066 之后 8 个提交，含合并提交；提交时刻 2026-12-12T13:02:18+08:00，美东时间 2026-12-12 00:02:18） |
| 在哪跑 | 主工作区 /home/lingxufeng/bot，带着另一个会话没提交的改动（CLAUDE.md、work/LOG.md、PLAN.md），不是干净检出 |
| 驱动 | `patches/post-merge71.sh 1f3f874c`：先确认主工作区在这个提交上，去掉 DSH_HOME、DSH_PROFILE、DSH_PROFILE_DIR，跑全量 pytest，再跑 `scripts/tests/model_check_test.sh` |
| 时间 | 00:03:45–00:07:24（美东时间，机器本地时钟）；全量起跑时负载 9.31 9.66 10.38 |
| 为什么只跑这两样 | `git diff --stat 5b536066..1f3f874c -- scripts app` 是空的，合并提交的树和 `9cc786c8` 的相同（mk28.py 每次都重新核这两条） |

## 结果

> # 主工作区 main 1f3f874c（带着另一个会话没提交的改动：CLAUDE.md、work/LOG.md、PLAN.md）；2026-12-12 00:03:45；负载 9.31 9.66 10.38
> 457 passed, 7 subtests passed in 218.91s (0:03:38)
> pytest rc=0
> # 主工作区 main 1f3f874c；2026-12-12 00:07:24
> pass=15 fail=0
> model_check rc=0

## 这一页还收了什么

第十二次复核（review-r38f，在 `9cc786c8` 上；通过，必改 0 条、不阻塞 2 条）的结论和任务书入在 m27 的 `reviews/`（recheck-12.md、recheck12-prompt.md）。它指出的两处小地方由 `patches/docs-r39a.py` 改：m26 的 README 文件表里一行的范围；另一处（PR 正文里的引文）改在 PR #71 的正文里，不占提交。`docs-r39a.py` 一共动八个文档：m27 的 README（叠上第十二次那段）、m26 的 README、work/LOG.md、AI 幻觉日志、更新说明、验收表、已知缺陷、PLAN。`patches/verify-r39.sh` 核对它：八个文档分别换成 d70740c8、69bdfc30、53a39d86、9cc786c8 的状态各跑一遍，产物逐字节相同；从 d70740c8 的状态带 --strict-first 起跑，第一遍不许出现「已有」。

## 只读审查

第十二次复核的结论在 m27 的 `reviews/recheck-12.md`。这一页、`docs-r39a.py` 和它改的八个文件还没有请复核。

## 没做的

- 入库的验收清单、20 单元、演示 3 遍没有重跑：判据脚本和被测产品都没变。上一次的结果：清单是 m27 那一遍（14 步一致），20 单元是 `fa85326b` 上的 20/20。
- 演示 3 遍：演示脚本最后一次改是 `bbcce844`，之后只作为入库验收清单的第 12 步单遍跑过，没有再连跑 3 遍——留到这一轮重跑。
- 主工作区的全量带着另一个会话没提交的改动跑的（和 m27 那一次一样）；这一笔之后那三个文件还在，没有动它们。

## 文件

| 目录或文件 | 内容 |
|---|---|
| README.md、SHA256SUMS | 本页；清单（/tmp/r32-run/mksums.py 生成） |
| pytest-main.txt、model-check-main.txt | 主工作区在 `1f3f874c` 上的全量和 model_check 的输出（原样） |
| patches/ | docs-r39a.py（第十二次复核之后改八个文档的脚本）、mk28.py（入库和写这一页）、msg-r39a.txt（这一笔的提交说明）、post-merge71.sh（回测的驱动）、verify-r39.sh（核对 docs-r39a.py 的四条路） |

共 7 个文件，另有本页和 SHA256SUMS（8 行）（这一行定稿时现算，数的是本目录里的文件）。

## 复现

```sh
# 主工作区先在合并提交上；输出写 /tmp/r38-run/postmerge71（已有记录会被盖掉）
bash patches/post-merge71.sh 1f3f874c
# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）
python3 patches/mk28.py <仓库> --write
# 核对改文档的脚本：四个旧状态起跑，八个文件逐字节相同（跑完工作区里是产物，要重新 git add）
bash patches/verify-r39.sh <检出> <输出目录>
```

这一页由 `patches/mk28.py` 写：数从两份输出和 git 里读，不手写。