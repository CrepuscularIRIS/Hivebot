# m25 · PR #68 合并后的回测（2026-12-11 06:46:56–07:11:09，main `6ba1f245`）

**一句话结论**：入库的验收清单 14 步里 14 步和期望一致。产品没有变（这个 PR 没有动产品代码、安装器和教程：`git diff --stat a16da02c..6ba1f245 -- app/ scripts/dsbot-provision scripts/fresh-boot.sh` 为空）。这一遍第 11、12 步克隆到的就是合并提交 `6ba1f24`（K-075 说的那一处：合并前跑的清单测不到被测提交，合并后才落到新代码上）。

## 怎么做的

| 项 | 内容 |
|---|---|
| 被测 | main 的合并提交 `6ba1f245`（PR #68，12 个提交，460 个文件 +15290 −69） |
| 检出 | /tmp/bot-wt/r37m2（游离，`6ba1f245`，跑之前 `git status --porcelain` 为空） |
| 驱动 | `patches/accept-run.sh`（和 m23、m24 归档的那一份逐字节相同）：key 只进环境变量；先记 Xvfb 数和负载，再跑 `m15-wait-window-2026-12-09/scripts/accept.sh` |
| 时间 | 06:46:56–07:11:09；起跑时负载 9.67，结束时 9.81；起跑时 Xvfb 0 个、结束时 0 个 |
| 顺序 | 先在主工作区跑全量 pytest 和 `model_check_test.sh`，跑完再起清单（两件事不同时跑）；合并前最后的提交 `928a10f5` 上另跑过一遍全量（见下面） |

## 结果

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 393 passed, 4 subtests passed in 211.55s (0:03:31) | 212 秒 |
| 02 fresh-boot | PASS | 109 秒 |
| 02b 安顿 | 一致 | 27 秒 |
| 03 启动时序 | 第一个 page 0.29 秒；团队窗口页 3.16 秒（相差 2.87 秒） | 12 秒 |
| 04 退出码 4 | rc=4（期望 4） | 64 秒 |
| 04b 安顿 | 一致 | 30 秒 |
| 05 崩溃恢复 | PASS（点 Continue 后 60 秒结果文件落盘） | 171 秒 |
| 06 空闲观感 | PASS | 90 秒 |
| 07 界面三处核对 | PASS（输出里「注意」0 行；R1、R2、R3 里 3 行 OK） | 42 秒 |
| 08 fresh-boot（故障注入用的 home） | PASS | 114 秒 |
| 09 provision（故障注入用的 home） | 一致 | 0 秒 |
| 10 故障注入 | PASS（11 项通过） | 151 秒 |
| 11 干净安装实走 | PASS（T+154.9 秒；clone 64.96 秒、安装 30.25 秒、出开场 11.98 秒；克隆到的提交 6ba1f24） | 160 秒 |
| 12 演示 | PASS × 1（第 1 遍合计 191.3 秒，其中主路径 102.9 秒；clone 67.17 秒，克隆到的提交 6ba1f24；从开始到结束 263.5 秒） | 266 秒 |

结束时 app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0 07:11:09（起跑时 Xvfb 0 个）。和期望一致的步骤：14；不一致的步骤：0。

## 主工作区

- 快进（`/tmp/r32-run/ff-main.py` `6ba1f245` --apply）：work/LOG.md、PLAN.md 三方合并干净，另一个会话没提交的 3 个文件 15 行原样（备份在 `/tmp/r32-run/ff-backup-064222`）。
- pytest：**393 passed, 4 subtests passed in 212.83s (0:03:32)**（`pytest-main.txt`；带着另一个会话没提交的那 3 个文件）；`model_check_test.sh` **pass=15 fail=0**（`model-check-main.txt`）。

## 合并前最后一道

- PR 的最后一个提交 `928a10f5` 的干净检出上：pytest **393 passed, 4 subtests passed in 212.13s (0:03:32)**、`model_check_test.sh` **pass=15 fail=0**（`pre-merge/on-928a10f5-pytest.txt`、`pre-merge/on-928a10f5-model-check.txt`）。这份输出在 PR 合并之后才入库。

## 补收：m24 演示里主路径走查自己拍的截图

- 演示 3 遍是 01:19–01:40 在 `9a737779` 上跑的（m24 的 `rerun2/`），03:44–03:52 在 `61844b06` 上又跑了一遍（`rerun3/`）。m24 入库时只收了演示顶层的 `shots/`（12 张 × 2），每一遍里主路径走查自己拍的 `run-N/main-path/shots/` 4 张 × 3 遍只把文字收了、截图没收；其中「新建成员」「结果」两张和顶层的那两张逐字节相同，「开场」「建群」两张各遍不同、库里没有。这里补收这 12 张（`rerun2/`、`rerun3/` 各 6 张）。我打开看过 `rerun3/run-1/main-path/shots/` 的两张：开场是 Chief 的自我介绍和三个按钮；建群是群聊的输入框上方写着「与 Chief, Recorder-A」。

## 没做的

- 20 单元、演示 3 遍这两个不在清单里的判据，合并后没有重跑（合并前在 `9a737779`、`3a851ca0`、`61844b06` 上作者跑过；见 m24）。
- 13 张截图作者打开看过 4 张（`foot/02-plugins.png`、`crash/02-engine-stopped.png`、`fi/01-gateway-down.png`、`idle/04-idle-after.png`：插件页有 SuperAgent 一行、开关开着；引擎停掉后出现带 Continue 的卡片；网关停掉后出现等待卡，写着重试；空闲后侧栏没有「在干活」的标记），其余只核了张数。这一遍没有请人复核。
- K-075 没修：合并前跑的清单第 11、12 步测的仍是公开仓库当时的主干。
- 第 38 轮补记：K-075 已修（PR #70，`3daccf77`）——清单默认把被测的检出传给第 11、12 步；见 `m26-clone-source-2026-12-11`。
- `m24-supplement/` 是合并后补收的：演示每一遍里主路径走查自己拍的开场、建群两张（m24 入库时只收了演示顶层的 `shots/`，没收每一遍 `run-N/main-path/shots/` 里的）。建群那两张我打开看过（rerun3 第 1 遍的）：画面干净，和同一遍的读数对得上。

## 文件

| 文件 | 是什么 |
|---|---|
| `README.md` | 本页 |
| `run/summary.txt`、`run/run.out`、`run/driver.out` | 清单的汇总、原始输出、驱动的两行读数 |
| `run/out/` | 每一步的输出（14 个 .txt；`exit4-gui.log` 被 `*.log` 挡着进不了库，没有收） |
| `run/shots/` | 清单自己存的截图 13 张（crash 4、fi 3、foot 3、idle 3） |
| `pytest-main.txt`、`model-check-main.txt` | 主工作区快进之后的回测 |
| `pre-merge/` | 合并前最后的提交上的全量和 model_check |
| `patches/accept-run.sh`、`patches/post-merge.sh`、`patches/run-g.sh`、`patches/mk25readme.py`、`patches/docs-r37log.py`、`patches/m25-facts.json` | 清单的驱动、合并后的驱动、合并前最后一道的驱动、本页的生成脚本、文档补丁脚本、facts |
| `m24-supplement/` | 演示（被测 9a737779、61844b06）每一遍主路径走查自己拍的开场、建群两张，共 12 张；合并后补收 |
| `SHA256SUMS` | 清单 |

## 复现

```bash
# 在一个干净的检出上（约 32 分钟；Xvfb、应用、引擎都由清单自己起、自己收）
bash work/p10-product-polish/evidence/m25-post-merge-regression-2026-12-11/patches/accept-run.sh <检出> <工作目录>
```
