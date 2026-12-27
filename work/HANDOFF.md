# Hivebot Local 3 · 集成分支交接

按[开发规范](../DSH.md)、[计划](p10-product-polish/PLAN.md)和[交叉验收简报](p10-product-polish/classroom/README.md)接续。下方仅保留 2026-12-12 的交接原文，勿将其版本、密钥来源或交付状态沿用到 Local 3。

# HANDOFF · p10 产品打磨（2026-12-12，Linux 阶段收尾）

> **接手的人先读这一份**（约 5 分钟），再读 `work/p10-product-polish/PLAN.md` 第 6 节「现在做什么」和 `work/LOG.md` 最后 3 条。这一份替换 2026-11-18 那一版；那一版讲的是 B1 到 B29 复刻批、旧 worktree 和旧 goal，已经过时。
> **依据**：只读检出的提交 `ba8a23b7`（PR #80 的第一个提交；主线 `f86ad56a`）。路径相对于仓库根，`文件:行号` 是这个提交里的。标「未核实」的是从文件里确认不了的。写的人只读了文件，没有复跑任何判据。
> **简称**：`PLAN.md` 是 `work/p10-product-polish/PLAN.md`；`ACCEPTANCE.md`、`KNOWN-ISSUES.md`、`DEMO-SCRIPT.md` 是 `docs/product/` 下的同名文件；`教程` 是 `scripts/dsbot-provision/README.md`；`evidence/…` 是 `work/p10-product-polish/evidence/…`。
> **作者的更正（2026-12-12，PR #80 的第二个提交）**：经理标「未核实」而作者手里有实测的三件（PR #80 开着、goal 在第 13 轮、最近一次整遍全过的读数）按实测改了；待办第 1、8 条跟着改；阶段报告的文件名改成带日期的。其余照经理的原稿；另外补一句：PR #80 已于 20:47 合并（合并提交 `7ef6e23e`），合并后的回测通过（证据 m38）；第 1 节开头那一段在 PR #83 里按 PR #82 合并之后改写过（原稿写的是 PR #80 开着的时候）；收尾那一笔 PR #81 也已于 21:49 合并（合并提交 `52ac7fd5`，合并后的回测通过，证据 m39）；第 46 轮 PR #82（补记 PR #81）也已于 23:23 合并（合并提交 `1add7b5c`，合并后的回测通过，证据 m40）。

## 1. 当前状态

p10 产品打磨做到第 46 轮，Linux 阶段在收尾，三条完成标准（好用、稳、拿得出手）都还只是部分达标。主线是 `1add7b5c`（PR #82 的合并提交，2026-12-12 23:23:08 当地时间），合并后的回测通过；PR #74 到 #82 九次合并后的回测都通过。第 45 轮的收尾（只读审查整段分支、阶段报告、这一份交接）在 PR #80 里，它和补记用的 PR #81、PR #82 都已合并（读数在 m38、m39、m40）。这一份交接最近一次更新所在的 PR #83（第 46 轮的收尾：补记 PR #82 的合并）合并之后，主线是它的合并提交，读数在 PR 的正文和评论里——不再为记合并单开一轮文档。本地看到的 `origin/main` 是 `1add7b5c`。

