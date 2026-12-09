# m13 · 「不带环境变量、在 DS-Bot 设置里粘 key」这条路的可重放判据（2026-12-09，第 27 轮，K-049）

## 一句话结论

**`scripts/stored-key-walk.sh`（新）在 DS-Bot 0.4.7 上从全新的 home 一遍走通：24 项通过、0 失败，`RESULT: PASS`，退出码 0（3 分 08 秒）。**
它照根 README「一键开始」的顺序走：不带 `DSH_LITELLM_API_KEY` 首启 → 安装 → 启动后在 DS-Bot 的 Settings → Models → LiteLLM (local) 里粘 key → 给 Chief 选模型 → 建成员、建群、派活、拿结果 → 两条验证命令 → 完全退出再启动 → 撤销接入 → 重新接入。key 只经转发进程和 DS-Bot 的输入框进去，不进 DS-Bot 进程的环境。

在这之前，两种给 key 的办法里只有「带环境变量」那种有判据（fresh-boot.sh、ac1-walk.sh、main-path-walk.sh、demo-run.sh）；这一种第 23 轮是人手经调试接口点界面走通的，再回归只能靠人。

## 为什么现在做

- K-049 原文：这一种再回归时只能靠人手重走。
- 第 23 轮查实：新手最省事的给法就是它——不用配系统级环境变量、不用注销重新登录。教程第 2 步现在把两种办法并列写出，但只有办法 B 有判据。

## 改了什么（都是我们的）

- 新增 `scripts/stored-key-walk.sh`（判定库 `scripts/lib/verdict.sh` 出结论行和退出码；前提不成立时拒绝，不假通过）。十个步骤：

| 步 | 做什么 | 看什么 |
|---|---|---|
| S1 | 全新的 home，不带 key 首启 | 首屏「I don't have a model yet」；引擎环境里有这个变量的进程数 0 |
| S2 | 安装（provision.sh --app-dir，网关经转发 4032） | rc=0 |
| S3 | 装好插件后启动（仍不带 key） | 首屏仍是「I don't have a model yet」 |
| S4 | 真鼠标点开 Settings → Models → LiteLLM (local)，API key 里打 key、回车 | 「Key set」；回到聊天后首屏变成「Pick a model for me first」 |
| S4b | 核对凭据 | `.credentials.yaml` 里有 `DSH_LITELLM_API_KEY`、权限 600；应用日志里没有 key |
| S5 | 点首屏的模型按钮 | Chief 开场 |
| S6 | 主路径：建成员 → 建群 → @Chief 派活 | 文件落盘、内容对、Chief 回话、群聊文字里有文件名 |
| S7 | 两条验证命令（终端里不带 key） | health-check rc=0；model-check rc=0，用的是「DS-Bot 设置里存的那条」 |
| S8 | 完全退出再启动 | 不用再粘 key，Chief 回 PONG |
| S9 | 撤销接入 | profile 里没有 litellm provider、没有 key；界面上没有 LiteLLM (local) 的模型按钮 |
| S10 | 重新接入 | Chief 直接可用（它选过的模型还在），回 PONG |

- `fault-probe.mjs`（m3-fault-injection 的探针，本目录之外的共用工具）加两个命令：`set-key`、`first-screen`。
- `mp-hands.mjs`（m1-main-path 的「手」，共用工具）两处：侧栏行的选择器加 `button.bt-row[aria-label]`（0.4.9 是这样）；建成员的收尾不再等「Profile updated」提示条，改成读 `/api/bot state` 核对职责——0.4.7 上那行是当场的提示条，0.4.9 上出现在 Bot 自己的聊天里（K-052），两种版本现在都能用。
- 单测 `scripts/tests/stored_key_walk_test.py`（8 条）：判定库静态检查；key 不进 DS-Bot 进程环境；七种前提不成立都拒绝且不建 home；结论行带版本与试验目录；覆盖整条新手路径。`verdict_library_test.py` 的已迁移清单加上它。

## 读数（DS-Bot 0.4.7，Ubuntu 24.04.5，Xvfb，无界面驱动；网关 127.0.0.1:4001 经转发）

第二遍 = 内容定稿后的那一份（`runs/walk-run2-pass.txt`，17:40:36–17:43:52）：

