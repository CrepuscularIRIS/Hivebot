# m23 · PR #66 合并后的回测（2026-12-11 00:01–00:37，main eadd656d）

**一句话结论**：入库的验收清单 14 步里 13 步和期望一致，第 07 步「界面三处核对」不过——**原因是判据自己读早了**：它打开 Plugins 页只等了 2.5 秒就去读页面文字，那一遍插件那一行还没渲染出来（`R2 {"i":-1,"row":"","hasOld":false}`），同一个 home、同一份脚本单独重跑 3 遍都是 3 行 OK。产品没有变（这个 PR 没有动产品代码、安装器和教程：`git diff --stat f6c84a93..eadd656d -- app/ scripts/dsbot-provision scripts/fresh-boot.sh` 为空）。

## 怎么做的

| 项 | 内容 |
|---|---|
| 被测 | main 的合并提交 `eadd656d`（PR #66，14 个提交，219 个文件 +7364 −91） |
| 检出 | /tmp/bot-wt/r36m（游离，eadd656d，跑之前 `git status --porcelain` 为空） |
| 驱动 | `patches/accept-run.sh`（和 m17 归档的那一份逐字节相同）：key 只进环境变量；先记 Xvfb 数和负载，再跑 `m15-wait-window-2026-12-09/scripts/accept.sh` |
| 时间 | 00:05:43–00:37:47；起跑时负载 6.18，结束时 7.01；起跑和结束时 Xvfb 都是 0 |
| 之后 | 主工作区快进到 eadd656d 之后跑全量 pytest 和 `model_check_test.sh`（带着另一个会话没提交的 3 个文件 15 行）；07 这一步在同一个 home 上单独重跑 3 遍 |

## 结果

| 步 | 结果 | 用时 |
|---|---|---|
| 01 pytest | 356 passed, 3 subtests passed in 194.97s | 196 秒 |
| 02 fresh-boot | PASS | 132 秒 |
| 02b 安顿 | 一致 | 22 秒 |
| 03 启动时序 | 第一个 page 0.29 秒；团队窗口页 2.68 秒（早 2.39 秒） | 11 秒 |
| 04 退出码 4 | rc=4（期望 4） | 64 秒 |
| 04b 安顿 | 一致 | 30 秒 |
| 05 崩溃恢复 | PASS | 144 秒 |
| 06 空闲观感 | PASS | 93 秒 |
| **07 界面三处核对** | **FAIL（rc=1）**：R1 OK、**R2 FAIL（读到的页面文字里没有「Installed plugins」）**、R3 OK | 56 秒 |
| 08 fresh-boot（故障注入用的 home） | PASS | 100 秒 |
| 09 provision（故障注入用的 home） | 一致 | 1 秒 |
| 10 故障注入 | PASS（11 项通过） | 151 秒 |
| 11 干净安装实走 | PASS（T+414.0 秒） | 419 秒 |
| 12 演示 | PASS × 1（第 1 遍 194.4 秒；clone 298.9 秒；从开始到结束 498.4 秒） | 501 秒 |

结束时 app=0、engines=0、Xvfb :96=0（起跑时 0）、代理口和调试口都没有监听。

## 第 07 步为什么不过

- 现场的输出（`run/out/07-ui-footprint.txt`）：`R2 {"i":-1,"row":"","hasOld":false}` → R2 FAIL。
- 脚本（`m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh`）第 66–67 行：点底栏的插件图标之后 `sleep 2.5` 就读 `document.body.innerText`，只读一次。
- **同一个 home、同一份脚本单独重跑 3 遍：3 遍都是 R1、R2、R3 全 OK**（`rerun-07/`，R2 读到「Installed plugins SuperAgent Hivebot's record-keeping plugin for you…」）。所以不是产品回退，是那一次读的时候插件页还没渲染出来。
- 没有修（记成 K-073）：修法是和 K-068 一样——等到页面里出现「Installed plugins」再读（设上限），读不到再判不过。
  - 更正（第 37 轮只读审查指出）：上一句写的修法和实际修的不一样。实际等的是我们那一行插件的描述「record-keeping plugin」出现再读（标题「Installed plugins」比列表先出来，等它不够）；R1 另要求预设卡片至少一张。见 ``m24-criteria-residue-2026-12-11`/README.md`。

## 主工作区

- 快进（`/tmp/r32-run/ff-main.py eadd656d --apply`）：work/LOG.md、PLAN.md 三方合并干净，另一个会话没提交的 15 行原样。
- pytest：**356 passed, 3 subtests passed in 194.79s**（`pytest-main.txt`）；`model_check_test.sh` **pass=15 fail=0**（`model-check-main.txt`）。

## 没做的

- 20 单元、卸载还原、演示 3 遍这三个不在清单里的判据，合并后没有重跑（合并前在 b73afb84 上作者跑过一遍；见 m22）。
- 07 的截图在失败的那一遍里没有存下来读数（脚本先读、后截图；`shots/foot/02-plugins.png` 是读完 0 秒后拍的，画面上没有设置面板，见下）；重跑 3 遍的截图都在。
- 没有请人复核这份证据（和 #60、#62、#65 的日志 PR 一样，没有请人审）。

## 文件

| 文件 | 是什么 |
|---|---|
| `README.md` | 本页 |
| `run/summary.txt`、`run/run.out`、`run/driver.out` | 清单的汇总、原始输出、驱动的两行读数 |
| `run/out/` | 每一步的输出（14 个 .txt；`exit4-gui.log` 被 `*.log` 挡着进不了库，没有收） |
| `run/shots/` | 清单自己存的截图（crash 4、fi 3、foot 3、idle 3） |
| `rerun-07/` | 第 07 步单独重跑 3 遍的输出和截图 |
| `pytest-main.txt`、`model-check-main.txt` | 主工作区快进之后的回测 |
| `patches/accept-run.sh`、`patches/mk23.py` | 驱动脚本、入库脚本 |
| `SHA256SUMS` | 清单 |

## 复现

```bash
# 在一个干净的检出上（约 32 分钟；Xvfb、应用、引擎都由清单自己起、自己收）
bash work/p10-product-polish/evidence/m23-post-merge-regression-2026-12-11/patches/accept-run.sh <检出> <工作目录>
# 只重跑第 07 步（<试验目录> 里要有 home-fresh 和 squashfs-root）
DSH_LITELLM_API_KEY=<网关 key> bash work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh <试验目录> <试验目录>/home-fresh <输出目录> <成员 Bot 的名字>
```