| 项 | 现值 | 出处 |
|---|---|---|
| 主线提交 | `1add7b5c`（PR #82）。PR #74 到 #82 九次合并后的回测都通过 | `evidence/m40-merge-82-2026-12-12/README.md` 第 1、2 节；`PLAN.md:126-133` |
| PR #80 | 已合并（合并提交 `7ef6e23e`；三个提交）；只读审查整段分支（review46-1）、复查两次（review46-2、review46-3）都通过，意见都已处置；合并后的回测通过 | 提交说明；`PLAN.md:133` |
| goal | `goal-c519bdf0-6e5a-48a1-a2d6-facfcc7fc3b4`，上限 457 轮；换会话时重建过一次，上一个用了 43 轮。2026-12-12 19:10 查是 active，已用 13 轮；接手后在主会话用 get_goal 再看一眼 | `PLAN.md:3` |
| 基线 | DS-Bot 0.4.7 · 内嵌 DSH 0.2.2-rc.5 · 插件 dsh-superagent 0.1.0；上游 0.4.8、0.4.9 没跟 | `PLAN.md:9-10`；`ACCEPTANCE.md:5` |
| 验收 | 十项里 4 项通过（AC-2、AC-4、AC-6、AC-8），AC-3 最小版通过，4 项部分通过（AC-1、AC-5、AC-7、AC-9），AC-10 部分通过 | `ACCEPTANCE.md:13-22` |
| 测试 | 全量 pytest 收集到 483 条；最近一次有原样输出的整遍是 `1add7b5c`（PR #82 的合并提交，合并之后的回测）上 `483 passed, 11 subtests passed in 222.12s (0:03:42)` | `ACCEPTANCE.md:105`；`evidence/m40-merge-82-2026-12-12/pytest.txt` |
| 已知缺陷 | 归我们还没修的 17 条，归 DS-Bot 的 20 条，已修留档 48 条 | `KNOWN-ISSUES.md:7`、`:29`、`:54` |
| 等用户拍板 | 11 条 | 同批交出的阶段报告 `STAGE-REPORT-2026-12-12.md` 第 7 节；第 7 节和第 8 节是下一步的依据 |
| 主工作区 | `/home/lingxufeng/bot` 还没有快进到合并后的主线（别的会话的暂存区里有文件） | `PLAN.md:120` |

## 2. 怎么跑

### 2.1 动手之前

- **key**：网关的 key 只放环境变量 `DSH_LITELLM_API_KEY`，不写进任何会提交的文件，不打印（`DEMO-SCRIPT.md:28`；`evidence/m15-wait-window-2026-12-09/scripts/accept.sh:5`）。`scripts/fresh-boot.sh` 没设这个变量时，读仓库 `app/ui/.env` 里的 `LITELLM_MASTER_KEY`（`scripts/fresh-boot.sh:59`；这个文件不入库）。
- **AppImage**：DS-Bot 0.4.7，424,589,857 字节。下载地址和 sha256 核对命令在教程「准备」一节（`教程:25`）。本机的两份（0.3.8、0.4.7）存在 `~/.cache/hivebot-demo/`（`PLAN.md:9`）。
- **试验目录**：多数判据要 `/tmp/dsbot-trial/squashfs-root`，就是 `"$APPIMAGE" --appimage-extract` 解出来的目录（`教程:283`；`ACCEPTANCE.md:112`）。
- **继承来的环境变量**：起任何 DS-Bot 引擎之前先清掉 `DSH_HOME` 等（第 5 节第 1 条）。
- **负载**：机器在跑 GPU 训练。跑全量之前先看 `uptime`；负载高时不要跑全量，两套全量不要同时跑（`CLAUDE.md:77`）。

### 2.2 命令和大概用时

