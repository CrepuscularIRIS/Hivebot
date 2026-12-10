# PLAN · p10-product-polish

> 长程 goal：goal-9405d918-bdf7-454a-9201-799ef69a2f36（上限 500 轮）。每轮开工先读 §6「现在做什么」和 work/LOG.md 最后 3 条；收尾更新这两处。需求原话见 BRIEF.md，完成标准原文见附录 A。

## 0. 基线对象（改任何一项都要单独留证；改了之后旧证据作废）

| 项 | 现值 |
|---|---|
| 基座 DS-Bot | 旧基线 0.3.8（AppImage sha256 16f83114624fade0e1e29f0d902d877938c7cbb9702441e0ada84d895cb7b6de）；新基线 0.4.7（2026-12-04 发布，AppImage 424,589,857 字节，sha256 9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0）。两份都存 ~/.cache/hivebot-demo/；M1 正在切换 |
| 内嵌 DSH | 0.3.8 里是 0.2.2-rc.1；0.4.7 里是 0.2.2-rc.5（cordis 4.1.0）。node v24.21.0、pnpm 11.7.0、yaml 2.9.1 两版相同 |
| 上游仓库 | Fei-Craft/DS-Bot（原 Fei2411/DS-Bot），Apache-2.0（2026-12-08 用 gh api 核实） |
| SuperAgent 依赖 | peerDependencies 全在 ^0.2.1-alpha.2 线（cordis 4.0.5-alpha.1） |
| AppImage 自带运行时 | node v24.21.0 / pnpm 11.7.0 |
| 模型网关 | 本机 OpenAI 兼容网关 http://127.0.0.1:4001/v1 + glm-5.3-flash（私有，不入库） |
| 实测机 | Linux：本机 Ubuntu 24.04.5 LTS x64（原装系统加 git，不预装我们自己的东西）；Windows：本机 QEMU/KVM 虚拟机（待建） |
| 仓库起点 | cbcb8dc2 |

## 1. 完成标准 → 可核查的验收项

每条都要有可重放的命令和退出码；截图只作辅助。

| 编号 | 验收项（通过的含义） | 怎么验 |
|---|---|---|
| AC-1 干净安装 | 从「空 home、还没下载 DS-Bot 安装包」起，到「主路径拿到结果」止，不超过 30 分钟；安装器每步打时间戳；key 由安装器或脚本写入，不靠人工 export | 空 home 实走脚本（M2 建），计时与各步耗时写进证据 |
| AC-2 主路径零回灌 | Chief 会话的持久化记录里，插件投进来的消息数 = 0（按消息 id 去重）；插件自己的库里，主会话每条 trigger 恰好 1 个判定且都是 ignore / watchOnly，工单 0、待投递 0。另：引擎重启后 Chief 最新一次请求实际用的系统提示仍是 DS-Bot 原生内容、原生工具在、没有 orchestrator_* 工具 | fresh-boot A6（会话 jsonl + 插件 sqlite 两头查）与 A7（读 system/message 与 request/header，不看界面）；旧版构建跑同一脚本 A6、A7 必红 |
| AC-3 插件看得见 | 界面上有三个锚点能做 DOM 加文本断言（候选：会话侧栏状态徽章、状态面板的 watch / eval / ticket 计数、权限提示文案）；改一次 /orchestrator/api/state，界面数值跟着变 | ego_verify 或 CDP 断言脚本（M2 查清客户端插槽在 DS-Bot 里能不能用之后定稿锚点） |
| AC-4 最小权限 | 插件不给任何会话设权限（主会话归 DS-Bot 和用户管，worker 跟 profile 默认）。运行时的沙箱模式与审批策略成对读，等于 profile 默认的这一对；旧版本留下的全权在升级后被收回。负向用例按变异做：把 permissionPresets.set 加回去，fresh-boot 的 A5 必须变红 | 读插件 /orchestrator/api/state 的实时值（活服务），不读配置文件，也不读界面文字 |
| AC-5 稳 | 主路径回归每次合并都跑且通过；20 个完整主路径单元（建 bot → 派活 → 落盘结果），跨至少 2 次会话段轮转和 1 次引擎重启，零退化；网关停、key 错、断网、基座版本不符四种故障各有界面反馈和恢复命令 | 回归脚本 + 故障注入脚本 |
| AC-6 卸载逐字节还原 | 空 home 首启 → 文件清单 A（路径 + sha256）→ 安装 → 操作 → 卸载 → 清单 B；A 等于 B（DS-Bot 自己的会话数据除外）；--purge-state 另测一条 | 清单比对脚本 |
| AC-7 Windows | 与 Linux 同一套安装、合并、卸载、回滚语义；虚拟机里干净安装实走留证 | 同 AC-1 的 Windows 版 |
| AC-8 演示 | 计时版演示脚本在全新 home 上连跑 3 遍，各自退出码 0，没有人工步骤（更新对话框要能禁用或由脚本关掉） | 演示脚本自带校验 |
| AC-9 文档 | 规格说明（含本表）、已知缺陷清单、测试与验收记录、演示脚本、AI 幻觉日志、更新说明齐备，版本号一致；来源标注可查（演示脚本每步标 [DS-Bot] 或 [Hivebot]，验收表有 source 列，README 有说明） | 文档清单逐项核对 |
| AC-10 独立复核 | 关键验收项至少一次由非执行者按脚本复跑并署名 | 独立子代理复跑记录 |

