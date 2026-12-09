# 上游 DS-Bot 0.4.9：能不能当新基线（第 25 轮的评估；基线没换）

> **一句话结论**：不建议现在把 0.4.9 升为基线。安装、首启回归、一种崩溃恢复形态都过，但**引擎崩在活做到一半时，被打断的委派在 0.4.9 的界面上看不见、也续不上**（上游 0.4.9 自己去掉了暂停卡片，Chief 说它的工具里没有「续做」）；主路径判据两次都停在建成员那一步（原因是 0.4.9 不再当场显示「Profile updated」，见 K-052）。这两条都碰「稳」和「好用」，先记进已知缺陷 K-051、K-052，等用户定。

版本行：被评的是上游 DS-Bot **0.4.9**（AppImage sha256 `13f010e7f8bab6d3c88f749f00a0305e8f5fddc5d662b6a0bec21116aff4fc63`，425147356 字节，与上游 `SHA256SUMS.txt` 一致）· 内嵌 DSH **0.2.2-rc.5**（342 个 dsh 包与 0.4.7 版本完全相同）· 基座基线仍是 **0.4.7**（本轮没换）· 仓库 main fc48740c 加第 25 轮的改动（worktree，未提交）· Ubuntu 24.04.5（开发机）· 网关 127.0.0.1:4001（glm-5.3-flash）· 2026-12-09 14:38–15:08。执行者本人，没有独立审查（K-014）。

## 逐项读数

| 项 | 结果 | 读数 | 出处 |
|---|---|---|---|
| 首启回归 `scripts/fresh-boot.sh`（临时把 0.4.9 加进 verified-versions.txt 的最后） | **PASS** | A1.6、A1.7（安装记录写 0.4.9）、A1.8（版本门槛拦下 0.4.7……此处指它对非基线版本仍生效）、A2、A2.5 绑定 262 毫秒、A2.7、A4、A5（workspace-write/ask，没被装饰）、A6 plugin_messages=0、A7.1/A7.2（提示 19801 字、53 个工具，重启前后相同）、A8（登记 4 个预设，没泄露）、A9 | `runs/fresh-boot-049.txt` |
| 崩溃恢复判据 `crash-recovery-check.sh` 第 1 遍 | **PASS**（自己续跑的形态） | C1 turn 3 → 4；SIGKILL；C2 0 秒出失败页；C3 Try again 后 3 秒 worker 自己开了新一轮；C5 Try again 后 54 秒结果落盘；C6 ×4；C7；C8-busy、C8 | `runs/crash-049-run1-auto.txt` |
| 崩溃恢复判据第 2 遍 | **FAIL (2)**：C3、C5 | Try again 后状态里委派被暂停（W3，interrupted_tools），但 30 秒内界面上没有带 Continue 的卡片；点不了，结果文件 180 秒内没落盘（暂停的委派 1 条） | `runs/crash-049-run2-paused.txt`；截图 `shots/crash2-01-working.png`、`crash2-02-engine-stopped.png`、`crash2-04-recovered.png` |
| 之后这个 home 里做了什么（探索，不入判据） | | 直接给 Chief 发一句不相关的话：paused 仍为 1；明确请它续做 W3：它答「#W3 is paused mid-run and can't be resumed in place from my side. How should I proceed?」「my toolset has no direct "resume" for that state; the harness only offers dropping it with cancel_work, then re-delegating as a new work item」；给 TEAM_TOOLS 自己的会话发一句：它答 W3 还挂着，paused 仍为 1；请 Chief「取消 W3 再原样重派」：61 秒后结果文件落盘、paused 归 0（成了新的 W4） | `scripts/explore/README.md`、`shots/explore-chief-cant-resume.png`、`explore-after-cancel-redelegate.png` |
| 主路径判据 `main-path-walk.sh` 第 1 遍 | **FAIL (1)** | P2 建成员：填完职责后 30 秒内没等到「Profile updated」提示条；落盘核对却是 OK（state.json 里 instructions 就是「记录验收结果」）。P3 之后没跑 | `runs/main-path-049-run1.txt`；`shots/main-path-02-new-bot.png` |
| 主路径判据第 2 遍（换了成员名） | **FAIL (1)**，同上 | 41.6 秒，同一处 | `runs/main-path-049-run3.txt` |
| 建成员那一步的原因（探索） | | 手工照同样的步骤走一遍：填完职责后 20 秒内页面上没有「Profile updated」，但状态里 Bot 的 instructions 已经是新值；离开再回来输入框里也是新值。给这个 Bot 发一句话之后，它的聊天里出现了「Profile updated」（我改过两次资料，对应两条）。上游代码：改资料的知会是 `role: 'update', wake: false`（`node_modules/ds-bot/src/host/roster.js`），0.4.7 没有最后的 `wake: false`；`delivery.js` 里 `wake === false` 的消息走 `rt.dispatchNote`，只记进会话 | `shots/k052-after-instructions.png`、`shots/k052-after-first-message.png` |
| 故障注入判据（含断网） | **没跑成** | 我为它准备的 home（复制 home-fresh 再用 0.4.9 重新接入、`--base-url` 指向转发口）在接入那一步就失败了：复制的 home 里带着 pnpm 的旧 store 位置，pnpm 拒绝在别的位置用这份 store。控制组 G0 因此没通过，判据按设计停下 | `runs/fault-injection-049-invalid-run.txt`、`runs/fault-injection-049-provision-failed.txt` |