| 做什么 | 命令 | 大概用时 | 出处 |
|---|---|---|---|
| 安装（Linux 桌面） | 先首启一次并完全退出，再 `scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"`。完整流程（先关自动更新、key 怎么给）见根 README 的「一键开始」 | 首次安装含构建插件 27 秒；从 clone 到「SuperAgent 就绪」142 到 143 秒，不含下载 AppImage | `README.md:20-35`；`教程:10`、`:100-114` |
| 启动 | `"$APPIMAGE"`，点「glm-5.3-flash · LiteLLM (local)」 | 点模型后 7 到 11 秒出开场 | `教程:116-124` |
| 健康检查 | `DSBOT_HOME="$HOME" scripts/health-check.sh`，期望末行 `RESULT: SuperAgent 就绪`（桌面安装实际带「（绑定一致性未核对）」，退出码 0） | 几秒（演示里健康检查加模型检查合计 3.3 到 5.3 秒） | `教程:128-136`；`DEMO-SCRIPT.md:194` |
| 模型检查 | `scripts/model-check.sh`。没回话时用，分清网关停、key 错、没有这个模型 | 同上 | `README.md:31`；`教程:199` |
| 撤销接入 | 先完全退出 DS-Bot，再 `scripts/dsbot-provision/uninstall.sh "$HOME" --appimage "$APPIMAGE"`（加 `--purge-state` 连插件状态目录一起删） | 约 2 秒（演示里撤销 1.6 到 1.7 秒） | `scripts/dsbot-provision/uninstall.sh:9-13`；`DEMO-SCRIPT.md:196` |
| 回归（每次合并） | `env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u ELECTRON_RUN_AS_NODE bash scripts/fresh-boot.sh`，期望 exit 0，末行 `RESULT: PASS on DS-Bot 0.4.7（repo …）` | 1.5 到 2 分钟 | `ACCEPTANCE.md:38`；`教程:280`、`:294` |
| 全量测试（每次合并） | `python3 -m pytest -q scripts/tests` | 约 3.5 分钟（218 秒） | `ACCEPTANCE.md:105`；`evidence/m37-stage-close-2026-12-12/pytest.txt` |
| model_check 的用例 | `bash scripts/tests/model_check_test.sh`（用假网关，不起 DS-Bot，不碰真实网关和真实 home） | 未写（未核实） | `scripts/tests/model_check_test.sh:3` |
| 文档守卫 | `python3 -m pytest -q scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py scripts/tests/newcomer_docs_test.py scripts/tests/evidence_readme_sources_test.py` | 2 到 3 秒 | `evidence/m37-stage-close-2026-12-12/doc-guards.txt`；`patches/post-merge-79.sh:28-29` |
| 证据清单 | 在每个证据目录里 `sha256sum -c --quiet SHA256SUMS`；或者跑 `python3 -m pytest -q scripts/tests/evidence_checksums_test.py` | 几秒 | `evidence/m33-post-merge-76-2026-12-12/README.md:98-104` |
| **入库的验收清单**（14 步） | 设好下面三个变量，再 `bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh` | 约 20 到 24 分钟 | `…/m15-wait-window-2026-12-09/scripts/accept.sh:5-19`；`ACCEPTANCE.md:108`；`LOG.md:3164` |
| 连续 20 单元 | `bash work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh <试验目录>`（加 `--fast` 只跑 3 个单元，先把脚本调通） | 约 10 到 12 分钟 | `evidence/m3-soak-20-2026-12-08/README.md:82-87`；`ACCEPTANCE.md:57` |
| 演示 3 遍 | `DSH_LITELLM_API_KEY=<你的 key> bash scripts/demo/demo-run.sh <运行目录> <0.4.7 的 AppImage> 3` | 约 8 到 9 分钟（每遍 130 到 170 秒） | `DEMO-SCRIPT.md:170-172`、`:200`；`ACCEPTANCE.md:86` |
| 卸载还原 | `bash work/p10-product-polish/evidence/m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh <试验目录> <输出目录>` | 约 3 分钟；不需要模型 key | `evidence/m6-uninstall-restore-2026-12-09/README.md:76-81` |
| 故障注入 | `F3=1 DSH_LITELLM_API_KEY=… bash scripts/fault-injection.sh /tmp/dsbot-trial <隔离 home>` | 不带 F3 约 3 分钟，带 F3 约 8 分钟 | `evidence/m12-fault-injection-verdict-2026-12-09/README.md:59-66` |
| 崩溃恢复 | `bash work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh <试验目录> <隔离 home> :96 <CDP 端口> <截图目录>`（home 要是 fresh-boot 跑完的 `home-fresh`） | 未写（未核实） | `…/m3-crash-recovery-2026-12-08/scripts/crash-recovery-check.sh:4-5` |
| 插件可见性 | 先 `DSBOT_TRIAL=<试验目录> bash scripts/fresh-boot.sh`（末尾有 `A10 OK`），再 `HIVEBOT_REPO=<仓库> DSH_LITELLM_API_KEY=… bash scripts/plugin-visibility-check.sh <试验目录> <试验目录>/home-fresh` | 约 1 分钟 | `evidence/m14-plugin-visibility-2026-12-09/README.md:83-88`；`ACCEPTANCE.md:55` |
| 在设置里粘 key 那条路 | `bash scripts/stored-key-walk.sh <试验目录> <隔离 home>` | 约 3 分钟 | `scripts/stored-key-walk.sh:9`；`ACCEPTANCE.md:54` |
| Windows 等价验证 | 先 `bash scripts/win-package/build-win-package.sh`，再 `PWSH=<pwsh 路径> bash scripts/win-package/verify-overlay-linux.sh`，期望 pass=101 fail=0 | 未写（未核实） | `ACCEPTANCE.md:78-80`；`scripts/win-package/verify-overlay-linux.sh:11-12` |