| 项 | 读数 |
|---|---|
| S1 首启到首屏 | 约 8 秒 |
| S2 安装 | 11 秒 |
| S4 粘 key 到首屏变成「Pick a model」 | 4.4 秒 |
| S6a 建成员 | 213 毫秒（职责存进了状态） |
| S6b 建群 | 164 毫秒 |
| S6d 文件落盘 | 30 秒 |
| S6f Chief 回话、侧栏空下来 | 16.1 秒 |
| S8b 重启后回 PONG | 5 秒 |
| S10b 重新接入后回 PONG | 3 秒 |
| 整遍 | 3 分 08 秒，24 项通过 |

第一遍（`runs/walk-run1-fail3.txt`，17:14:07–17:18:31）`RESULT: FAIL (3)`、退出码 1：S6a 建成员没走完、S9b、S10b。三个都不是产品缺陷——见下面「第一遍为什么没过」。

## 顺带查实的两件事（DS-Bot 的行为，不是缺陷）

1. **撤销接入不动使用者的数据。** 撤销后 Chief、成员、会话都还在，Chief 仍能回话（它选过的模型存在 Bot 自己的资料里，不在我们还原的 profile 里）；重新接入后首屏直接可用。所以判据 S9 看的是「我们的东西撤干净了」（profile 里没有 litellm provider、没有 key、界面上没有我们的模型按钮），S10 看的是「Chief 直接可用」，而不是「首屏回到没有模型」。
2. **0.4.7 的凭据文件是明文。** 粘进去的 key 存在 `<home>/.ds-bot/.credentials.yaml`（权限 600，`refs` 里一行 `DSH_LITELLM_API_KEY: …`）。这是 DS-Bot 自己的存法，我们的安装器和检查脚本只读它、不写。教程第 2 步已经写明。

## 第一遍为什么没过（都在判据脚本和共用工具里，已修）

- S6a：我改 `mp-hands.mjs` 时把「把职责填进 Instructions」那一行一起删掉了，又把读状态的表达式里的占位符多包了一层引号（页面报 `SyntaxError: missing ) after argument list`）。两处已修，同一页面上手工重放那八步确认过。
- S9b、S10b：判据写错。我原以为撤销后首屏会回到「I don't have a model yet」、重新接入后会回到「Pick a model」。实测不是（见上一节），已按真实行为改写。

## 没做的

- 只在 0.4.7 上跑过。0.4.9 上界面变了（`Profile updated` 的位置、侧栏行的标记），`mp-hands` 已经两种都能用，但整条判据在 0.4.9 上没有实走。
- 没有独立审查（K-014）。
- 断网那一种故障这里不涉及（在 `scripts/fault-injection.sh` 里）。

## 文件

| 文件 | 内容 |
|---|---|
| `runs/walk-run1-fail3.txt` | 第一遍：`RESULT: FAIL (3)`，退出码 1（判据脚本自己的错） |
| `runs/walk-run2-pass.txt` | 第二遍：24 项通过，`RESULT: PASS`，退出码 0 |
| `shots/01-first-launch-no-env-key.png` | S1/S3：不带 key 的首屏 |
| `shots/02-after-set-key.png` | S4：粘完 key 后的首屏（「Pick a model for me first」） |
| `shots/03-chief-opening.png` | S5：Chief 开场 |
| `shots/04-group-result.png` | S6：群里 Chief 派活、Recorder-A 落盘 classroom-A.txt、Chief 汇报 |
| `shots/05-after-uninstall.png` | S9：撤销后（Chief 的聊天还在，没有我们的模型按钮） |
| `shots/06-after-reprovision.png` | S10：重新接入后 Chief 直接可用 |
| `scripts/run-stored-key-walk.sh` | 入库版重放脚本（key 不打印；隔离 home 在输出文件旁边） |

六张截图都是 1320×860，逐张打开看过，画面里没有 key。

## 复现

```sh
# key 取 DSH_LITELLM_API_KEY，或 app/ui/.env 里的 LITELLM_MASTER_KEY（不打印）
bash work/p10-product-polish/evidence/m13-stored-key-walk-2026-12-09/scripts/run-stored-key-walk.sh \
  <试验目录（里面有 squashfs-root）> /tmp/sk-walk/run.txt          # 隔离 home = /tmp/sk-walk/walk-home
```

或者直接调判据：`scripts/stored-key-walk.sh <试验目录> <隔离 home 绝对路径> [调试端口]`。

来源：判据、探针、手、安装器、检查脚本是我们的；界面、Chief、团队工作区是 DS-Bot 的。