# 测试与验收记录（ACCEPTANCE）

> **状态：草稿**（2026-12-08 第 13 轮起草，随每轮更新）。验收项的定义以 `work/p10-product-polish/PLAN.md` §1 为准；规格见 `docs/product/SPEC.md`；已知缺陷见 `docs/product/KNOWN-ISSUES.md`。
>
> **版本行**：基座 DS-Bot **0.4.7**（AppImage sha256 `9b6162a6…cef0`）· 内嵌 DSH **0.2.2-rc.5** · 插件 dsh-superagent **0.1.0** · 安装器与脚本：仓库 `main`，提交 **b9d13f2a**（本表建立时；之后每次合并的回测记在 work/LOG.md）。
>
> **复跑人**：表里每一行现在都是执行者本人（主 agent，模型 GLM）。**多数行没有经过独立复核**（AC-10 部分通过，原因见 K-014）。经别人跑过的：「等 DS-Bot 团队窗口时只认真正的团队窗口页」一行（第 29 轮）经过只读审查、整改复查、验收各一次和验收复验两次；入库的验收清单（14 步）由验收子代理在干净的检出上从头复跑过两遍（第 29 轮，`m15-wait-window-2026-12-09/reviews/`）；另有两个子代理各照文档走了一遍安装（第 33、34 轮，不算复跑判据）；三个不在清单里的判据（连续 20 个主路径单元、卸载逐字节还原、演示 3 遍）由另一个验收子代理从头跑过一遍（第 35 轮，前两个通过；修判据之后的重跑是作者做的）。这些子代理都走会话默认路由，是不是另一家厂商没有核实。没有别人跑过的那些行，「通过」只是作者自测的结论，不是验收方的结论。不在验收清单上的三个判据（连续 20 个主路径单元、卸载逐字节还原、演示 3 遍）由另一个验收子代理在 `f6c84a93` 的干净检出上从头跑过一遍（第 35 轮，2026-12-10，`m21-independent-rerun-2026-12-10/`）：前两个通过，演示 3 遍里 1 遍不过（见 AC-8）。修判据之后的重跑是作者做的；第 35、36 轮的提交经过只读审查一次（第 36 轮，`m22-criteria-race-fix-2026-12-10/reviews/`）。

## 1. 总表