入库的验收清单要的变量（`accept.sh:5-14`）：

```sh
export DSH_LITELLM_API_KEY=<网关 key>            # 只进环境，脚本不打印
export ACCEPT_APPIMAGE=<DS-Bot 0.4.7 的 AppImage>
export ACCEPT_SQUASHFS_ROOT=<0.4.7 解开的目录>
bash work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/accept.sh
```

另有两个可选的变量：`ACCEPT_DIR`（工作目录，默认 `/tmp/hivebot-accept`）和 `ACCEPT_CLONE_URL`（第 11、12 步从哪里 clone；不设就是这个检出）。

它占用显示号 :96、调试口 9443 到 9447、代理口 4105，跑的期间不要在这台机器上同时起别的 DS-Bot 判据。期望：除第 04 步（期望 rc=4）以外每步 rc=0，结尾 app=0、engines=0、Xvfb 没有多出来（`accept.sh:15-19`）。

最近一次「合并后回测」的驱动是 PR #82 的 `post-merge-82.sh`（入库在 `evidence/m40-merge-82-2026-12-12/patches/`）：在合并提交的干净检出上依次跑全量、model_check 的用例、四个文档守卫、上一页入库的核对脚本、全部带清单目录的清单，约 5 分钟；跑之前先把合并提交取到本地。它写死了开发机路径和游离检出的位置，照着改，别原样跑（`evidence/m40-merge-82-2026-12-12/README.md` 的「复现」一节）。

### 2.3 每一轮怎么转（`PLAN.md:49-55`）

- **轮首读四样**：PLAN 第 6 节、`LOG.md` 最后 3 条（重点看上次为什么没成）、`git status` 是否干净、这一轮要跑的回归命令。
- **轮尾留五样**：命令与退出码、证据文件与 sha256、基线四元组（AppImage sha256、内嵌 DSH 版本、pnpm 版本、系统与机器）、PR 链接、PLAN 和 LOG 的更新。
- **节奏**：一轮只做一类结构性变更，时间盒 90 分钟；变更走 PR：分支 → PR（写明验收项与证据）→ 独立审查 → 合并。
- **停线**（不再试，先弄清原因）：同一个根因假设被证伪两次；健康读数与实测矛盾；要换基线或动不可逆的操作；连续两轮没有新的证据；需要用户定范围或品味。

## 3. 目录地图

只列这条线用得上的。