## 上游 0.4.7 → 0.4.9 改了什么（只读，`squashfs-root/resources/app`）

- `src/update-prefs.mjs`：偏好文件里多了更新通道（`channel`：stable / alpha）；`writeAutoUpdate` 改 autoUpdate 时保留 channel。我们的 `auto-update.sh` 已经照这个改（保留 channel；通道的值不是这两个、或有别的键就不动它）。
- `src/host-process.mjs`（338 行改动）、`src/host.mjs`（409 行）：停引擎的超时与强杀、IPC 传输错误单独归类、启动与生命周期拆开——和我们的接入无关。
- `src/frame-navigation.mjs`、`src/bot-views.mjs`、`src/shortcut-match.mjs`、`src/preload.cjs`：鼠标侧键前进后退、子框架导航守卫。
- `src/start-window.mjs`、`src/open-in-app.mjs`：交接中团队页失败时退回启动画面并重载；检测已装应用的结果缓存 30 秒。
- 界面包（`ui/dist`）整体换了文件名（0.4.8 的统一模型切换器、Side App、Stable / Alpha 通道等）。内嵌的 DSH 与全部 dsh-* 包版本不变。

## 结论与没做的

- **过了的**：安装器与版本门槛、首启回归全项、崩溃恢复里「worker 自己续跑」的那一支。就这些范围，插件和安装器在 0.4.9 上的行为和 0.4.7 一致。
- **没过 / 没跑成**：① 引擎崩在活做到一半时，被打断的委派在界面上看不见、Chief 也不能原地续做（K-051，上游 0.4.9 的行为）；② 主路径判据停在建成员那一步（K-052：0.4.9 改完资料不再当场显示「Profile updated」，要等这个 Bot 的聊天里下一句话；落盘是对的）；③ 故障注入没跑成（我准备的 home 不对，不是 0.4.9 的问题）。
- **没做**：演示脚本、20 单元浸泡、撤销还原判据、Windows 包换 0.4.9（这台机器上没有 pwsh 和 Windows 虚拟机，K-015）；0.4.8 没有单独评。
- **回退办法**：基线没换，不需要回退。以后真要换：`verified-versions.txt` 把新版放最后、上面这张表在 0.4.9（或更新）上全部有读数、文档的版本行跟着改，单独立一轮、可回退。

## 文件

| 路径 | 内容 |
|---|---|
| `runs/fresh-boot-049.txt` | 首启回归（PASS） |
| `runs/crash-049-run1-auto.txt`、`runs/crash-049-loop.txt` | 崩溃恢复第 1 遍（PASS，自己续跑）与循环驱动脚本的日志 |
| `runs/crash-049-run2-paused.txt` | 崩溃恢复第 2 遍（FAIL (2)：暂停的委派界面上没有卡片） |
| `runs/main-path-049-run1.txt`、`runs/main-path-049-run3.txt` | 主路径判据两遍（都停在建成员） |
| `runs/main-path-049-run2-refused.txt` | 主路径判据第 2 次调用被拒（home 里已有同名成员；换名后重跑即 run3） |
| `runs/fault-injection-049-invalid-run.txt`、`runs/fault-injection-049-provision-failed.txt` | 故障注入：home 准备失败，判据在控制组停下 |
| `shots/` | 12 张截图（都打开看过，画面里没有 key） |
| `scripts/explore/` | 探索脚本（路径写死 /tmp/r25、/tmp/dsbot-trial-049；只是记录，不能直接重放） |

复现：`KEY` 取自你自己的网关；`HIVEBOT_REPO=<仓库> DSH_LITELLM_API_KEY="$KEY" DSBOT_TRIAL=<0.4.9 的试验目录> bash scripts/fresh-boot.sh`（要临时把 0.4.9 加进 `verified-versions.txt` 的最后，或 `DSBOT_EXPECT_BASE=0.4.9` 且四处安装调用加 `--allow-unverified`）；崩溃恢复：`bash work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh <试验目录> <home-fresh> :95 9447 <截图目录>`。