| 编号 | 结论 | 怎么验（命令） | 证据（`work/p10-product-polish/evidence/` 下） | source | 复跑人 |
|---|---|---|---|---|---|
| AC-1 干净安装 | **部分通过** | 安装段（带环境变量）：`DSH_LITELLM_API_KEY=… bash work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh <运行目录> <0.4.7 AppImage>`；不带环境变量、在设置里粘 key、自带网关：人手照教程走（判据脚本没有重放这一种，见 K-049）；主路径段：`… bash work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh <试验目录> <走完安装段的全新 home> :95 9335 <输出目录>`（建成员、建群、提及 Chief 派活、拿到结果，页面判据加会话文件八项）；装了 FUSE 的机器照一键开始走原本会在第 ③ 步撞上自动更新（第 24 轮查实）：现在第 ⓪ 步一条命令关掉它，撞上了安装器会说清原因（`scripts/tests/auto_update_tool_test.py` 8 条；真机 13 项，`m10-auto-update-trap-2026-12-09/`） | `m1-clean-install-2026-12-09/`（三次 PASS，clone 到 SuperAgent 就绪 142 到 143 秒）；`m1-main-path-2026-12-09/`（三次 PASS，启动到拿到结果 68 到 141 秒）；`m19-newcomer-walk-2026-12-10/`（没见过这个项目的子代理只照根 README 和教程走：装好 10 分 43 秒、健康检查通过 14 分 20 秒、主路径拿到结果约 17 分 42 秒，从开始做算起、clone 和下载都在内）；第二个新人（newcomer-2）在 `e30948cd`（第 33 轮改过的文档）上又走了一遍：`m20-newcomer-walk-2-2026-12-10/`（从开始做算起、clone 和下载都在内：装好并验证 14 分 49 秒、主路径拿到结果 26 分 08 秒，其中约 8 分钟耗在作者的界面操作工具上；教程第 1 步 ① 的直接运行 AppImage 因缺 FUSE 没走成，之后用的是解包目录里的 `AppRun`；这一遍没有验证到「在设置里粘 key」那条路） | 安装器、教程、判据 Hivebot；被测基座与主路径行为是 DS-Bot 上游的 | 主 agent；另有子代理 newcomer-1、newcomer-2 各照文档走过一次（不是复跑判据；第二个走的是改过的文档） |
| AC-2 主路径零回灌 | **通过** | `fresh-boot.sh` 的 A6、A7；负向：旧版插件（a6e2ed46）跑同一脚本必须变红 | `m1-chief-native-2026-12-08/`；此后每次回归的 `evidence:` 行 | 插件 Hivebot；Chief 会话是 DS-Bot 的 | 主 agent |
| AC-3 插件看得见 | **通过（最小版；只在 0.4.7 上）** | 侧栏有「SuperAgent 记账」条目、面板开得了、改一次状态界面跟着变（条数 +1、新的一句排最前）——`scripts/plugin-visibility-check.sh` 在真窗口里判；fresh-boot 的 A10 每次合并核对声明 | `m14-plugin-visibility-2026-12-09/` | Hivebot（约定是 DS-Bot 的） | — |
| AC-4 最小权限 | **通过**（有三处没测，见 §2） | `fresh-boot.sh` 的 A5；负向：把权限设置加回去，A5 必须变红 | `m1-permissions-2026-12-08/` | Hivebot | 主 agent |
| AC-5 稳 | **部分通过** | 回归、20 单元、故障注入、崩溃恢复四份判据，见 §2 | `m3-*` 四个目录、`m1-version-gate-2026-12-08/` | Hivebot 判据；被测行为多是 DS-Bot 的 | 主 agent |
| AC-6 卸载逐字节还原 | **通过** | `m6-uninstall-restore-2026-12-09/scripts/uninstall-restore-check.sh <试验目录> <输出目录>`：首启记清单 A → 安装 → 重装 → 起停 → 卸载 → 清单 B，比 `profiles/ds-bot`（R3），其余位置不多出东西（R3b）；旧安装器、旧插件必红 | `m6-uninstall-restore-2026-12-09/`：新安装器 PASS（rc=0），main 4990d772 的旧安装器 FAIL（rc=1，差的正是 `package.json`）；第 17 轮带修复的插件 PASS（rc=0，12 = 12），main 3f8b263c 的旧插件 FAIL（rc=1，R3b 多出 9 项） | Hivebot（被撤销的是我们的接入） | 主 agent |
| AC-7 Windows | **部分通过** | `verify-overlay-linux.sh`（Linux 上用 PowerShell 7 等价验证） | `m1-win-package-2026-12-08/`（pass=81）、`m1-version-gate-2026-12-08/`（pass=101） | Hivebot | 主 agent |
| AC-8 演示 | **通过**（三处保留意见，见 §2） | `DSH_LITELLM_API_KEY=<key> bash scripts/demo/demo-run.sh <运行目录> <DS-Bot-0.4.7-linux-x86_64.AppImage> 3` | `m5-demo-2026-12-09/`：`runs/demo-run-final.txt`，RESULT: PASS × 3，退出码 0；三遍各 146.7、137.5、131.7 秒 | Hivebot（脚本）；被演示的界面、Chief、成员是 DS-Bot 的 | 主 agent |
| AC-9 文档 | **部分** | 对照 PLAN §5 的六份文档；`scripts/tests/product_docs_tables_test.py` 核对 `docs/product/*.md` 里表格的列数 | 六份都有了：SPEC.md、ACCEPTANCE.md、AI-HALLUCINATION-LOG.md（第 13 轮起），DEMO-SCRIPT.md（第 20 轮），KNOWN-ISSUES.md、RELEASE-NOTES.md。写到的版本号互不矛盾。来源标注现在三处都有：根 README 开头两段（第 33 轮重写；PR #29 那一版没有合并）用大白话说了哪些是 DS-Bot 本来的能力（Chief、建 Bot、建群、@Chief 派活、TEAM_TOOLS）、哪些是我们的（安装器、插件、健康检查），SPEC §2 是一张逐项的表，DEMO-SCRIPT 每一步后面带 [DS-Bot] / [Hivebot]。还差的：六份都标着草稿，没有一份做过逐节的独立审查（每轮只读审查核的只是当轮改动到的说法） | Hivebot | 主 agent（自查） |
| AC-10 独立复核 | **部分通过** | 非执行者按脚本复跑并署名 | 入库的验收清单整遍从头复跑过两遍（第 29 轮，记录在 `m15-wait-window-2026-12-09/reviews/`）：`40d34f9b` 上一遍（`acceptance-2-verdict.md`、`acceptance-2-run/`），`707b6720` 上一遍（`acceptance-3-verdict.md`、`acceptance-3-run/`；14 步一致、0 步不一致，03:42–04:05；跑的那个子代理没留结论，接手的验收子代理核对记录后署名）。PR 的独立审查：PR #59、#61 合并前请了只读子代理（#60、#62 只改文档和证据，没有）。真新手走查：`m19-newcomer-walk-2026-12-10/`、`m20-newcomer-walk-2-2026-12-10/`（另外两个子代理做的，不是复跑判据）。第 35 轮（2026-12-10）：不在验收清单上的三个判据（连续 20 个主路径单元、卸载逐字节还原、演示 3 遍）由另一个验收子代理在 `f6c84a93` 上从头跑过一遍（`m21-independent-rerun-2026-12-10/`）：前两个通过，演示 3 遍里 1 遍不过，顺带查出判据脚本自己的四处毛病（都已修）；作者重跑时又撞见两处（K-067、K-068），第 36 轮修掉、重跑通过（仍是作者自己跑的）。**还差的**：第 32 轮以后的入库验收清单没有再由非执行者从头复跑；不在验收清单上的判据里，版本门槛、在设置里粘 key 那条路、插件可见性还只有作者自己的实走；第 35、36 轮修判据之后的重跑都是作者做的 | Hivebot 判据；被测行为多是 DS-Bot 的 | 验收子代理两遍（第 29 轮：`40d34f9b` 上一遍、`707b6720` 上一遍）；第 35 轮一遍（`f6c84a93` 上不在清单里的三个判据）；之后没有 |

## 2. 逐项明细

### AC-1 干净安装（部分通过）