| 路径 | 是什么 | 先看哪里 |
|---|---|---|
| `work/p10-product-polish/PLAN.md` | 这条线的总计划：第 0 节基线、第 1 节验收项、第 5 节文档集、第 6 节「现在做什么」、附录 A 是 goal 原文 | 第 6 节（75 到 135 行）；文件末尾 158 到 175 行还挂着一批清单项。**待用户拍板的题在这里，不在 `work/QUESTIONS.md`（那里一条 p10 的都没有）** |
| `work/p10-product-polish/BRIEF.md` | 需求原话和课堂验收的要求 | 全文 35 行 |
| `work/p10-product-polish/evidence/` | 证据页：54 个目录，51 个有 README.md，51 个带清单。每页开头是一句话结论，末尾多数有「复现」 | `ACCEPTANCE.md` 第 4 节有索引；最新的一页是 `m40-merge-82-2026-12-12` |
| `docs/product/ACCEPTANCE.md` | 验收表：每一项的结论、命令、证据、来源、复跑人；第 3 节是每次合并都跑的回归 | 第 1 节总表 |
| `docs/product/KNOWN-ISSUES.md` | 已知缺陷：第一节归我们没修的，第二节归 DS-Bot 的，第三节已修留档 | 第一、二节 |
| `docs/product/DEMO-SCRIPT.md` | 演示脚本（人工版和自动版）、演示数据、回滚、出问题时怎么说 | 第 3 节计时表、第 7 节 |
| `docs/product/SPEC.md` | 规格说明（草稿）；第 2 节逐项标了来源 | 第 10 节「还没定的」 |
| `docs/product/AI-HALLUCINATION-LOG.md` | AI 幻觉日志，319 条 | 第 4 节「已经落成工具或判据的防再犯措施」 |
| `docs-public/RELEASE-NOTES.md` | 更新说明，最新的一节在最上面 | 顶部 2026-12-12 的几节 |
| `README.md`、`docs-public/README.md` | 根 README（给第一次来的人，一键开始）和公开 README | 根 README 开头三段 |
| `scripts/dsbot-provision/` | 安装器 `provision.sh`、撤销 `uninstall.sh`、关自动更新 `auto-update.sh`、安装教程 `README.md`、验证过的版本清单 `verified-versions.txt` | 教程 |
| `scripts/health-check.sh`、`scripts/model-check.sh` | 健康检查和模型检查 | 教程第 5 步、第 8 步 |
| `scripts/fresh-boot.sh`、`scripts/fresh_boot_evidence.py`、`scripts/engine-host.mjs` | 每次合并都跑的回归，和无界面起引擎的方式 | 教程「开发验收」一节（278 行起） |
| `scripts/fault-injection.sh`、`scripts/stored-key-walk.sh`、`scripts/plugin-visibility-check.sh` | 放在仓库里的三份判据 | 各文件开头的用法 |
| `scripts/lib/` | 判据共用的库：`verdict.sh`（结论行和退出码）、`wait-window.sh`（等团队窗口）、`xvfb.sh`（清 Xvfb）、`engine-pids.sh`（数引擎）、`clone-source.sh`、`headless-engine.sh`、`page-wait.sh`、`dsbot_update.sh` | 各文件开头 |
| `scripts/demo/` | 演示的自动版 `demo-run.sh` | `DEMO-SCRIPT.md` 第 8 节 |
| `scripts/win-package/` | Windows 增强包，和在 Linux 上做的等价验证 | 同目录的 `README.md` |
| `scripts/tests/` | 判据脚本的回归（pytest）：27 个 `*_test.py`，另有 2 个 `.sh` | — |
| `scripts/bot-reap` | 唯一的进程清理工具 | 文件头的用法 |
| `app/superagent/` | 插件源码（`src/app`、`src/policy.ts`、`src/executor` 等）和它自己的测试 | — |
| `work/LOG.md` | 全局日志，每轮一节；3240 行，只读最后两节 | 第 45、46 轮（3190 到 3240 行） |
| `work/LEARNINGS.md` | 跨需求的经验 | 2026-12-08 之后的三条（224 到 233 行） |

## 4. 待办顺序

前 3 条是收尾，接着 3 条补验收的缺口，最后 2 条是交付和冻结。每条为什么排这个位置，见同批交出的阶段报告第 8 节。

1. **收完 PR #80：已做完**（20:47 合并，合并提交 `7ef6e23e`，合并后的回测通过，读数在 `evidence/m38-stage-merge-2026-12-12/`）；收尾那一笔 PR #81 也已合并（合并提交 `52ac7fd5`，合并后的回测通过，证据 m39），PLAN 第 45 轮那一行已打勾（`PLAN.md:133`）；第 46 轮 PR #82 也已合并（合并提交 `1add7b5c`，合并后的回测通过，证据 m40）。只读审查、阶段报告、这一份交接都已在第二个提交里。
2. **把待拍板的题交给用户，先问三条**：安装器默认关自动更新、Linux 发不发发行包、崩溃恢复按哪个说法验收。11 条的清单在阶段报告第 7 节；PLAN 里的 7 条在 `PLAN.md:88`、`:96`、`:103`、`:135`、`:162`、`:168`、`:174`。
3. **主工作区快进到合并后的主线**（`PLAN.md:120`）。别的会话的暂存区里有文件，动之前先看 `git status`。
4. **请一位非执行者在最新合并提交上把入库的验收清单整遍复跑并署名**（AC-10；第 32 轮以后没有，见 `ACCEPTANCE.md:22`）。
5. **安排一次真人照文档走**，最好在新装的系统、带托盘的桌面上（AC-1；见 `ACCEPTANCE.md:32`）。
6. **建 Windows 虚拟机做 M4 实测**，先处理 PR #29（AC-7；见 `PLAN.md:93`）。
7. **人工版演示在真桌面上排练并计时**（`DEMO-SCRIPT.md` 第 9、10 节）。
8. **文档收口，然后进 M6 冻结**：六份文档逐节独立审查；补上一目标遗留的 C27 到 C37（`PLAN.md:83`）。（`work/LEARNINGS.md` 的冲突标记第二个提交已去掉；`classroom/START-HERE.md` 在 PR #29 里、不在主线，ACCEPTANCE 那一处加了说明，证据页里的引用是历史记录。）