## 2. 里程碑与出口门

| 里程碑 | 做什么 | 出口门 |
|---|---|---|
| M0 清点定标（已完成 2026-12-08） | 实机走查（0.3.8）、基座差异评估；毛边清单和差异清单入库 | 两份清单已入库：evidence/product-audit-2026-12-08/REPORT.md、evidence/base-eval-2026-12-08/report.md |
| M1 基座更新与接口对齐 | DS-Bot 切到 0.4.7（安装器与插件实测原样可用，见 evidence/base-eval-2026-12-08/report.md）。清单（细目与状态见 §6）：①三个靠日志取端口的脚本改读 host-port.json——三个都已改完，单机起引擎走 scripts/engine-host.mjs；②版本文案、下载地址、首启弹窗说明——Linux 文档已改成 0.4.7，Windows 文档随 ③；③Windows 包换 0.4.7；④接口对齐矩阵逐项留结论；⑤三项与 dsh 版本强耦合的修复：AC-4 最小权限（已做）、AC-2 本地消息不回灌（已做，连同「重启后 Chief 被插件接管」一起修）、TEAM_TOOLS 派活的因果断言；⑥复核两个疑点（一条消息两个 PONG、worker 自称） | 新基线上 fresh-boot A1–A7、health-check 全过；对齐矩阵逐项有结论；三项断言全过。过不了就回退旧基线并写差异说明 |
| M2 Linux 主路径好用 | 安装一条命令（安装器自己生成骨架）、key 引导、预构建产物免联网构建、AC-3 可见性、清掉走查里的 P0 / P1 毛边；末尾做半天 Windows 预研（PowerShell 能否复现 Linux 的合并与卸载语义） | AC-1、AC-3 通过；主路径连跑 10 次零回灌 |
| M3 Linux 稳 | 可重放的主路径回归、四种故障注入、连续 20 单元、崩溃恢复、每轮健康趋势 | AC-5、AC-6 通过 |
| M4 Windows 适配 | 与 Linux 共用同一套语义；虚拟机实测 | AC-7 通过 |
| M5 拿得出手 | 演示脚本、演示数据、回滚；文档集；来源标注；独立预验收 | AC-8、AC-9、AC-10 通过 |
| M6 冻结与终验 | 冻结：不新增功能和文件；修回归必须重跑全套留证。对照全部验收项终验，打发布标签 | 全部验收项有当前基线上的证据 |

## 3. 每轮纪律

- 轮首读四样：本文件 §6、work/LOG.md 最后 3 条（重点看上次为什么没成）、git status 是否干净、本轮要跑的回归命令。
- 轮尾留五样：命令与退出码、证据文件与 sha256、基线四元组（AppImage sha256、内嵌 DSH 版本、pnpm 版本、系统与机器）、PR 链接、本文件与 LOG 的更新。
- 一轮只做一类结构性变更（基座版本、安装器语义、权限模型不同时动）；时间盒 90 分钟，超时就记下现状收尾。
- 停线（不再试，先弄清原因）：同一个根因假设被证伪两次；健康读数与实测矛盾（先改断言）；要换基线或动不可逆的操作；连续两轮没有新的证据；需要用户定范围或品味。
- 问用户只限：需求与范围、品味偏好、不可逆操作。
- 安全：起任何 DS-Bot 引擎前显式设 DSH_HOME。本会话 shell 继承的 DSH_HOME 指向真实数据目录，2026-12-08 出过一次事故（evidence/incident-2026-12-08-dsh-home-leak.md）。
- 变更走 PR：分支 → PR（写明验收项与证据）→ 独立审查 → 合并。

## 4. 证据与对外表述

- 证据放 work/p10-product-polish/evidence/，每条带基线四元组；基线一变，旧证据在 §0 标记作废。
- 对外只写「在某基线上实测……，证据在某处」，不写成能力承诺。
- 对外分发任何 DS-Bot 文件之前先核实它的许可证和 NOTICE；演示数据用合成 key，不含真实 key 和他人数据。
- README、验收表、演示口径逐项标来源：Chief、TEAM_TOOLS、界面主体是 DS-Bot 的；插件、安装器、Windows 包、健康检查是我们的。

## 5. 文档集（按软件工程模板自拟）

