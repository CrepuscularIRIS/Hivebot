# PR #66 返修复核（recheck）—— 结论

- 审查者：review-r36（只读子代理）；2026-12-10 23:35 起，America/New_York
- 被审：头提交 8ec3b738（比上一遍审的 68b26811 多两个：8135dd22、8ec3b738）
- 检出：/tmp/bot-wt/r36-review（detached，审完已删，退出码 0）
- 上一遍的结论：/tmp/r36-review/review.md（不通过，必改 2、不阻塞 12）

## 结论

**通过。** 必改 0 条；不阻塞 9 条（都是返修没跟上的小处和措辞，不需要重跑；第 1–4 条建议合并前顺手改）。

- 上一遍必改 1、2 的 18 处都改到了，对用户的说法是对的（措辞上有一处不准，见不阻塞 5）。
- 不阻塞 5 到 10 的处理都对；不阻塞 1（K-068 的说法）也改了。
- K-069 到 K-072、H-160 到 H-162 的说法和我的记录对得上；计数 71、162、356 都对。
- 两个提交新增的文件里没有不该进公开仓的东西。
- 被审：8ec3b738（8135dd22 + 8ec3b738），比上一遍多 25 个文件、930 行。

## (1) 必改 1、2 的每一处

必改 1（「中位数 12.3 秒」）8 处都改了：RELEASE-NOTES.md:6、ACCEPTANCE.md:57、KNOWN-ISSUES.md:90（K-067）、PLAN.md:106、work/LOG.md:2840、m22 README:3、:38、m3-soak-20 README:113。新写法是「结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒」，并写明脚本印的 12.3 秒是按时间顺序取的中间一个。这四个数和我用 soak.json 复算的一致。旧句子只剩在引述里（H-160、soak.out:55、review-1.md、m3 README:115 的引文、fix-r1.py）。

必改 2（「Chief 只回一句 [PASS]」）10 处都改了：KNOWN-ISSUES.md:55（K-064）、ACCEPTANCE.md:92、RELEASE-NOTES.md:18、:20、DEMO-SCRIPT.md:103、PLAN.md:105、m21 README:3、:22、:34、AI-HALLUCINATION-LOG.md:180（H-152）。判据脚本没动，口径不变这一点在 RELEASE-NOTES.md:20 写明了。

对用户的说法：
- RELEASE-NOTES.md:18（第 1 遍不过是因为 Chief 没有出声，回的是界面不显示的静默话）——对。
- RELEASE-NOTES.md:20 的「注意」——意思对，「把这一轮走完了」这个词不准（不阻塞 5）。
- DEMO-SCRIPT.md:103「Chief 多半会接着说一句收尾、多半带上文件名；有时它不出声……不是丢了消息」——对。「多半带上文件名」有据：rerun-2 三遍里带文件名的收尾是 1/2、1/2、1/1 条，作者重跑第 1 遍 1/1。
- 全仓再搜一遍旧的写法，只剩两处脚本文档串（不阻塞 9）。

## (2) 不阻塞 5 到 10 的处理

- 5 PLAN.md:69：去掉了「后两条未修」，K-067 改成「暖场会误判」，写明 K-069 到 K-072、共 71 条；:70、:103 两句过时的话也改了。
- 6 幻觉日志 :21 改成「有三条：H-01、H-12、H-159；H-153 算不算由用户定」；:185（H-157）写明结论行是 `FAIL (17)`、13 指被挡的单元数。
- 7 m22 README 三处：:29「22 项里 2 项存活」；:88 文件表补全；:40 改成「起跑时没有直接数应用，只有驱动的前提检查通过这一条间接证据」。
- 8 三个证据页里的 40 个「¤」都换回反引号了（m1-main-path、m3-soak-20、m21 的 README，全仓已无残留）。
- 9「六张截图」改了（m22 README:49、H-159）：归档脚本列了 5 个文件名、走查脚本每遍出 4 张、三遍应有 12 张——和 `main-path-walk.sh` 的 4 处截图调用（:106、118、134、159）对得上。
- 10 ACCEPTANCE.md:7 的标点改了。
- 不阻塞 1（K-068「自己认群」和实际流程不符）：m22 README:23、KNOWN-ISSUES.md:91、RELEASE-NOTES.md:5、mp_group_title_test.py:7、m1 README:101 都改成了实际流程，并指向 K-072。
- 不阻塞 2（验收子代理 AC-5 下三条疑点没处置）：m21 README:37 加了处置表第 8 行，记成 K-070。

## (3) K-069 到 K-072、H-160 到 H-162、计数

- 计数都对（脚本数的）：幻觉日志 162 行，H-01 到 H-162 连续，五类 23 + 22 + 57 + 54 + 6 = 162；KNOWN-ISSUES 71 条（K-001 到 K-072，缺 K-045），三张表 21 + 19 + 31 行；`pytest --collect-only` 356 条。
- K-071（KNOWN-ISSUES.md:30）列的 10 项和我变异记录里存活的 10 项一致；K-072（:31）列的四件事和我报告里的一致；H-160 到 H-162 三行的事实和我核的对得上。
- K-069、K-070 两行各有一句不准（不阻塞 6、7）。
- 返修后的变异记录：`reviews/mutation-after-rework-mine.txt` 是 24 项全红，检出 8135dd22，跑前跑后未提交路径 0 条；`mutation-after-rework-reviewer.txt` 是 35 红 10 活，存活的 10 项和我那份相同，跑完干净。我在 8ec3b738 上抽了 4 项（S15、S7 存活，E1 变红，E3 存活），和记录一致。
- `reviews/pytest-after-rework.txt`：356 passed, 3 subtests passed，退出码 0。

## (4) 新增的文件