PLAN 里还开着、归我们自己的小项：`fresh-boot.sh` 收尾前等 worker 空闲（K-054，`PLAN.md:165`）；`scripts/` 和证据目录里写死的开发机路径（K-055，`PLAN.md:166`）；运行目录要不要常驻家目录（`PLAN.md:129`）。

## 5. 踩过的坑

1. **起引擎前先清掉 `DSH_HOME`。** 这个会话的 shell 继承了指向真实数据目录的 `DSH_HOME`；只改 `HOME` 就裸起 `host.mjs`，DS-Bot 会把真实的 `~/.dsh` 当成自己的数据目录往里写，2026-12-08 出过一次。起之前 `unset DSH_HOME DSH_PROFILE DSH_PROFILE_DIR`，或者用 `scripts/engine-host.mjs --home <试验 home>`（DSH_HOME、cwd、HOME 三样都由它定）；从带 `ELECTRON_RUN_AS_NODE` 的环境起界面要先 `env -u ELECTRON_RUN_AS_NODE`。（`PLAN.md:54`；`work/LEARNINGS.md:224-228`；`教程:310-312`）
2. **回归输出必须带版本行。** 试验目录被别人重建成 0.3.8，第 7 到 10 轮的回测跑了 0.3.8 却标成 0.4.7。`fresh-boot.sh` 现在只认 `verified-versions.txt` 的最后一个版本，首尾两行写版本；确实要换版本用 `DSBOT_EXPECT_BASE`。（`work/LEARNINGS.md:232`；`教程:280`）
3. **判据读早了。** 团队窗口比启动窗口晚约 2.84 秒出现；会话尾在引擎就绪后约 0.24 秒才加载出来；Plugins 页 2.5 秒时还没渲染；建群后窗口标题会晚一步才换。等窗口用 `scripts/lib/wait-window.sh`，读会话尾先等 `lastAt`，群名等到变了再读。（`ACCEPTANCE.md:53`；`KNOWN-ISSUES.md:87-88`；`evidence/m23-post-merge-regression-2026-12-11/README.md:3`）
4. **判据前提不成立却退出码 0。** 缺 key、参数不对照样打出通过。结论行和退出码只由 `scripts/lib/verdict.sh` 出，前提不成立是 `RESULT: REFUSED` 加非零退出码。还有六份判据脚本和 `fresh-boot.sh` 没接（K-046），看到它们的「通过」先看前提。（`KNOWN-ISSUES.md:19`；`ACCEPTANCE.md:52`）
5. **同一个 home 连续开关会触发「反复重启打断」。** fresh-boot 无界面跑完直接停引擎，之后很快起停两次，DS-Bot 就不再自动续跑，停下等人点 Continue。跑要求 worker 空闲的判据之前，先跑 `evidence/m15-wait-window-2026-12-09/scripts/settle-home.sh`；入库的验收清单已经这样做。（`KNOWN-ISSUES.md:24`、`:49`）
6. **图形界面隔离用 `DS_BOT_HOME`，只改 `HOME` 不够。** DS-Bot 在 `~/.config/DS Bot/locations.json` 里记的是绝对路径，复制出来的 home 会照着它写回原来那个 home。Xvfb `:96` 的清理由 `scripts/lib/xvfb.sh` 管；检出放在白名单前缀之外时 `scripts/bot-reap` 清不掉。（`教程:315`；`KNOWN-ISSUES.md:81`）
7. **数引擎别用 `pgrep -x node`。** DS-Bot 自带的 node 把主线程叫 MainThread；用 `scripts/lib/engine-pids.sh`，或者 `pgrep -f 'resources/app/src/host[.]mjs'`（带方括号，否则会匹配到命令自己）。（`KNOWN-ISSUES.md:84`；`ACCEPTANCE.md:112`）
8. **证据页的原件放在 `/tmp` 下，机器重启就没。** 入库脚本（`patches/mk*.py`）重出 README 要读这些原件，m23 到 m28 六页因此补不了「复现」。每轮收尾打包一份到 `~/bot-run-archive/`；README 的「复现」一节必须写到用到的目录，有守卫（K-086）。（`PLAN.md:128`；`evidence/m37-stage-close-2026-12-12/README.md` 第 3 节「补不了的六页」的表）
9. **别整目录 `git add`。** 这个仓库是公开的。2026-12-08 一次 `git add scripts work docs docs-public` 把别的任务的文件（带配对链接的二维码）推了上去，在树里存在了约 3 分钟。只 add 明确的路径，提交前看 `git status --short`。（`work/LEARNINGS.md:233`）
10. **跑长命令之前的四件小事，每一件都白跑过。** 在 run_code 里写 bash 时，别把带引号的命令放进 JS 的双引号字符串，也别在模板字符串里写 `PIPESTATUS` 这类 bash 展开（同一个错犯过两次）；重定向之前先把输出目录建好；驱动跑着的时候不要原地改它（bash 会从错的位置接着读）；全量开跑之前先看负载。另外别用同一个输出目录重跑第二遍，第一遍的现场会被删掉。（`LOG.md:3150`、`:3152`、`:3164`、`:3180`、`:3184`、`:3200`）