| 文档 | 位置 | 状态 |
|---|---|---|
| 规格说明（含验收项） | docs/product/SPEC.md，验收项以本文件 §1 为准 | 草稿（第 13 轮）：来源标注、功能与非功能需求、验收表摘录；AC-3 锚点等未定项列在 §10 |
| 已知缺陷清单 | docs/product/KNOWN-ISSUES.md | 草稿已建（第 6 轮 24 条，第 14 轮 39 条，第 16 轮 41 条，第 17 轮仍 41 条、K-040 转入已修，第 18 轮 43 条，第 19 轮 44 条，第 21 轮 45 条，第 23 轮 48 条：K-016、K-017 转已修，新增 K-047、K-048、K-049，第 24 轮 49 条：K-048 更新，新增 K-050（已修），第 25 轮 51 条：新增 K-051、K-052（0.4.9 的），第 26 轮 52 条：K-046 再修一份，新增 K-053（修了新写的那份判据，旧判据没改）；第 27 轮 52 条：K-049 转已修，新增 K-053（修了新写的那份判据，旧判据没改），第 29 轮返修后 55 条（按行数算；编号空过一处，最大编号是 K-056）：K-053 转已修，新增 K-054、K-055（归我们）、K-056（归 DS-Bot），第 29 轮合并后回测后 58 条（按行数算；编号空过一处，最大编号是 K-059）：新增 K-057（归 DS-Bot）、K-058、K-059（归我们）；第 32 轮 59 条（按行数算；最大编号是 K-060）：K-058、K-059 转已修，新增 K-060（当天就修了），随每轮更新） |
| 测试与验收记录 | docs/product/ACCEPTANCE.md（验收表：编号、命令、结果、证据、source、复跑人） | 草稿（第 13 轮建立，随每轮更新；第 18 轮核对过总数，第 20 轮更新）：十项里 4 项通过（AC-2、AC-4、AC-6、AC-8）、4 项部分通过（AC-1、AC-5、AC-7、AC-9），AC-3 未通过（没做），AC-10 未做；复跑人全是执行者本人（AC-10 未做） |
| 演示脚本（计时 + 回滚） | docs/product/DEMO-SCRIPT.md，配套脚本放 scripts/demo/ | 草稿（第 20 轮）：同一串步骤 S1 到 S8 的人工版和自动版、演示数据 A/B/C、回滚三层、出问题时怎么说、已知缺陷的说法或绕法，每一步标 [DS-Bot] 或 [Hivebot]；配套的 `scripts/demo/demo-run.sh` 在全新 home 上连跑 3 遍通过（AC-8，证据 `evidence/m5-demo-2026-12-09/`） |
| AI 幻觉日志 | docs/product/AI-HALLUCINATION-LOG.md（取材 work/LOG.md 的踩坑记录和两轮审查） | 草稿（第 13、14 轮）：21 条、五类，每条带出处；由犯错的同一个 AI 自行整理，不是独立审计 |
| 更新说明 | docs-public/RELEASE-NOTES.md | 已有，持续更新 |

## 6. 现在做什么

