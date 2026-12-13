# m29 · 第 39 轮的日志提交：PR #72 合并之后的回测；对第五笔的复查

**一句话结论**：(1) PR #72（5 个提交，头 `c68f9fb5`）合并之后，在合并提交 `ed3b560e` 的干净检出上全量 459 passed, 7 subtests passed in 214.76s (0:03:34)、`model_check` pass=15 fail=0、三个文档守卫 36 passed；(2) 这一遍没有在主工作区跑：主工作区的暂存区里有另一个会话的 10 个文件，快进脚本按规矩停下，作者没有动它们，所以三项都挪到干净检出上跑（合并提交的树和审过的 `c68f9fb5` 相同，主工作区快进之后就是这棵树）；(3) `c68f9fb5` 的复查（review-r39c）通过：阻塞 0 条、不阻塞 2 条，结论入 m28 的 `reviews/`；两条不阻塞在这个日志提交里处置。(4) 这个日志提交的第一个提交请过一次只读审查（review-r39c，在 2fcea2a2 上）：不通过，阻塞 1 条（work/LOG.md 里一个文件名写错）、记录不阻塞 1 条（两份脚本重复入库），在第二个提交里处置；处置之后还没有请复核。几样读数都是作者跑的；基座 DS-Bot 0.4.7，产品代码、判据脚本没动。

## 主工作区全量、model_check、文档守卫（改在合并提交的干净检出上跑）

- 为什么不在主工作区跑：PR #72 合并之后，主工作区（main，头 `1f3f874c`）的暂存区里有另一个会话的 10 个文件（CLAUDE.md、work/LOG.md、PLAN.md、classroom/ 下 7 个）。快进脚本 ff-main.py 遇到暂存区非空会停（它打印的一句是「主工作区的暂存区里有东西，停。」），这是有意的：那是另一个会话暂存的改动，不是这个会话的，不能动。
- 被测的提交：`ed3b560e`（PR #72 的合并提交）；`git rev-parse ed3b560e^{tree}` 和 `c68f9fb5^{tree}` 相同（复查通过的就是它）；游离检出 /tmp/bot-wt/r39m，跑之前 `git status --porcelain` 为空，起跑时间 2026-12-12 03:49:19（输出文件第一行还带着当时的负载）。
- 读数：全量 459 passed, 7 subtests passed in 214.76s (0:03:34)（`pytest.txt`）；`model_check` pass=15 fail=0（`model-check.txt`）；三个文档守卫 36 passed（`doc-guards.txt`）。三个文件末尾各自的 rc 行都是 0。
- `scripts/lib`、`scripts/demo`、`app` 相对 `1f3f874c` 的改动为空（脚本里核过），所以入库的验收清单、20 单元、演示没有重跑；演示 3 遍这一轮在合并前的 `1f3f874c` 的干净检出上跑过（m28）。
- 驱动的一个毛病，照实记：post-merge72b.sh 的最后一行引号写坏了，三项检查都跑完之后脚本以 2 退出，最后那行「检出是否干净」没有打出来；作者事后手动核过检出是干净的（`git status --porcelain` 0 行）。三项结果不受影响，各自在输出文件里带着 rc 行。
- 主工作区写这一页的时候还停在 `1f3f874c`，等那个会话的暂存区清了再快进。

## 对第五笔的复查

review-r39c 在 `c68f9fb5` 上只核第三次复核 2 条阻塞、6 条不阻塞的处置和第五笔自己新写的行：通过，阻塞 0 条、记录不阻塞 2 条。上次 2 条阻塞都落地；6 条不阻塞 5 条落地，1 条（docs-r39d.py 开头说明那一句）是有意不改、改用记录。它重算过的和 5 个探针的结果都在结论里（m28 的 `reviews/recheck-1.md`、任务书 `reviews/recheck1-prompt.md`）。两条不阻塞——m28 的 README 里 `verify-r39.sh` 还写着「核对四个文档脚本」；「两处小话」的括号里只列了一处——在 m28 的 README 里改掉（mk28.py），没有再请复核。

## 合并

- 合并前核对（记在 PR #72 的正文里，`patches/pr-body-72.md`）：PR 的头是 `c68f9fb5a9af0e9fde5ea873397712e5acca2623`、MERGEABLE、CLEAN；复核用的检出在同一个提交上、`git status --porcelain` 0 行。
- `gh pr merge 72 --merge`：2026-12-12 03:48:13（机器时间），合并提交 `ed3b560e`；PR #72 一共 5 个提交（ea2e08fb、8996cd52、4dd590b5、b85a11c3、c68f9fb5）。

## 没做的

- 入库的验收清单、20 单元、演示没有重跑：判据脚本和被测产品都没变（演示 3 遍见 m28）。
- 主工作区还没有快进（见上）。
- K-083、K-084、K-085 记着没修。

## 文件表（10 个文件，另有本页和 SHA256SUMS）

| 文件 | 是什么 |
|---|---|
| pytest.txt | 全量的输出；第一行写被测的提交、检出的路径、起跑的时间和负载 |
| model-check.txt | model_check 的输出（15 项逐项的 ok 和 rc） |
| doc-guards.txt | 三个文档守卫的输出 |
| patches/ | mk29.py（入库和写这一页）；msg-r39log.txt（日志提交第一个提交的提交说明）；msg-r39log2.txt（日志提交第二个提交的提交说明）；post-merge72b.sh（回测的驱动（在合并提交的干净检出上跑））；pr-body-72.md（PR #72 合并时的正文（含合并前核对的几行）） |
| reviews/ | review-4.md（日志提交的只读审查结论（review-r39c，在 2fcea2a2 上））；review4-prompt.md（它的任务书） |

## 复现

```bash
# 回测（在合并提交的干净检出上；输出写 /tmp/r39-run/postmerge72）
bash patches/post-merge72b.sh ed3b560e
# 重出这一页要 /tmp/r39-run（回测的原件、驱动、提交说明）和 /tmp/r39-review3（复查的结论）在；回测当时用的检出是 /tmp/bot-wt/r39m
# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）
python3 patches/mk29.py <仓库> --write
# m28 那一页（复查的结论入它的 reviews/、两条不阻塞的处置）由 m28 的 patches/mk28.py 写；
# 各份文档由 m28 的 patches/docs-r39a.py 到 docs-r39f.py 一个接一个跑，核对用 m28 的 patches/verify-r39.sh。
```

这一页由 `patches/mk29.py` 写：数从输出文件和 git 里读，不手写。

## 只读审查

日志提交的第一个提交（2fcea2a2）请了一次只读审查（review-r39c；只审那一个提交）：不通过，阻塞合并 1 条、记录不阻塞 1 条；结论和任务书在 `reviews/review-4.md`、`reviews/review4-prompt.md`。阻塞的：work/LOG.md 第 39 轮「复查」那一段把复查结论的文件名写成 review-1.md（那是第一次复核的结论），应为 recheck-1.md。不阻塞的：docs-r39f.py、verify-r39.sh 在 m28、m29 的 patches/ 下各存一份。它重算过的数和事实都对得上，上一轮复查的两条不阻塞都落地（结论文件里列了）。处置（第二个提交）：改那一个词，docs-r39f.py 加一道自查（新段落里写的复核文件对着目录核）；m29 不再存那两份脚本。处置之后的这个提交（3f4d5fab）请了复查，通过（review-r39c；阻塞 0 条、不阻塞 1 条，不阻塞的那一条是自查只核文件名、不核目录；结论和任务书入 m30 的 reviews 目录）。对第五笔 `c68f9fb5` 的复查结论在 m28 的 `reviews/recheck-1.md`。