- 两个提交新增的 930 行做了模式扫描（密钥、令牌、带令牌的地址、邮箱、IP、二维码内容）：没有命中，也没有二进制。
- 我的四份文件（`review-1.md`、`mutations-reviewer.txt`、`mutate-reviewer.py`、`mutation-author-rerun.txt`）和 /tmp/r36-review 里的原件逐字节相同，里面只有路径，没有凭证，也没有会话消息编号。
- 四份 SHA256SUMS（m21 118、m22 69、m1-main-path 15、m3-soak-20 17）条数等于文件数，全部校验通过。
- 文档里没有残留的占位符（`@@…@@` 和上一遍那种反引号占位符之类）。

## (5) 新错和没跟上的地方（都不阻塞；第 1–4 条建议合并前顺手改）

1. **「还没有请人审」有三处没改**，和同页新加的「只读审查」一段矛盾（返修补丁 `fix-r1.py` 只拿这些句子当插入位置的锚点，或者没匹配上）：
   - `docs-public/RELEASE-NOTES.md:11`「**没做的**：这一版（第 35、36 轮的提交）还没有请人审；……」，同页 :9 就是「只读审查（合并前）」。
   - `work/LOG.md:2858`「**没做的。** 这一版（第 35、36 轮）还没有请人审；……」，上面 :2850 起就是审查与返修那段。
   - m22 `README.md:3` 一句话结论的末尾「这一版还没有请人审。」，同页 :51 起写了审查。
   - RELEASE-NOTES.md:10 的「还没有请人复核」（指重跑）是对的，不用动。
2. **m22 `README.md:70` 引用 `reviews/mutation-after-rework.txt`，这个文件不存在**（实际是 `-mine.txt` 和 `-reviewer.txt` 两个）。
3. **m22 `README.md:88` 的 `patches/` 清单漏了 `fill-r1.py`**（8ec3b738 加的，SHA256SUMS 里有它）。
4. **RELEASE-NOTES.md:8 仍是「新增五条（H-155 到 H-159，共 159 条）」**：现在是八条、162 条，发布说明里没提 H-160 到 H-162。
5. **「成员交活之后 Chief 把这一轮走完了」用词不准**（RELEASE-NOTES.md:20、AI-HALLUCINATION-LOG.md:180、work/LOG.md:2853、m21 README:34）：判据（`m1-main-path-2026-12-09/scripts/mp_evidence.py:96-109`）只数交活之后这个群里有没有 Chief 的回话，不看这一轮有没有走完（不看 turn/end）。H-152 原来写的「成员交活之后 Chief 在群里回过话」是准的，返修时被换掉了。建议改回「成员交活之后 Chief 在这个群的会话记录里回过话」。
6. **K-069（KNOWN-ISSUES.md:28）写「不影响通过与否」**：`med()` 也用在耗时退化的判据上（`m3-soak-20-2026-12-08/scripts/soak.mjs:371-372`，后一半的中间值超过前一半的 3 倍 + 30 秒就记不过）。应改成「20/20 的结论不受影响，退化判据用的也是这个数」。
7. **K-070（KNOWN-ISSUES.md:29）和 m21 README:37 写「三次中断都落在 worker 开工后 4.6 到 8.6 秒」**：验收子代理那一遍是 4.1、8.2、6.6 秒（m21 `soak/run.txt:31、40、44`），修后那一遍才是 4.6、8.2、8.6 秒（m22 `rerun-2/soak.out:32、41、45`）。范围应是 4.1 到 8.6 秒，或者写明是修后那一遍。
8. **m22 README:40「应用 0 是跑完之后数的」**：库里的输出没有这次读数（`rerun-2/driver.out` 只有 Xvfb 和负载；能佐证的只有 `soak.out:68` 的 engines=0 和演示的退干净行）。这是作者的自述，按「文档说了、证据里没有」记。
9. 可改可不改：`mp_evidence.py:13`、`scripts/tests/main_path_evidence_test.py:193` 的文档串仍写「1 遍只回「[PASS]」」——字面不错，没说用户看得到。

## 没核的

- 没跑全量 pytest（规矩不允许）；`reviews/pytest-after-rework.txt` 里没写被测的是哪个提交（LOG 说「返修后的树」）。
- work/LOG.md:2855 的「守卫 80 passed」没核：`.claude/hooks/test_process_guard.py` 收集到的是 10 条，80 条是哪一份没查。
- 没启动 DS-Bot：K-072 第 ③ 点（模型服务不通时暖场要等满 180 秒才判不过）仍是按源码推的。
- 45 项变异没有全重跑：以 lead 在 8135dd22 干净检出上的记录为准，我在 8ec3b738 上只抽了 4 项。8ec3b738 只改了文档、证据页和入库的记录，不涉及判据脚本和测试，所以 8135dd22 上的结果对 8ec3b738 仍然有效。

## 我做了什么

- fetch 后把检出建在 8ec3b738，看了两个提交改的 25 个文件（+930 / −51）。
- 在新头上跑（跑完检出干净）：五个测试文件 48 passed、3 subtests passed；product_docs_tables 11、newcomer_docs 16、evidence_checksums 5；`model_check_test.sh` 15 过 0 挂。
- 用脚本数了幻觉日志和已知缺陷的条数、各表的行列；18 处改动逐处读了原文和上下文；搜了全仓里旧的写法。
- 扫了新增的 930 行，校验了四份 SHA256SUMS，抽跑了 4 项变异（输出在 /tmp/r36-review/r2-spot-*.txt）。
- 没有启动 DS-Bot，没有碰主工作区、别的检出和凭证。

## 收尾

- 检出已删：`git worktree remove --force /tmp/bot-wt/r36-review` 退出码 0，目录不存在；/tmp/bot-wt 下只剩 r35。