- [x] M0：实机走查（0.3.8）报告入库 evidence/product-audit-2026-12-08/REPORT.md。仍然有效的发现：F04 权限显示与实际不符、F03 装好了但进程没带 key 时零提示、F07 插件页描述写错了用途、F08 插件在主路径里零存在感（没出卡片，ticket 为 0）、F09 浏览器模式没文档。F01 更新框：换到 0.4.7 时没有，但上游 2026-12-08 发布 0.4.8 后同样每次启动都弹（KNOWN-ISSUES K-026）。
- [x] M0：基座差异评估入库 evidence/base-eval-2026-12-08/report.md，新基线定为 DS-Bot 0.4.7。
- [x] M1：health-check.sh 端口改读 host-port.json（0.4.7 上 7 项回归通过，日志 evidence/m1-health-check-2026-12-08.txt）。
- [x] M1：fresh-boot.sh 适配 0.4.x。新增 scripts/engine-host.mjs（按桌面壳的方式拉 host.mjs，带 token 的地址经 IPC 写进 <试验目录>/engine.url）和 scripts/lib/headless-engine.sh；0.4.7 上 exit 0（77 秒，A2 到 A4 全过）。证据 evidence/m1-headless-engine-2026-12-08/。
- [x] M1：verify-overlay-linux.sh 改用同一套库；0.4.7 上 exit 0（86 秒，W3 OK）。第 5 轮重写为 pwsh 等价验证（W0 到 W9，pass=81），见下面「Windows 包换 0.4.7」一项。
- [ ] M1 出口：独立审查没做成，本会话里也做不成了。第 4 轮三次没拿到结果（经过见 work/LOG.md 第 4 轮）；第 5 轮 Windows 包合入后再试，通道直接拒绝（final-review-already-attempted——把第 4 轮那次超时的调用算作已用过）。这个会话的审查台账上还挂着上一目标遗留的 12 条「未核实」（completionClaimAllowed=false）。出路：换一个新会话再派审查（范围缩到一次能审完的量），或由用户侧安排人复核。在此之前所有批次都如实标「未经独立审查」。
- [ ] M6 冻结前：审查台账里上一目标遗留的 C27–C37（锁回收代际复核、本地来源守卫、masterId 跟随主 bot 身份、换段补记、A3 成因拆分等，状态 unverified）逐条补证据或复审关闭；它们来自更早的会话，不是本批次的发现。
- [x] M3：先装后首启时插件最长 60 秒绑不到 Chief（第 6 轮修）。真实成因不是「靠巡检收敛」：README 的流程本来就是 Chief 出现后 0.3 秒绑上；问题是「没启动过就装」时 bot/ 目录晚于插件初始化出现，监听装不上只能等 60 秒巡检（实测 57.8 秒）。改成装不上时短间隔重试；health-check 的读数最多等 10 秒、按 Chief 当前会话段比（换段后不再误报）。回归 A2.5 加 10 秒上限并按「先装后首启」的时序跑，旧实现必红。证据 evidence/m3-startup-convergence-2026-12-08/README.md。
- [x] M1：版本文案、下载地址、首启弹窗说明改成 0.4.7（根 README、docs-public/README.md、docs-public/RELEASE-NOTES.md 新增 2026-12-08 一节、安装教程：首启隐私框、第 4 步首屏文案按截图 03a 核对、新增「升级 DS-Bot」一条）。下载地址与 sha256 用 gh api 对过 release 资产；Windows 文档等换包那一轮一起改，根 README 先标明增强包仍按 0.3.8 制作。
- [x] M1：AC-4 最小权限。插件不再给会话设权限；旧版本留下的全权在升级后收回；/orchestrator/api/state 给出成对的实时权限；fresh-boot A5 与变异 1（加回旧代码必红）通过；旧 home 升级实测通过。证据 evidence/m1-permissions-2026-12-08/。
- [x] M1：AC-2 本地消息不回灌 + Chief 首启装饰 → 实际改成了「Chief 会话归 DS-Bot 和用户管，插件只监听」。判定实验（读会话文件里的 system/message 与 request/header）发现：首启的 Chief 系统提示 19.8K 字、51 个工具，都是 DS-Bot 原生的；引擎一重启，插件把 Chief 当成自己的 orchestrator 装饰——系统提示换成 41.9K 字的插件提示（Chief / Main Bot / Bot team 出现 0 次）、tools.restrict 收走 bash / write / edit / web_search / schedule_* 等 16 个、挂上 14 个 orchestrator_*；首条人类消息还会让插件往 Chief 会话投一张 candidate 卡。所以「首启也带上装饰」是错的方向。改动：sessions.ts 的主会话只在「归插件管」（钉了 masterSessionId，或就是插件自建的兜底会话）时才装饰；被监听的 Chief 不换提示、不收工具、不种模型、不改预设、不建会话（ensure 只收回旧版本留下的全权）。policy.ts 的 gate 多一个「被监听的主会话」判断：本地消息只记账（ignore / watchOnly），不评估、不开工单、不投卡，与 eval.mode 无关。独立部署的行为不变（103 条旧单测全过）。新增 tests/b-chief-native.spec.ts 10 条。fresh-boot 新增 A6（会话文件 + 插件库两头查）与 A7（重启后读 Chief 实际用的系统提示和工具清单），A5 同时断言没装饰；DS-Bot 0.4.7 上 exit 0（104 秒）。变异：旧版构建 a6e2ed46 跑同一脚本 → A6 FAIL（投了 1 张卡）、A7 FAIL（重启后被接管），exit 1。旧 home 升级实测：两个曾被接管的 home 装新版、重启后 Chief 回到原生（19.8K 字、51 个工具）；升级前卡住的 explicit 评估在下一次运行超时后并入一条 watchOnly 判定，不再投卡。证据 evidence/m1-chief-native-2026-12-08/。方案顾问意见只收到前半段（输出被截断，原文存在证据目录）：主会话默认 0 个插件工具、0 段插件提示、不做 tools.restrict；「只记账」放来源级开关；断言要用库级计数和等值比较而不是关键词。已采纳前三条的精神（没有加开关，因为在 DS-Bot 里不存在「替 Chief 开工单」的合理默认）；断言用库级计数 + 关键词（等值哈希没做：原生提示里有随团队变化的动态内容）。
- [ ] M2（要用户拍板）：SuperAgent 在 DS-Bot 里的可见价值。**第 28 轮已做选项 A 的最小版**：按 DS-Bot 0.4.7 自己的约定（`dsBot.ui`）加了侧栏「SuperAgent 记账」+ 只读面板（24 小时内记下的条数、最近记下的），界面判据 `scripts/plugin-visibility-check.sh` 通过、fresh-boot 的 A10 守着声明。之前为 0 的原因：0.4.7 的窗口不加载 DSH Web 前端插件，我们给 DSH Web 写的面板整块没被加载过。**还没定的**：B 给 Chief 一小组兜底工具（route / read / reply），默认关、由用户打开；C 两者都要。
- [x] M3：升级或崩溃后，上一进程留下的进行中评估此前要等 120 秒截止时间才重判（第 6 轮修）。评估在内存里，重启后没人会给它结论，所以插件启动时直接重排。实测旧版 a6e2ed46 留下的评估：44 毫秒重判完；去掉这项改动的构建 105.9 秒。同目录证据。
- [x] M3：崩溃恢复这条路径实测清楚并写成判据（第 8 轮）：引擎被 SIGKILL 后启动窗口给失败页（The local engine stopped… Try again）；点 Try again 约 2 秒引擎重新起来（实测 1.9 秒），被打断的委派进「暂停的委派」（reason interrupted_tools），不点 Continue 不续跑；点 Continue 后 worker 接着做完并汇报（16 到 76 秒后结果落盘）；插件的绑定、权限、预设读数全对；`/new-part` 忙时被拒、空闲可用。见 evidence/m3-crash-recovery-2026-12-08/README.md。
- [x] M1（P1）：重跑安装器不更新已经装着的插件文件。pnpm 把 file: 依赖当成已满足、不重新拷贝；现在包文件由安装器整体换入并核对摘要，装好的文件被删改过也会重装，换目录被打断时放回旧目录。fresh-boot 新增 A1.6（旧安装器必红）；pnpm add 途中 Ctrl-C 实测旧包原样。安装器结尾先讲 DSH_LITELLM_API_KEY（走查 N03）。证据 evidence/m1-installer-upgrade-2026-12-08/。
- [x] M1：Windows 包换 0.4.7，并对齐语义。包里是 0.4.7 的官方安装器（sha256 d07bc293…）；install.ps1 重写：配置只并入安装器管的三项（与 Linux 同一个 patch-merge.mjs）、第一次接入时备份、运行中拒绝、插件目录先备好再换入、DS-Bot 没启动过时按 0.4.7 骨架逐字预建 profile（旧脚本写的是 0.3.8 的清单）；新增 uninstall.ps1（只摘安装器的、没改过配置时逐字节还原、-PurgeState / -PurgeKey）；patch-merge.mjs 新增 bundle-add / bundle-remove、标记行措辞改成安装器无关。验证：verify-overlay-linux.sh 在 Linux 上用 pwsh 跑包里的真脚本，pass=81 fail=0（含 DS-Bot 0.4.7 引擎首启激活、撤销后 404）；fresh-boot exit 0（98 秒）；pytest 52、fixtures 通过。证据 evidence/m1-win-package-2026-12-08/。
- [ ] M4：Windows 虚拟机里实测 0.4.7 增强包——setup.bat 一键全流程、注册表找安装目录、DS Bot.exe 以 Node 模式跑合并脚本（Windows 上没有独立的 node.exe）、Windows PowerShell 5.1 下的实际行为（等价测试用的是 7.4.6）、host-port.json 的位置、Chief 选模型开场、卸载还原。
- [x] M1：在 0.4.7 上重做一次实机走查。报告 evidence/product-audit-047-2026-12-08/REPORT.md（发现 N01 到 N12、给 README 用的事实、F01 到 F12 复核）。
- [ ] M2：走查发现逐条处置。N01 群里同时 @ 两个 bot 实际串行（先确认是不是上游可配置的）；N03 已做（安装器结尾先讲 DSH_LITELLM_API_KEY，当前终端没有这个变量时多一行提示）；N04 第 7 轮已做（插件启动时滤掉预设登记处列表里的两个内部预设；界面实测脚本 evidence/m2-ui-footprint-2026-12-08/，旧构建必红）；N05 是上游下拉自身的排版问题（Minimal mode 的说明文字也挤），与插件无关；N06 Chief 建 bot 要 85 秒；N11 第 7 轮已做（只数监听选中端口的进程）；N10 描述已改，「没有版本号」是上游列表的样式，所有插件都不显示；N12 Models 页扫的是真实机器的 PATH。
- [ ] M1：上游在 2026-12-08 发布了 DS-Bot 0.4.8（v0.4.8，19:19Z；更新框文案：统一的模型与本地 CLI Agent 切换器、配额探测）。按「用户可见收益对比升级成本」决定跟不跟；换基座单独一轮、可回退。换之前 0.4.7 每次启动都会弹更新框（演示脚本和走查脚本先点 Not now）。第 21 轮补：上游 2026-12-09 03:15Z 又发了 0.4.9（0.4.8 的紧急修复：去掉重启后挡住聊天区的暂停卡片，重启后给 Bot 发消息会自动恢复）。预评（只读，`evidence/m8-upstream-049-2026-12-09/`）：内嵌的 DSH 与全部 dsh-* 包和 0.4.7 相同；安装器门槛对 0.4.9 生效（退出码 2）；带 `--allow-unverified` 的首启回归在 0.4.9 上 `RESULT: PASS`。升不升要你定；升了之后崩溃恢复判据 C3 的口径要重写（暂停卡片没了）。第 25 轮评估了 0.4.9（只读，`evidence/m11-upstream-049-eval-2026-12-09/`）：首启回归 PASS；崩溃恢复一遍 PASS（自己续跑）、一遍 FAIL（暂停的委派界面上没有卡片，Chief 也不能原地续做，K-051）；主路径判据两次停在建成员（K-052：0.4.9 改完资料不再当场显示「Profile updated」）。**不建议现在升**，等用户定。第 25 轮评估了 0.4.9（只读，`evidence/m11-upstream-049-eval-2026-12-09/`）：首启回归 PASS；崩溃恢复一遍 PASS（自己续跑）、一遍 FAIL（暂停的委派界面上没有卡片，Chief 也不能原地续做，K-051）；主路径判据两次停在建成员（K-052：0.4.9 改完资料不再当场显示「Profile updated」）。**不建议现在升**，等用户定。
- [ ] M3：`fresh-boot.sh` 的 A4-worker 偶发 FAIL（2026-12-08 约 12 次里 1 次：marker 文件在，但会话记录里认不出是谁写的）。查清是判据漏认某种写入方式，还是时序；查清之前回归里看到 A4-worker FAIL 先重跑一次留现场。 **第 13、14 轮进展：没复现（0.4.7 上连跑 12 次全过，worker 每次都用 `write` 写）；回归加了现场保留和逐会话诊断（K-037），再出现时能直接定位；K-019 降为低频、未复现，不关闭。证据 evidence/m3-a4-flake-2026-12-08/。**
- [x] M3：图形界面里的 Paused delegation 卡片就是上面这条路径的正常结果（设计如此，记为 K-029）；恢复两步（Try again → Continue）写进安装器 README 第 7 步。
- [x] M3（AC-5 四种故障）：网关停、key 错、断网在 0.4.7 图形界面上实测并做成可重放判据（`evidence/m3-fault-injection-2026-12-08/scripts/fault-injection-check.sh`，断网用 `F3=1` 打开；最终一次 13 项通过）；基座版本不符实测一次（0.4.7 装好的目录用 0.3.8 引擎起，健康检查全绿）。新增 `scripts/model-check.sh` 一条命令分清原因，教程第 8 步。第 9 轮。
- [x] M3（AC-5 其余）：无界面引擎上连跑 20 个主路径单元（中间 1 次正常退出、2 次崩溃、3 次轮转）全部通过；正常退出后 worker 自己续跑、不要人点，崩溃后出暂停的委派要点 Continue；两种都是从头重做。判据 `evidence/m3-soak-20-2026-12-08/scripts/soak-20.sh`，最终一次 632 秒。顺带记下 K-033（重做一遍）、K-034（/new-part 刚空下来会被拒，等 10 秒）。
- [x] M1：安装器的版本门槛（K-032，第 11 轮）。动手之前先读 DS-Bot 的版本；不在验证过的清单（`verified-versions.txt`：0.3.8、0.4.7）里就拒绝、什么都不动，放行开关 `--allow-unverified` / `-AllowUnverified`；「装的时候是哪个版本」记进 profile 的 `.hivebot-install.json`；health-check 第一行 `[0/5 版本]` 发现运行中的版本和它不一样就提醒；Windows 包同一套语义（W6b、W6c）。端到端判据 12 步全过（含 0.3.8 引擎跑 0.4.7 目录的真跨版本对照、旧安装器不打招呼照装的对照）。证据 evidence/m1-version-gate-2026-12-08/。
- [x] M3：AC-6 卸载逐字节还原——判据建好并跑通（第 16 轮）。安装器管的位置（`profiles/ds-bot`）A = B；查出并修掉 `package.json` 差一个空对象（pnpm remove 删掉空的 `dependencies` 键，K-041：第一次接入时备份原件、撤销时放回）。保留意见：撤销后 `.ds-bot` 里仍留着插件自建会话的文件（K-040，未修，不阻塞）。证据 evidence/m6-uninstall-restore-2026-12-09/。第 17 轮：K-040 修掉——插件不再在 Chief 出现前自建兜底会话，撤销后整个 `.ds-bot` 与接入前逐字节相同（12 = 12），保留意见解除；`fresh-boot.sh` 加 A9。
- [ ] M2：AC-1 干净安装——安装段（第 18 轮）和主路径段（第 19 轮：建成员 → 建群 → 提及 Chief 派活 → 拿到结果，判据 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh`，三次 PASS，启动到拿到结果 68 秒两遍、141 秒一遍；教程加了第 5b 节「界面怎么走」）都照文档走通了。安装加主路径加下载约 6 分半到 7 分半。还差：真新装的系统和带托盘的真实桌面；**真新手照文档走**（现在是作者自测）；独立复跑（AC-10）。K-043（Linux 没有发行包、clone 0.5 GB）要你拍板
- [x] AC-8 演示（第 20 轮）。`scripts/demo/demo-run.sh` 在全新 home 上连跑 3 遍：RESULT: PASS × 3 on DS-Bot 0.4.7（repo 62ac381），退出码 0，每遍 132 到 147 秒。三处保留意见见 ACCEPTANCE §2（没有独立复跑；自动版在 Xvfb 里跑，真桌面上的人工演练没做；仓库只 clone 一次，「首次安装含构建」只走了第 1 遍）。人工版怎么点、怎么说写在 `docs/product/DEMO-SCRIPT.md`。
- [ ] M2（要你拍板）：断网时多久判超时（K-031）。上游默认 5 分钟；可以把我们模型路由的 `streamIdleTimeoutMs` 调到 2 到 3 分钟，代价是慢加载或长静默的回答会被打断重发。默认不动。

## 附录 A：goal objective 全文（2026-12-08 第 2 版）

> 把 Hivebot（第三方开源基座 DS-Bot + 自研 SuperAgent 插件 + 安装器）当作一个完整项目，分轮打磨到用户说的「好用、稳、拿得出手」，并按软件工程标准交齐文档。用户原话（2026-12-08）：
> - 「问题就是围绕我们好用、稳、拿得出手的目标去打磨……估计是一个非常需要长时间打磨的。我们会考虑安装到Windows做适配。主要一整个完整的项目……现在是直接复用……模板都按照软件工程学的角度去处理即可。」
> - 同日追加：「先在Linux上面跑通过吧. 然后剩下的就以一个产品级别的去交付即可. ……可以把整个基座全部更新一下, 包括DS Bot和DSH SuperAgent等等一系列的行为.」
> - 同日更早：「打磨到一个产品的级别……我们会作为一个合理的产品直接去呈现就更好了。」
>
> 顺序：先把 Linux 上的「好用、稳」做到达标，再做其余（Windows、演示）；文档与演示材料可随 Linux 阶段并行起草。
>
> 完成标准（每条都要有可复核的证据，放在 work/p10-product-polish/ 下；DS-Bot 版本、内嵌 DSH 版本、模型网关、操作系统、机器型号这几项基线写死在 PLAN 里，换基线要单独留证）：
> 1. 好用：没用过这个项目的人，只照 README，在一台干净的 Linux x64 机器和一台 Windows 机器上各 30 分钟内装好（DS-Bot 安装包由使用者自己从上游获取），不需要我们在旁边；再独立走完主路径：启动 → 模型就绪 → Chief 开场 → 建 bot → 群聊派活 → 拿到结果。主路径上没有回灌卡片、重复消息、误导性报错，不需要手改配置文件；我们插件做的事在界面上看得见，观感与 DS-Bot 原生界面一致。
> 2. 稳：主路径有可重放的自动回归，每次合并都跑且通过；Linux 与 Windows 各有一份干净环境安装实走的证据；重启、引擎崩溃后能自动恢复；连续 20 轮主路径不卡死、不丢状态；默认最小权限、审批保留，不把 Chief 会话放宽成 danger-full-access；网关停、key 错、断网、基座版本不符四种故障各有可复现的界面反馈和恢复办法；安装、升级失败可安全重试，卸载后回到接入前的状态。
> 3. 拿得出手：计时版演示脚本、演示数据、回滚步骤齐备，照脚本连续跑 3 遍不需要人工干预；文档齐全且版本号一致：规格说明（含验收标准）、已知缺陷清单、测试与验收记录、演示脚本、AI 幻觉日志、更新说明；README、验收表、演示口径逐项标明来源——Chief、TEAM_TOOLS、界面主体是 DS-Bot 的，插件、安装器、Windows 包、健康检查是我们的。
>
> 范围与纪律：整个基座更新到上游当时的最新稳定版——DS Bot、它内嵌的 DSH、SuperAgent 的依赖与随之而来的一系列行为一起更新，更新后的版本作为新基线写进 PLAN，之后按「用户可见收益对比升级成本」跟进上游；换基座单独一轮、可回退，冻结期不做。实现以复用为先，不重做基座已有的功能；Windows 与 Linux 用同一套安装、合并、卸载、回滚语义；对外分发任何基座文件前先核实其许可证；全程用 PR 留下变更和审查记录；每轮收尾留下可复现证据（健康读数、空 home 回归结果、截图）并记进 work/LOG.md。行为有歧义时先按原版或上游查证再定；只有需求与范围、品味偏好、不可逆操作才问用户。

## 附录 B：方案顾问意见（2026-12-08，原文 evidence/advisor-plan-review-2026-12-08.json）

- 采纳：M1 不压成一轮，三项与 dsh 版本强耦合的修复并入 M1 出口门；验收项全部落成可执行断言（含负向用例）；界面判据用 DOM 加文本断言；证据带基线四元组；轮首轮尾纪律与停线条件；Windows 预研提前到 M2 末尾；关键验收项由非执行者复跑；演示里的人工步骤（更新框）要消除。
- 改写后采纳：「镜像预置 node / pnpm / FUSE 视为不合格」改写为「实测机是原装系统加 git，不预装我们自己的东西」（AppImage 解包运行本就不需要 FUSE）。
- 暂不定稿：界面三个锚点，等 M2 查清客户端插槽在 DS-Bot 里能不能用再定。
- [x] M3：Bot 在等后台任务时界面上像不像卡住（第 12 轮复核，第 10 轮顺带发现）。不像卡住：worker 等后台任务时侧栏那一行写「On it…」，它的会话页有带计时的状态行和停止键；Chief 派完活自己的页面是空闲的样子，留有委派标记和说明；活干完侧栏换回原样。状态接口的 `activity` 两种读数都见过（图形界面里是 working、无界面引擎上是空闲），不能当判据（记为 K-036）。判据 `evidence/m2-idle-look-2026-12-08/scripts/idle-look-check.sh` 在 0.4.7 图形界面上三次通过，留证 run14 带等待中的截图。判据脚本前 11 次运行都因为自己的毛病没成，原因记在该目录 README 里。
- [x] M5：演示脚本里不要在 worker 干活途中退出应用（K-033：恢复后从头重做）。第 20 轮：自动版等结果落盘、群安静之后才退出（主路径判据的 settle 一步），撤销和再次启动都在那之后；人工版在 DEMO-SCRIPT 第 4 节 S6 写成「别做的事」。
- [x] K-046（第 21 轮）：判据脚本前提不成立时可能退出码 0。独立调查（只读源码）指出 4 处，实测确认 2 处（`main-path-walk.sh` 缺 key、多一个参数）；新增共用判定库 `scripts/lib/verdict.sh`，三份判据脚本已接入，负向矩阵前后对照留证（`evidence/m7-verdict-2026-12-09/`）。`version-gate-check.sh` 带着空路径继续跑的问题先加了守卫。没有独立审查。
- [x] K-046（第 26 轮，再修一份）：故障注入判据接到判定库——`scripts/fault-injection.sh`，参数 / 工具 / key 逐项校验，空的隔离 home 也能跑（桌面壳自己首启 → 装插件 → 选模型），带断网整遍 13 项通过；`work/p10-product-polish/evidence/m12-fault-injection-verdict-2026-12-09/`。
- [ ] K-046 余下：把另外六份判据脚本（`idle-look`、`uninstall-restore`、`version-gate`、`ac1-walk`、20 单元、`a4-flake-hunt`）和 `fresh-boot.sh` 接入判定库（要你拍板）。
- [x] K-049（第 27 轮）：`scripts/stored-key-walk.sh` 从全新的 home 走通「在 DS-Bot 设置里粘 key」这条路；只在 0.4.7 上跑过，0.4.9 上没走。
- [x] K-053（第 29 轮）：等 DS-Bot 团队窗口的写法收成 `scripts/lib/wait-window.sh`，只认真正的团队窗口页；起图形界面的四份 `gui-up.sh`、干净安装实走和演示脚本都改用它，54 条测试守着；合并后经只读审查（12 条意见）、整改复查（11 条）和验收（12 步重跑）返修两轮，验收复验（通过，另提 9 条小问题）后再修一轮，返修后按入库的验收清单（`m15-wait-window-2026-12-09/scripts/accept.sh`，最后在 f5b9ed27 上）重跑全部通过；第二次验收复验通过（另提 6 条不阻塞的小问题，已处理）。只在 0.4.7、Ubuntu、Xvfb 上跑过。
- [ ] K-054（第 29 轮）：`fresh-boot.sh` 收尾前等 worker 空闲；在那之前，跑要求 worker 空闲的判据之前先安顿 home（`settle-home.sh`）。
- [ ] K-055（第 29 轮）：清掉 `scripts/` 和 p10 各证据目录里剩下的 20 行写死的开发机路径（其中 `scripts/bot-reap:20` 是有意的白名单，不用改）。
- [ ] K-056（第 29 轮）：归 DS-Bot 的行为（连续被打断两次后停下等人确认），演示和验收时要说明。
- [ ] K-057（第 29 轮合并后回测）：归 DS-Bot 的行为（派活的消息紧跟在记忆更新通知后面时，Chief 偶尔不执行），验收时要说明；要不要在我们这边绕，等用户定。第 32 轮的只读调查查清了机制（`work/p10-product-polish/evidence/m18-k057-research-2026-12-10`）：通知是记忆模块经 `agent/pre-step` 钩子排在用户消息前面的 user 角色消息，来源几乎都是记忆复盘，攒着等下一轮（「等一等再发」没有用）；报告列了七种办法。
- [x] K-058（第 29 轮合并后回测登记；第 32 轮修，PR #61）：清的那一下收成 `scripts/lib/xvfb.sh`，五处调用方（不止安顿脚本）都接上；清单结尾多数一个 Xvfb。10 条测试守着。
- [x] K-059（第 29 轮合并后回测登记；第 32 轮修，PR #61）：`accept.sh` 的 `step()` 按字符截。
- [x] K-060（第 32 轮重跑清单时查出，当天修，PR #61）：故障注入判据的对照一步先等整个 home 安静（探针 `wait-quiet`），不再把 worker 的回报那一轮当成回答。
- [x] K-048（第 24 轮，修了一部分）：装了 FUSE 的机器照一键开始走原本会在第 ③ 步失败——第 ① 步首启后退出时 DS-Bot 的自动更新已经把 AppImage 换成 0.4.9。现在一条命令可以在第一次启动之前关掉它（`scripts/dsbot-provision/auto-update.sh status|off|on`），`--appimage` 指的文件被换掉时安装器说清原因并给两条出路；真机 13 项全过，`work/p10-product-polish/evidence/m10-auto-update-trap-2026-12-09/`。
- [ ] K-048 余下：安装器要不要默认替用户关掉自动更新（要你拍板）；真 FUSE 的机器上没有实测（现在用的是 `APPIMAGE_EXTRACT_AND_RUN=1` 模拟）。
- [x] M1：回归只认基线版本（第 11 轮顺带修，K-035）。`fresh-boot.sh` 第一行写明「base: DS-Bot x.y.z」，试验目录里不是 `verified-versions.txt` 的最后一个版本就直接判失败，最后一行 `RESULT: … on DS-Bot …`。起因：第 7 到 10 轮的合并后回测跑在默认试验目录的 0.3.8 引擎上、被标成 0.4.7；六份证据已改名 `-038.txt` 并更正。main=e6fb0872 在 0.4.7 上的 fresh-boot 完整通过（evidence/m1-version-gate-2026-12-08/fresh-boot-post-merge-047.txt）。