- **过了的是安装段**（2026-12-09）：在模拟的干净机器上（全新的 HOME、PATH 里没有 node / pnpm、不继承 DSH 变量、没有 DBus、自己的 Xvfb；系统还是开发机的 Ubuntu 24.04.5），一个脚本照 `scripts/dsbot-provision/README.md` 从 `git clone` 走到第 5 步，只跑教程里写的命令；界面上的点击由 CDP 代替人手。两次都 `RESULT: PASS on DS-Bot 0.4.7（repo 88e63db）`：clone 58 秒、缺 FUSE 后解包 7 秒、首次安装（含构建插件）27 秒、点模型后 11 秒 / 10 秒出开场，从 clone 到「SuperAgent 就绪」142 秒 / 134 秒，不含下载 AppImage。
- **主路径段也过了**（2026-12-09 第 19 轮）：建成员 → 建群 → 提及 Chief 派活 → 拿到结果，照 `classroom/START-HERE.md` 第 2 节的操作在图形界面里走，三次 `RESULT: PASS on DS-Bot 0.4.7`；后两次从启动到拿到结果 67.6 / 67.9 秒，第一次 141 秒。判据里「插件投进来的消息 = 0」「Chief 主会话仍是原生的」都成立。界面上具体怎么点写进了教程第 5b 节。证据 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/`。
- **换一种给法也过了**（2026-12-09 第 23 轮，work/p10-product-polish/evidence/m9-first-run-2026-12-09/）：**不带任何环境变量**，装完后在 DS-Bot 自己的 Settings → Models → LiteLLM (local) 里粘 key；网关换成另起的一个 LiteLLM（127.0.0.1:4002，模型名 hb-review-model，带 `--base-url` / `--model`）。第 1 步到第 5 步通过（health-check `RESULT: SuperAgent 就绪`），第 5b 步主路径通过（建成员、建群、提及 Chief 派活，发出后 30 秒文件落盘、22 秒后群里回复），完全退出再打开后 Chief 用存下来的 key 照常回话（9 秒）。同一天查清自动更新：解包启动只弹框；直接运行 AppImage（用 `APPIMAGE_EXTRACT_AND_RUN=1` 代替 FUSE 挂载）15 秒自动下载、退出时把 0.4.7 换成 0.4.9；第一次启动前关掉或下载后关掉 Automatic updates 都不换（各一次）。这些脚本改动与读数的单测 7 条、model-check 15 条。
- **没见过这个项目的人只照文档走了一遍**（2026-12-10 第 33 轮）：一个不带任何项目知识的子代理（newcomer-1），只许读根 README 和安装教程（含排障表），在空的家目录、PATH 里没有 node / pnpm、没有 FUSE 的干净终端里，从 `git clone`、下载 AppImage 开始：装好 10 分 43 秒，健康检查 `RESULT: SuperAgent 就绪` 14 分 20 秒，第 5b 步主路径（建成员、建群、@Chief 派活、16 秒落盘、成员回群、Chief 收尾）约 17 分 42 秒（三个用时都从开始做算起，clone 和下载都在内）；没有一步要脱离文档去做。它提了 10 个卡点（11 条建议），都处理了：9 条改在教程里，其余是 `model-check.sh` 的一句输出和根 README；行首编号的统一没改，记 K-061。`scripts/tests/newcomer_docs_test.py` 钉住这些写法（只读审查者做的 17 项变异起初只抓住 4 项，返修后补到 14 条；重跑的输出在 m19 的 `reviews/`）。证据 `work/p10-product-polish/evidence/m19-newcomer-walk-2026-12-10/`。
- **为什么仍只算部分通过**：① 作者之外只走过两次，而且走的都是子代理不是人：它们读文档、点界面都靠工具，墙钟时间含它们的思考；② 不是新装的系统，只隔离了 HOME、PATH、DBus 和显示；③ 没有托盘、没有窗口管理器：作者那几遍退出用调试接口代替托盘菜单，两个新人那两遍都是按进程号结束进程（教程「看不到托盘图标时」那条路）；托盘菜单里的 Quit 没有验证；④ 主路径的界面点击由调试接口代替人手，真实鼠标键盘没有验证；⑤ 没有独立复跑（AC-10）。
- 这一路撞到并已写回教程的五处：缺 FUSE（干净的 Ubuntu 24.04 第一次运行就遇到）、怎么才算完全退出（关窗口不算，K-042）、sha256 在哪个目录核对、隐私框点 Turn all off 就关、更新框的版本号会变。详见 `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/README.md`。
- **第二个「新人」照改过的文档又走了一遍（2026-12-10 15:40–16:12，子代理 newcomer-2，文档 `e30948cd`）**：从开始做算（clone 和下载都在内）装好并验证 14 分 49 秒、主路径拿到结果 26 分 08 秒，没有一步要脱离文档；唯一没走成的命令是第 1 步 ① 的直接运行 AppImage（这台机器缺 FUSE，排障表第一行指了路，之后用的都是解包目录里的 `AppRun`）。它提的 11 条意见里 10 条关于文档，都改了（第 4、10 条只改了一部分）；另 1 条关于仓库的 `CLAUDE.md`，等用户定。约 8 分钟耗在作者的「眼睛和鼠标」工具上（包装脚本接的是没修过的旧工具，H-137）。这一遍没有验证到「在设置里粘 key」，那条路的依据仍是上一个新人的那一遍。证据 `m20-newcomer-walk-2-2026-12-10/`。

### AC-2 主路径零回灌（通过）

- 命令：`env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR -u ELECTRON_RUN_AS_NODE bash scripts/fresh-boot.sh`，期望 exit 0，输出 `A6 first run: no-echo=ok plugin_messages=0`、`A7.1 … chief-native=ok`、`evidence: A3=PASS … A4-worker=PASS A4-chief=PASS`。
- 读数（m1-chief-native，0.4.7）：110 秒；插件投进 Chief 会话的消息 0 条；trigger 2 条、各 1 个 watchOnly 判定、工单 0；Chief 最新一次请求 19,801 字、51 个工具（原生）。旧版插件的构建跑同一脚本：A6、A7 FAIL，exit 1。两个曾被旧版接管的 home 升级后回到原生（见 §5 第 3 条的核实）。
- 局限（README 明说的）：系统提示没做逐字节等值比较；独立部署只有单测。

### AC-4 最小权限（通过）

- 命令：同上，看 `A5 OK: chief permission workspace-write/ask = profile default`；负向：把 `permissionPresets.set` 加回去再跑，A5 FAIL、exit 1。
- 读数（m1-permissions，0.4.7）：修后 98 秒 exit 0；旧 home 重装后全权被收回；当时单测 103 条全过。
- 没测的三处：重启后、换段后的权限读数；worker 越界写入在界面上的样子；「旧 home」是同一试验目录里由变异构建建出来的，不是真实使用过的 home。

### AC-5 稳（部分通过）

| 子项 | 结论 | 命令 | 读数 | 证据 |
|---|---|---|---|---|
| 判据脚本前提不成立时不假通过 | 通过（四份已迁移；六份待迁（第 26 轮起含 `scripts/fault-injection.sh`），K-046） | `bash m7-verdict-2026-12-09/scripts/negmatrix.sh <仓库> <输出目录>` | 之前（main 76295631）：`main-path-walk.sh` 缺 key、多一个参数都是退出码 0；之后：退出码 3、2，最后一行 `RESULT: REFUSED`。迁移后正例：演示 1 遍、崩溃恢复判据都是 `RESULT: PASS on DS-Bot 0.4.7`，退出码 0 | `m7-verdict-2026-12-09/` |
| 等 DS-Bot 团队窗口时只认真正的团队窗口页 | 通过（K-053，第 29 轮；合并后经只读审查、整改复查、验收各一次、验收复验两次，返修三轮） | §5 的 pytest 一行（wait_window_test.py 55 条）；用启动器的七份判据各跑一遍（崩溃恢复、空闲观感、界面三处核对、干净安装实走、演示脚本、故障注入、启动时序） | 第 29 轮：等窗口的写法收成 scripts/lib/wait-window.sh（只认「类型是 page、主机是 127.0.0.1」，取不到这个库就退出 2、不退回宽条件）；四份 gui-up.sh（一份是软链）、ac1-lib.sh 和演示脚本都改用它。实测启动后第 0.29 秒壳窗口先出现、团队窗口页第 3.13 秒才出现，旧写法会早 2.84 秒放行（复验后的小修上按验收清单重测；此前几遍的读数见该目录 README）。第一版合并后经独立审查（12 条意见：中 3、低 9），返修三轮后七份判据从 f5b9ed27 按入库的验收清单（`m15-wait-window-2026-12-09/scripts/accept.sh`）重跑都通过（启动时序那一步没有 RESULT 行，看的是读数和退出码；其余六份 RESULT: PASS）；启动器等不到窗口时退出 4 并把自己起的应用关掉（实走过）。54 条测试守着 | m15-wait-window-2026-12-09/、m12-fault-injection-verdict-2026-12-09/ |
| 新手不给环境变量、在 DS-Bot 设置里粘 key（K-049） | 通过（只在 0.4.7 上） | `bash scripts/stored-key-walk.sh <试验目录> <隔离 home>`（第 27 轮起，约 3 分钟；key 不进 DS-Bot 进程的环境） | 第 27 轮：从全新的 home 24 项通过，`RESULT: PASS`；整遍 3 分 08 秒；粘完 key 4.4 秒后首屏变成「Pick a model for me first」；撤销接入后 profile 里没有 litellm provider、界面上没有我们的模型按钮，Chief 仍可用；重新接入后 3 秒回 PONG | `m13-stored-key-walk-2026-12-09/` |
| 插件做的事在界面上看得见（AC-3 / K-013） | 通过（最小版；只在 0.4.7 上） | `bash scripts/plugin-visibility-check.sh <试验目录> <隔离 home>`（第 28 轮起，约 1 分钟） | 第 28 轮：10 项通过，`RESULT: PASS`；条数 2 → 3；全新安装、没选模型时条目就在、面板能开；装旧插件 → REFUSED | `m14-plugin-visibility-2026-12-09/` |
| 回归每次合并都跑 | 通过 | `fresh-boot.sh` | 77 到 110 秒；基线守卫后输出带 `RESULT: PASS on DS-Bot 0.4.7（repo …）` | 各轮 `fresh-boot-post-merge-047.txt`；第 7 到 10 轮的那几次实为 0.3.8，已更正（K-035） |
| 连续 20 个主路径单元 | 通过 | `m3-soak-20-2026-12-08/scripts/soak-20.sh <试验目录>` | 20/20，632 秒，中途 1 次正常退出、2 次崩溃、3 次轮转；合并后再跑 557.5 秒也通过。**第 35 轮非执行者复跑**（2026-12-10 19:04–19:14，`f6c84a93`，验收子代理）：20/20，10 分 01 秒，1 次正常退出、2 次崩溃、3 次轮转；重启后分别 52.6、57.0、51.0 秒文件自己落盘，两次崩溃后点一次 Continue 就恢复；它读脚本时指出 health-check 那一步传错了 home（K-065，已修）。**作者修好 health-check 那一步之后**在 `8d770776` 上重跑两遍，都停在暖场、20 个单元没有跑起来（K-067：第一遍 Chief 在处理引擎重启和「工作单已停止」两条通知，一步等了 79 秒；第二遍发话后 34 秒就判了没回 PONG，离 90 秒的上限还远）——这两遍既不能当通过，也不能说明产品不稳。**第 36 轮查清是判据自己的两处竞态（K-067），修掉之后重跑**（2026-12-10 21:42:43–21:55:15，`b73afb84`，作者，负载 6.84 上下）：20/20，612.2 秒，引擎启动 4 次、会话段轮转 3 次；暖场 17.2 秒回了 PONG；正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒（脚本自己印的「耗时中位数 12.3 秒」是按时间顺序取的中间一个，它的中位数不排序，K-069；这几个数是只读审查者用 `soak.json` 复算的）；正常退出后 worker 自己续跑，56.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（60.1 秒、52.0 秒文件落盘）（`m22-criteria-race-fix-2026-12-10/`） | `m3-soak-20-2026-12-08/`、`m21-independent-rerun-2026-12-10/`、`m22-criteria-race-fix-2026-12-10/` |
| 网关停、key 错、断网 | 通过 | `F3=1 bash scripts/fault-injection.sh <试验目录> <隔离 home>`（第 26 轮起；不带 F3 约 3 分钟，带 F3 约 8 分钟）。旧入口 `…/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh` 留作历史 | 第 26 轮带断网整遍 13 项通过：网关停 17.1 秒出卡片、点 Retry 后 5 秒回话；key 错 0.0 秒出卡片；断网 300.6 秒才出第一行提示、恢复后 4 秒自动回话；空 home 首启一遍、同一个 home 再跑一遍也过 | `m12-fault-injection-verdict-2026-12-09/`（第 26 轮）；`m3-fault-injection-2026-12-08/`（第 9 轮） |
| 基座版本不符 | 部分 | `version-gate-check.sh` 的 G2、G3、G9 | 安装器拒绝未验证过的版本、数据目录 852 个文件逐字节不变；放行后记 unverified；健康检查提示不一致。**界面上的样子只在无界面引擎上验过一次**（界面无异常、健康检查全绿） | `m1-version-gate-2026-12-08/` |
| 正常退出后恢复 | 通过 | 同 20 单元 | 退出后 worker 自己续跑，不需要人点 | `m3-soak-20-2026-12-08/` |
| 引擎崩溃后恢复 | **口径待定** | `crash-recovery-check.sh` | 引擎被杀后不会自己重启：启动窗口出失败页，点 Try again 约 2 秒回来；被打断的委派要点 Continue，并且从头重做。第 14 轮在 **DS-Bot 0.4.7** 上重跑通过（`crash-recovery-check-rerun-047.txt`：Try again 后 3 秒出现暂停的委派、界面上看得到带 Continue 的卡片、20 秒后仍暂停，点 Continue 后 64 秒结果落盘；C6 到 C8 全过）。另一种形态不用点——worker 重启后自己接着干——判据已认，但在通过的运行里还没走到过 | `m3-crash-recovery-2026-12-08/`（第 12 轮之前的输出没记版本） |

- 崩溃恢复与完成标准的字面不一致：标准写的是「引擎崩溃后能自动恢复」，实测是两个动作都要人点一下（DS-Bot 的行为，K-029、K-033）。按哪个说法验收，等用户定。 另：恢复有两种形态——引擎被杀时正有工具调用在跑，委派暂停等人点 Continue；没有在跑的工具调用时 worker 自己接着干（K-029、K-033）。
- 崩溃恢复的留证输出没有版本行：第 14 轮判据脚本加了基线守卫，并在 DS-Bot 0.4.7 上重跑，留证换成带版本行的（`crash-recovery-check-rerun-047.txt`）。
- 局限：20 单元和故障注入都跑在无界面引擎上；崩溃恢复只在 Xvfb 的图形界面上跑过，连续两次以上崩溃、多 worker 并行、慢网关没做；断网超时是上游默认的 5 分钟（K-031）。

### AC-6 卸载逐字节还原（通过）

- 口径：SPEC §10——「逐字节」比的是**安装器管的位置**（`<home>/.ds-bot/profiles/ds-bot` 整个目录：内容与权限）；`sessions/`、`storages/` 是 DS-Bot 与插件运行时的数据，不在口径内。期间不改 DS-Bot 设置。第 17 轮起另计一条 R3b：期间 DS-Bot 自己不往 `sessions/`、`storages/` 写东西，所以撤销后这里多出来的只可能是插件留下的，必须为空。
- 读数（2026-12-09，DS-Bot 0.4.7，无界面引擎）：`profiles/ds-bot` 下 4 个文件、2 个目录，A = B；安装痕迹一个不剩；状态目录默认保留、`--purge-state` 才删；撤销后引擎照常起停。
- 这一轮查出并修掉 K-041（`package.json` 差一个空对象）：判据先红（旧安装器 FAIL）后绿。
- 复跑（第 17 轮，2026-12-09 03:45，DS-Bot 0.4.7，无界面引擎，repo 032614d9）：`.ds-bot` 整个目录撤销前后都是 12 个文件，A = B；R3b 为空（`uninstall-restore-check-after-fix-047.txt`）。
- **第 16 轮的保留意见（K-040）第 17 轮解除**：插件不再在 Chief 出现前的空窗里自建兜底会话。同一判据下旧插件 R3b 多出 9 项（FAIL (1)），新插件为空（PASS）；`fresh-boot.sh` 新增 A9，旧插件必红（`fresh-boot-before-fix-047.txt`）。仍然成立的限定：已经用旧插件接入过的 home 里那个空会话不会自动清；Windows 增强包重打之前那边仍是旧行为。
- **第 35 轮非执行者复跑**（2026-12-10 19:14–19:15，`f6c84a93`，验收子代理）：17 行 OK、0 行 FAIL，`RESULT: PASS on DS-Bot 0.4.7`；清单 A = B，都是 12 行（8 个文件、4 个目录），它自己把两份清单 `cmp` 过。它读脚本时指出最可能空转通过的地方是判据不断言「中间真装过」——它看了安装那一步的原始输出，确认装了。证据 `m21-independent-rerun-2026-12-10/restore/`。

### AC-7 Windows（部分通过）

- 命令：`bash scripts/win-package/build-win-package.sh`，然后 `PWSH=<pwsh 路径> bash scripts/win-package/verify-overlay-linux.sh`。
- 读数：pass=101 fail=0（第 11 轮）；包 sha256 db98e89f…。
- 没做的：0.4.7 的包没在 Windows 上跑过（上一版 2026-11-22 在 Win11 上跑过一次）；等价验证用的是 PowerShell 7.4.6，目标机是 5.1；Windows 上没有健康检查脚本；安装中途断电没注入。

### AC-8 演示（通过）

- 命令：`DSH_LITELLM_API_KEY=<key> bash scripts/demo/demo-run.sh <运行目录> <DS-Bot-0.4.7-linux-x86_64.AppImage> 3`。
- 读数：`RESULT: PASS × 3 on DS-Bot 0.4.7（repo 62ac381；Ubuntu 24.04.5 LTS；运行目录 /tmp/demo-final）`，退出码 0。三遍各 146.7、137.5、131.7 秒；clone 58.01 秒，整次 486.3 秒（不含下载 AppImage）。
- 每一遍是一个全新的 home，走 S1 到 S8：首启并退出 → 安装 → 选模型出开场 → 健康检查与模型检查 → 建成员、建群、@Chief 派活、拿到结果 → 撤销 → 撤销后再启动。界面上该人点的地方由调试接口代替，更新框和隐私框由脚本点掉，没有人工步骤。
- 没通过时的样子也留了一份：判据写错的那次（`runs/demo-run1-before-fix.txt`）是 `RESULT: FAIL (1)`、退出码 1，没有被打成通过。
- 被拒绝时的样子也留了：调试口被占、这台机器上已有 DS-Bot 在运行 → 退出码 2，什么都不启动；没给 key → 3；AppImage 的 sha256 对不上 → 4，并打「RESULT: ABORTED」（证据目录 `runs/neg-*.txt`）。
- 三处保留意见：①第 35 轮（2026-12-10）起有非执行者复跑一遍：3 遍都从头走到 S8、没有人管，第 1 遍不过（见下面）。②自动版在 Xvfb 里跑，退出用调试接口代替托盘菜单；它说明这条路上没有需要人来解决的步骤，不代替真桌面上的人工演练，那件事还没做。③仓库只 clone 一次、三遍共用，「首次安装含构建插件」只走了第 1 遍。
- 没进「每次合并都跑的回归」：要用真模型，每遍两三分钟。
- 驱动脚本的版本：跑出这 3 遍读数的脚本是提交之前的一版（sha256 前 16 位 718e4dea130caa82，比提交里的那一版早一处改动：撤销后启动时先点掉更新框再截图）；提交里的 `scripts/demo/demo-run.sh`（前 16 位 68c4d8a34afafef6）合并后在全新 clone 上只跑了 1 遍作回测，读数记在 `work/LOG.md` 第 20 轮。
- **第 35 轮非执行者复跑**（2026-12-10 19:16–19:26，`f6c84a93`，验收子代理）：`RESULT: FAIL (2) on DS-Bot 0.4.7 × 3`、退出码 1——第 2、3 遍通过（127.2、150.8 秒），第 1 遍（198.1 秒，含首次构建插件）不过的只有主路径判据的一项：当时要求 Chief 的收尾话里带文件名，而那一遍 Chief 没有出声——它回的是一句界面不显示的静默话 `[PASS]`（DS-Bot 的设计，见 K-064），用户在群里看到的是成员回报（带文件名，文件也在）之后 Chief 没有接话。它原样补跑的 3 遍全过。到这一天为止六遍里有一遍是这样（K-064）。日志里其实有 3 行 FAIL、结论行写 (2)：脚本把自己的 FAIL 行转给计数时接了管道，少算了 2（已修）。
- **这一遍顺带查出判据脚本自己的毛病，都修了**（提交 `d147e1a4`、`8d770776`）：①「应用和引擎都退干净了」里的引擎那一半在 0.4.7 上从来没真查过——`engine_pids` 只认进程名是 node 的，DS-Bot 自带的 node（v24）把主线程叫 MainThread（K-063）；② 上面那个少算的计数；③ 演示脚本写死从公开仓库 clone，要测某个提交时测到的不一定是手上这一份（加了 `DEMO_CLONE_URL`，K-066）；④ 主路径判据的收尾一项改成「成员交活之后 Chief 在群里回过话」，带不带文件名只记读数（K-064）。
- **作者在修好的提交上重跑**（从本地检出 clone，`DEMO_CLONE_URL` 指到它）：第一次（`d147e1a4`）当场 `RESULT: ABORTED`、退出码 4——第一版里作者自己写错两处（clone 没给目标目录名、一行提示里留了占位符），什么都不启动。改掉（`8d770776`）后第二次：`RESULT: FAIL (15)`、退出码 1——第 1 遍通过（177.0 秒；这一遍里「首启后完全退出（应用和引擎都退干净）」是引擎真被查过的第一次通过），第 2、3 遍不过：两遍都是主路径判据建群之后读窗口标题，读成了上一个会话的「Recorder-A」，再拿这个错群名去找会话证据，六项全不过。产品本身是好的（文件 36 秒、23 秒落盘，群里回报，撤销都成了）。这是判据的又一处毛病（读群名只读一次、不核对；这次负载在 14 上下，之前十几遍负载 7 上下没出现过）。第 36 轮修掉（K-068）；修后作者重跑演示 3 遍（2026-12-10 21:55:15–22:03:55，`b73afb84`，作者）：3 遍全过（189.5、157.5、155.5 秒，从开始到结束 516.8 秒），三遍建群后读到的群名分别是「You, Chief, Recorder-A」「You, Chief, Recorder-A」「You, Chief, Recorder-A」（建群这一步 3.381、3.399、3.397 秒，发出到文件落盘 33.05、29.81、33.00 秒）（`m22-criteria-race-fix-2026-12-10/`）。
- 证据 `m21-independent-rerun-2026-12-10/`：任务书、它的报告和过程记录、各步原始输出、第 1 遍的现场（主路径输出和四张截图）、作者重跑的输出。
- 证据 `m22-criteria-race-fix-2026-12-10/`：K-067、K-068 的查清与修复——先写测试看红的输出、变异记录、在真引擎上量「会话尾什么时候到」的探针、第一版两处错的那一遍重跑输出、修好之后重跑 20 单元和演示 3 遍的输出。

## 3. 每次合并都跑的回归

| 命令 | 什么时候跑 | 最近一次 |
|---|---|---|
| `python3 -m pytest -q scripts/tests` | 每次合并 | 379 条全过（第 37 轮；第 36 轮是 356 条；第 35 轮是 335 条；第 34 轮是 325 条；第 33 轮是 323 条；第 32 轮 PR #61 只读审查、两次整改复查三次返修之后是 309 条；其中判定库 `verdict_library_test.py` 24 条、`xvfb_reap_test.py` 41 条、`fault_probe_quiet_test.py` 10 条、`dsbot_update_test.py` 8 条、`auto_update_tool_test.py` 10 条、`newcomer_docs_test.py` 16 条、`evidence_checksums_test.py` 5 条、`fault_injection_test.py` 9 条、`stored_key_walk_test.py` 8 条、`plugin_visibility_test.py` 6 条、`fresh_boot_a10_test.py` 4 条、`wait_window_test.py` 55 条、`engine_pids_test.py` 3 条、`verdict_rerun_findings_test.py` 5 条、`soak_wait_test.py` 22 条、`mp_group_title_test.py` 7 条、`main_path_evidence_test.py` 22 条、`page_wait_test.py` 12 条；含文档表格与幻觉日志计数的一致性检查，以及第二次验收复验之后加的一条——这一行写的总数和逐文件条数要和实际收集到的一致） |
| `scripts/tests/verdict_library_test.py`（在 pytest 里）加负向矩阵 `m7-verdict-2026-12-09/scripts/negmatrix.sh <仓库> <输出目录>` | 判据脚本改了 | 已迁移的几份前提不成立都是非零退出，最后一行 `RESULT: REFUSED`（找不到判定库时没有 RESULT 行，只有一行说明和退出码 2）；之前 `main-path-walk.sh` 缺 key、多一个参数是退出码 0（第 21 轮） |
| `fresh-boot.sh`（见 AC-2 的完整命令） | 每次合并；只在基线版本上出结论 | `RESULT: PASS on DS-Bot 0.4.7（repo b9d13f2a）`（第 12 轮） |
| 入库的验收清单 `m15-wait-window-2026-12-09/scripts/accept.sh`（14 步，约 19 到 23 分钟） | 判据脚本改了之后；每次合并 | 第 29 轮合并后（3139bc12）：12 步一致、2 步不一致（05、06；原因是 K-057，和这次改动无关），在同一个 home 上把两步重跑都通过；跑完留下一个 Xvfb（K-058）。证据 `m16-post-merge-regression-2026-12-10`。第 32 轮（PR #61）：在 25d390b6 上 13 步一致、第 10 步不一致（K-060，判据原有的一个竞争，当场修掉）；在 442f136b 上 14 步一致，结束时 app=0 engines=0、Xvfb :96 起跑 0 个结束 0 个，两份汇总都能按严格的 UTF-8 读（这两遍够长的片段各只有一行，旧的按字节截也不会截坏——算不上 K-059 修好了的证据，证据是那条测试和变异检查）。只读审查返修之后（`af80569b`）13 步一致，第 12 步没过是和整改复查子代理的实验撞车（它起的替身被演示脚本数成了没退的应用），单独重跑通过。整改复查返修之后（`0086dac5`）14 步一致、0 步不一致；第二次整改复查的返修之后没有再在合并前跑整遍清单。合并之后从 main（`f8dafa22`）的干净检出又跑了一遍（12:50:26–13:13:18）：14 步一致、0 步不一致；结束时 app=0 engines=0、Xvfb `:96` 起跑 0 个结束 0 个，代理口和调试口都没有监听；原始记录在 `m17-xvfb-reap-2026-12-10/post-merge-f8dafa22/`，读数表在 work/LOG.md 第 32 轮。证据 `m17-xvfb-reap-2026-12-10` |
| `verify-overlay-linux.sh` | Windows 脚本或插件变了 | pass=101 fail=0（第 11 轮） |
| `app/superagent` 的 vitest | 插件源码变了 | 129 条（第 7 轮） |

复跑须知：试验目录（默认 `/tmp/dsbot-trial`）里要有当前基线的 `squashfs-root`；图形界面判据从仓库 `app/ui/.env` 的 `LITELLM_MASTER_KEY` 取网关 key（只进进程环境，不落文件）；机器在跑 GPU 训练，负载高时不要跑全量；核对残留进程用 `pgrep -f 'resources/app/src/host[.]mjs'`（不带方括号的写法会匹配到命令自己）。

## 4. 证据目录索引

| 目录 | 对应的验收项 / 缺陷 | 留证那次跑在哪个版本上 |
|---|---|---|
| `m1-headless-engine-2026-12-08` | 回归底座（无界面起引擎） | 0.4.7 |
| `m1-permissions-2026-12-08` | AC-4 | 0.4.7 |
| `m1-installer-upgrade-2026-12-08` | K-004、K-008（重跑安装器会更新已装文件） | 0.4.7 |
| `m1-chief-native-2026-12-08` | AC-2；K-002、K-003 | 0.4.7 |
| `m1-win-package-2026-12-08` | AC-7（部分） | 0.4.7，Linux 上等价验证 |
| `m1-version-gate-2026-12-08` | K-032、K-035；AC-5 的版本不符 | 0.4.7（另拿 0.3.8 做对照） |
| `m2-ui-footprint-2026-12-08` | 插件在界面上的样子；K-010 到 K-012 | 界面判据 0.4.7；三份 `-038.txt` 是 0.3.8 |
| `m3-startup-convergence-2026-12-08` | K-005 到 K-007（启动后两处收敛） | 0.4.7 |
| `m3-crash-recovery-2026-12-08` | AC-5 崩溃恢复；K-029 | 第 12 轮之前的留证没记版本（§5 第 1 条）；第 14 轮重跑的 `crash-recovery-check-rerun-047.txt` 是 DS-Bot 0.4.7 |
| `m3-fault-injection-2026-12-08` | AC-5 四种故障；K-030、K-031 | 0.4.7 |
| `m3-soak-20-2026-12-08` | AC-5 连续 20 单元；K-033、K-034 | 0.4.7 |
| `m2-idle-look-2026-12-08` | 等 bot 干活时像不像卡住；K-036、K-039 | 第 12 轮的 run14 没记版本；第 14 轮重跑的 `idle-look-check-047.txt` 是 DS-Bot 0.4.7 |
| `m3-a4-flake-2026-12-08` | K-019（A4-worker 偶发失败） | 0.4.7（每次都带版本行） |
| `m6-uninstall-restore-2026-12-09` | AC-6；K-040、K-041 | 0.4.7（每次都带版本行） |
| `m1-clean-install-2026-12-09` | AC-1（安装段）；K-042、K-043 | 0.4.7（repo 88e63db；RESULT 行里带版本） |
| `m1-main-path-2026-12-09` | AC-1（主路径段）；K-044 | 0.4.7（repo d380723b；RESULT 行里带版本） |
| `m5-demo-2026-12-09` | AC-8 | 0.4.7（repo 62ac381；RESULT 行里带版本；驱动脚本是提交之前的一版，见 README「驱动脚本的版本」） |
| `m7-verdict-2026-12-09` | K-046；判据脚本的收尾（判定库、负向矩阵） | 0.4.7（正例的 RESULT 行里带版本） |
| `m8-upstream-049-2026-12-09` | 上游 0.4.9 预评（只读；要不要升基线待定） | 0.4.9（repo 76295631） |
| `m9-first-run-2026-12-09` | AC-1（不带环境变量、设置里粘 key、自带网关）；K-016、K-017、K-048 | 0.4.7（repo 0f78106f；人手走，没有 RESULT 行） |
| `m11-upstream-049-eval-2026-12-09` | 上游 0.4.9 能不能当基线的评估（只读；基线没换）；K-051、K-052 | 0.4.9（repo fc48740c 加第 25 轮的改动；首启回归 PASS，崩溃恢复一遍 PASS 一遍 FAIL，主路径 FAIL，故障注入没跑成） |
| `m12-fault-injection-verdict-2026-12-09` | 故障注入判据接到判定库（空 home 可跑、前提不成立不假通过）；K-046 | 0.4.7（repo b985da9b + 第 26 轮改动；带断网整遍 13 项通过） |
| `m13-stored-key-walk-2026-12-09` | 「不带环境变量、在 DS-Bot 设置里粘 key」这条路的可重放判据；K-049 | 0.4.7（repo a8d89922 + 第 27 轮改动；从全新的 home 24 项通过） |
| `m14-plugin-visibility-2026-12-09` | 插件在界面上看得见（侧栏条目 + 只读面板 + 改状态界面跟着变）；AC-3 / K-013 | 0.4.7（repo 93a69a7d + 第 28 轮改动；界面判据 10 项通过） |
| `m15-wait-window-2026-12-09` | 等 DS-Bot 团队窗口时只认真正的团队窗口页（共用一个函数，四份 `gui-up.sh`、干净安装实走和演示脚本都改用它）；K-053 | 0.4.7（repo 4041309d + 第 29 轮两轮返修加复验后的小修，f5b9ed27；54 条测试；返修后七份判据按入库的验收清单重跑都通过，两次验收复验都通过，读数见该目录 README） |
| `m16-post-merge-regression-2026-12-10` | 第 29 轮合并后回测（入库的验收清单 14 步）；K-057、K-058、K-059 | 0.4.7（repo 3139bc12；12 步一致，05、06 没过后在同一个 home 上重跑通过；读数和 Chief 会话记录的摘录见该目录 README） |
| `m17-xvfb-reap-2026-12-10` | K-058、K-059、K-060 的修复：变异检查 79 项（第一版 13 项，只读审查返修之后 26 项，整改复查返修之后 34 项，第二次整改复查返修之后 6 项）；入库的验收清单五遍（分支上四遍：第一遍 13 步一致，第二遍 14 步一致，第三遍 13 步一致、第 12 步撞车后单独重跑通过，第四遍 14 步一致；合并后从 main 跑的一遍在 `post-merge-f8dafa22/`）；只读审查、两次整改复查的报告在 `reviews/` | 0.4.7（repo 25d390b6、442f136b、af80569b、`0086dac5`，合并后的 f8dafa22；读数表由脚本从原始记录里抽，见该目录 README；PR #61 的只读审查子代理把前两遍的读数逐格对过原始记录） |
| `m18-k057-research-2026-12-10` | K-057 的只读调查：DS-Bot 的记忆更新通知是谁发的、什么时候发、能不能关 | 0.4.7 和 0.4.9 的标签源码加 0.4.7 的打包产物（四个文件逐字节相同；0.4.9 那边只读审查子代理又比了四个，也相同）；没有运行 DS-Bot；作者抽查了 6 处 |
| `m10-auto-update-trap-2026-12-09` | AC-1（装了 FUSE 的机器不被自动更新换成没验证过的版本）；K-048 | 0.4.7（repo 4ed12485 加第 24 轮的改动；真机 13 项全过，RESULT: PASS on T6（13/13）） |

## 5. 建这张表时发现并处理的问题

整理人是一个只读子代理（只读文件，没有复跑任何东西）。它报了十处读不通或互相矛盾的地方，逐条处置如下；没有处置的写明留给哪一轮。

1. **崩溃恢复的留证没记版本**（`m3-crash-recovery`）：第 11 轮的更正里写「被测的 home 是 fresh-boot 在 0.3.8 上建好再装的」，但那个试验目录已经不在，这句话核实不了；图形界面和建 home 的回归读的是同一个 `squashfs-root`，更可能本来就是一个版本。处置：判据脚本加基线守卫，在 0.4.7 上重跑留证；更正里的那句话改掉。 第 14 轮：已加守卫、已重跑，输出带版本行。
2. **`m2-ui-footprint` 引的 `flake-loop.txt` 是空文件**，「连跑 10 次全部 PASS」没有原始输出支撑，只有 work/LOG.md 的一句记录；次数也有 14 次和 12 次两种说法。处置：README 写明；第 13 轮重做了 12 次连跑（`m3-a4-flake`）。
3. **`m1-chief-native/upgrade-check-047.txt` 里 `no-echo=fail`**：README 只写「都回到原生」，没解释。第 13 轮读会话文件核实：home 里那 1 条插件消息（seq 34）是旧插件在升级前约 2.6 小时投进去的；升级后那句话（seq 52）之后没有任何插件消息；两个 home 里「0 个判定」的 trigger 也都是升级前留下的。处置：README 补一句。
4. `m3-soak-20` 的「前 6 个 10.2 秒、后 6 个 14.3 秒」不在原始输出里：README 已说明那是发现驱动脚本的算法写错之后从 soak.json 重算的，原始汇总行的 9.2 秒对 16.3 秒不作数。不用改。
5. `m2-idle-look` 复现命令里有一个反引号笔误（``S` 应为 `$S`），基线写的解包目录和复现用的不是同一个路径（都是 0.4.7，后者是软链）。处置：改 README。
6. `m3-startup-convergence` 的变异运行输出里没有退出码行（README 写 exit 1）；`bind-latency.sh` 写死了试验目录、探针要先拷过去，README 没说。处置：README 写明；退出码留给以后重跑时补。
7. `m3-crash-recovery` 的 C7：健康检查桌面模式的原文是「SuperAgent 就绪（绑定一致性未核对）」，README 记成 OK。处置：README 改成原话。
8. 故障注入的 F1e 只在失败时才打印，所以通过时的输出里没有它，13 项对得上。不用改。
9. PLAN §5 写已知缺陷「24 条」，建表时是 36 条，现在是 39 条；KNOWN-ISSUES 第二节叫「还没修」，里面有两条写明「不是缺陷」。处置：本轮改。
10. AC-5「引擎崩溃后能自动恢复」与实测不一致：见 §2，等用户定口径。