## 6. 不要做的事

硬约束的摘要，原文在 `CLAUDE.md` 第 5 节（59 到 77 行）和 `PLAN.md` 第 3、4 节。

- **不重启机器，不注销用户会话。** reboot、shutdown、poweroff、loginctl terminate-*、systemctl isolate 一律不许；要重启的验证改成服务级模拟，真重启交给用户。（`CLAUDE.md:74`）
- **不用 sudo。** 测试走隔离的 HOME 和 TMPDIR，DBus 指向不存在的路径，不弹前台，不动真实桌面。（`CLAUDE.md:76`）
- **不用 `pkill -f`、killall，不按父进程批量杀。** 清自己的进程用 `scripts/bot-reap <PID…>`；只动自己产生的进程和文件。（`CLAUDE.md:75`）
- **多 worktree 期间禁 `git stash`；不对外 push、发布、自动合并，除非用户明确授权。**（`CLAUDE.md:73`）
- **合并不得整树覆盖**；分支和主线同改的文件必须三方合并。（`CLAUDE.md:72`）
- **凭证不进模型，也不进容器。** 网关的 key 只进进程环境，不写进会提交的文件，不打印；不读 `~/.grokbot` 等目录里凭证文件的内容。（`CLAUDE.md:67`、`:70`；`DEMO-SCRIPT.md:28`）
- **`repos/` 下的参考仓只读**；要改造就复制进 `app/`。（`CLAUDE.md:71`）
- **机器在跑 GPU 训练**：负载高时暂停全量回归，两套全量不要同时跑。（`CLAUDE.md:77`）
- **安全反例不得照抄**：exec 默认不审批；`allowed_tools` 里的工具绕过 `can_use_tool`；弱隔离下用 `bypassPermissions`。落到这条线上：不把 Chief 的会话放宽成 `danger-full-access`。（`CLAUDE.md:61-65`；`PLAN.md:27`）
- **对外分发任何 DS-Bot 文件之前先核实它的许可证和 NOTICE**；演示数据用合成 key，不含真实 key 和他人数据。（`CLAUDE.md:59`；`PLAN.md:61`）
- **对外只写「在某基线上实测……，证据在某处」**，不写成能力承诺。（`PLAN.md:60`）
- **换基座单独一轮、可回退，冻结期不做。**（`PLAN.md:5`、`:151`）
