# 测试与验收记录（ACCEPTANCE）

2026-12-28 · [Windows Native 17 项跟踪](../../work/p10-product-polish/windows-native/GOAL.md)分开记录桌面预览、真实操控、语音与迁移项目。

[Windows Native 独立试用](../../work/p10-product-polish/windows-native/README.md) · 安装、三栏导航、动态列表与工作区入口由 Hivebot 适配，官方 Host、会话、Windows 电脑控制及权限来自 DS Bot。真实团队、五模型和接管需在目标机单独签收。

[Local 4 两项 P0 复核](../../work/p10-product-polish/local4-p0/README.md) · [剩余验收与后续计划](../../work/p10-product-polish/TODO.md)。独立验收人尚未签收 Windows 整机安装、原生控制和实际账单。

[Local 4 主线交接](../../work/p10-product-polish/local-4/README.md) · DS-Bot 提供会话、角色和原生工具。Hivebot 提供导航、安装器和自检。Linux 隔离桌面实测聊天、动态、电脑、窄窗口底栏与 Hive Desk 画面，模拟 WSL 验证升级回退。Windows 真机与外组签收待验。

[按住说话](../../work/p10-product-polish/dictation/README.md) · DS-Bot 提供录音条与语音服务，Hivebot 增加面板开关、手势和过期请求保护。空 HOME 验证短按提示、长按缺少语音模型、无设备请求、重启和关闭。实际采音、识别质量、撤销系统授权与 Windows 交互待验。

[指点提问](../../work/p10-product-polish/live-settings/README.md) · DS-Bot 提供设置、草稿和权限，Hivebot 负责独立桌面、标注和窗口内快捷键。Linux 双桌面实测取消、接管退出、附件、重启和关闭。系统全局操作、实时语音、Windows 和独立验收仍待核。
[空间邮件](../../work/p10-product-polish/team-mail/README.md) · DS-Bot 提供设置与控件，Hivebot 管理草稿与发送核对，Rakazo 负责账号和邮件。Linux 桌面走完标签、显式已读、独立草稿与修改后提交，模拟器收一封。上游应用角色 6/6。真实投递、Windows、移动端与独立验收待核。

[发送反馈](../../work/p10-product-polish/team-feedback/README.md) · DS-Bot 提供设置与选择器，Hivebot 增加审阅、防重复和错误提示。Rakazo 处理限流与入库。Linux 隔离桌面和本机临时数据库核实一次提交，另验服务端 429 和只读副本，403 及丢包用模拟传输。托管、Windows、移动端和独立验收待核。

[侧边对话](../../work/p10-product-polish/side-chat/README.md) · DS-Bot 提供侧栏、模型问答和草稿。Hivebot 绑定原消息、核对来源并防止重复创建。Linux 桌面回环验证追问、工具拒绝、面板重开、延迟响应、重启和组聊隔离。远端及真实 Windows 待测。

[本机链接](../../work/p10-product-polish/deep-links/README.md) · DS-Bot 提供聊天、右键菜单、设置与弹窗。Hivebot 增加链接解析、空间确认和独立启动入口。Linux 隔离桌面已复现冷启动、单窗口、归档拦截和跨空间草稿恢复。Windows WSLg、外部链接与独立验收待测。

[组织推荐](../../work/p10-product-polish/team-referral/README.md) · DS-Bot 提供设置与空间选择。Hivebot 负责同源核对、复制与提交确认。推荐归属和奖励由 Rakazo 判定。Linux 临时账号及模拟结算有局部证据，真实支付、跨设备、Windows 与签收仍待核。

[AI 数据共享](../../work/p10-product-polish/team-consent/README.md) · DS-Bot 提供设置和空间选择控件。Hivebot 展示接收方并复核授权。Rakazo 记录决定、判定语音权限。临时服务与 Linux 桌面有局部证据，外部投递、Windows 和独立验收待核。

[服务端账号](../../work/p10-product-polish/team-account/README.md) · DS-Bot 提供设置和保存窗口，Hivebot 负责确认与本地 ZIP 校验，Rakazo 服务处理账号。临时 PostgreSQL 与两次 Linux 桌面实走 31 次原生点击，取消、改名、改密、退出其他会话、导出、删除合成账号及保留另一个账号通过。通行密钥使用合成记录，Windows、实际设备注册与独立签字待核。

[团队账号](../../work/p10-product-polish/team-auth/README.md) · DS-Bot 设置页，Hivebot 提供表单和提交前核对，Rakazo 处理账号和验证。Linux 三次空环境桌面验证了开放注册、重复注册和验证后登录。过期、重用和旧会话失效通过服务端接口验证。真实邮箱、浏览器页面、Windows 和独立签字待验。

[服务端模板](../../work/p10-product-polish/template-share/README.md) · DS-Bot 提供设置页，Hivebot 负责预览与二次确认，Rakazo 服务负责账号和数据。Linux 临时 PostgreSQL 原版 11 例、新增 2 例通过。三账号实走提交、批准、创建和撤回。创建副本保留一条暂停任务。Windows、跨端同步、外部部署和独立签字待核。

[Computer Use 连续操作保护](../../work/p10-product-polish/visual-loop/README.md) · DS-Bot 提供控制和审批，DSH 执行并提供已授权画面，Hivebot 判断重复与显示原因。隔离 Linux 的真实驱动分别拦下第 4 次相同点击和聚焦，换目标后各导出 1 份。脚本模型与审批，缺帧、其他平台及真实模型待核。

[组织共享登录与审计](../../work/p10-product-polish/organization-vault/README.md) · DS-Bot 提供设置和文件选择器，Hivebot 核对组织、角色、来源、授权及导出目标，Rakazo 服务管理会话和审计。Linux 联测 29/29，包含原版路由、临时空组织删除、真实 Chrome 加合成表单、分页隔离与取消导出。身份为替身。Docker、外部站点、真实 Bot 消费会话、Windows 实机和外组签字待验。

[组织管理](../../work/p10-product-polish/organization/README.md) · DS-Bot 提供窗口和控件。Hivebot 负责复核、权限和绑定所选组织，Rakazo 服务执行写入。Linux 原版路由与 PostgreSQL 28/28，含双账号桌面操作。中文 Computer Use 测回环服务。另测角色筛选、管理员用量、连接撤销和安装时设置模块缺失。真实登录、收件、计费、Windows 实机和独立签收待核。

[团队空间](../../work/p10-product-polish/team-members/README.md) · DS-Bot 提供窗口、弹窗和选择器，Hivebot 接入成员操作，Rakazo 服务执行权限校验。Linux 实测登录替身、原版 oRPC 和 PostgreSQL。27 项测试通过，含移除后旧链接失效。Windows 真机、托管登录和外组签收待核。

[网关诊断信息](../../work/p10-product-polish/gateway-privacy/README.md)覆盖未连接 Hive Desk 的聊天窗口、复制内容和群聊组件。该组 CI 用例只测聊天窗口。

[网关提示和恢复](../../work/p10-product-polish/gateway-status/README.md)在 Linux 隔离环境中复测六个场景，含中文 504、网关停服、断网和 401。Windows 仍需实机复验。

AC-5 · [启动与图形恢复](../../work/p10-product-polish/desktop-recovery/README.md)已覆盖 Linux 的最小化后重开、GPU 连续退出、致命异常后一次自动恢复及草稿保留。运行中拒绝升级、回滚与密钥变更。Windows WSLg 仍待实机复测。

[课堂验收表](../../work/p10-product-polish/classroom/mvp1-acceptance.md)供另一组填写第 6 节，当前尚未签收。

[Windows Git 换行预检](../../work/p10-product-polish/windows-local/TEST.md)保留双击入口的 CRLF，复查 Bash 脚本和证据的原始字节。Linux 模拟检出通过，真机待验。

share-in · [本地分享](../../work/p10-product-polish/share-in/README.md)使用 DS-Bot 原生草稿和附件，Hivebot 实现扩展、预览与目标选择。Linux 私有显示上核对导入、撤销、拒绝异常包、会话隔离和重启。模型为回环服务，Windows、移动端和独立验收待做。

上游新增接口 · [团队工作台和回复链](../../work/p10-product-polish/team-board/README.md) 在 Linux 实测五类卡片、成员过滤、跨页及退出。使用模拟团队服务，真实账号、原站操作和 Windows 实机待核。

AC-8 · [计时演示](../../work/p10-product-polish/demo-local/mvp1-demo-script.md) 在 Linux 独立测试桌面连续三遍通过，模型和审批操作由脚本提供。验收方尚未签收。

> **当前集成分支 · 2026-12-27**　按 [Local 3 计划](../../work/p10-product-polish/PLAN.md)与 [88 项功能验收表](../../work/p10-product-polish/comparison/FEATURES.md)复核。DS-Bot 0.4.15 + DSH 0.3.0-rc.5，未引入 SuperAgent。AC-5 有 [20 轮及异常退出](../../work/p10-product-polish/soak/README.md)、[四类故障](../../work/p10-product-polish/faults/README.md)的 Linux 测试记录。Windows 真机、真实模型、合并后 CI 和外组验收未完成。下文版本与通过项只对应历史交付。

模型配置 · [指定模型测试](../../work/p10-product-polish/model-probe/README.md) 有 Linux 界面与 Chat Completions、Responses 两种回环协议证据，区分连接、文字回复和工具调用。Windows 真机及五模型实单待验。

## 历史记录 · DS-Bot 0.4.7

> **状态：草稿**（2026-12-08 第 13 轮起草，随每轮更新）。验收项的定义以 `work/p10-product-polish/PLAN.md` §1 为准；规格见 `docs/product/SPEC.md`；已知缺陷见 `docs/product/KNOWN-ISSUES.md`。
>
> **版本行**：基座 DS-Bot **0.4.7**（AppImage sha256 `9b6162a6…cef0`）· 内嵌 DSH **0.2.2-rc.5** · 插件 dsh-superagent **0.1.0** · 安装器与脚本：仓库 `main`，提交 **1add7b5c**（PR #82 的合并提交，2026-12-12 第 46 轮换上的；本表建立时是 b9d13f2a，之后每次合并的回测记在 work/LOG.md。2026-12-12 说明：表里四行（AC-1、AC-6、AC-8、AC-10）的提交号写在证据列里，AC-2 的写在「怎么验」列，其余各行没有写提交号、各引自己的证据页或文档；复查 review46-2 的 C4、review46-3 的 N1），最近一次整遍全过的提交见第 3 节 pytest 那一行。
>
> **复跑人**：表里每一行现在都是执行者本人（主 agent，模型 GLM）。**多数行没有经过独立复核**（AC-10 部分通过，原因见 K-014）。经别人跑过的：「等 DS-Bot 团队窗口时只认真正的团队窗口页」一行（第 29 轮）经过只读审查、整改复查、验收各一次和验收复验两次；入库的验收清单（14 步）由验收子代理在干净的检出上从头复跑过两遍（第 29 轮，`m15-wait-window-2026-12-09/reviews/`）；另有两个子代理各照文档走了一遍安装（第 33、34 轮，不算复跑判据）；三个不在清单里的判据（连续 20 个主路径单元、卸载逐字节还原、演示 3 遍）由另一个验收子代理从头跑过一遍（第 35 轮，前两个通过；修判据之后的重跑是作者做的）。这些子代理都走会话默认路由，是不是另一家厂商没有核实。没有别人跑过的那些行，「通过」只是作者自测的结论，不是验收方的结论。不在验收清单上的三个判据（连续 20 个主路径单元、卸载逐字节还原、演示 3 遍）由另一个验收子代理在 `f6c84a93` 的干净检出上从头跑过一遍（第 35 轮，2026-12-10，`m21-independent-rerun-2026-12-10/`）：前两个通过，演示 3 遍里 1 遍不过（见 AC-8）。修判据之后的重跑是作者做的；第 35、36 轮的提交经过只读审查一次（第 36 轮，`m22-criteria-race-fix-2026-12-10/reviews/`）；第 37 轮的提交也经过只读审查一次（通过，必改 0 条、不阻塞 11 条）；返修之后同一位审查者复核一次（通过，必改 0 条、不阻塞 5 条；它有一处看漏了，作者补测试时看到、改掉，那一处又请它看了一次，通过，必改 0 条、不阻塞 1 条；它同时更正：上一遍要是看对了，应是不通过、必改 1 条）——都在 `m24-criteria-residue-2026-12-11/reviews/`。 第 38 轮的提交（PR #70）合并前请了只读审查，审查者写到一半那一段会话就结束了、没有写结论（笔记在 `m26-clone-source-2026-12-11/reviews/`）；作者照笔记返修，返修之后另请一位审查者复核（复核的结论是通过，必改 1 条（六处占位没填，已补）、不阻塞 10 条（都处置了，提交 `b9abbf4e`；见 `work/p10-product-polish/evidence/m26-clone-source-2026-12-11/README.md`「只读审查」））。之后同一位审查者在合并前又复核了五次（第二次到第六次，结论都是通过、必改 0 条，不阻塞 8、7、5、4、1 条，都处置了；第六次那一条不阻塞的记成 K-084）。重跑都是作者做的；合并后的回测（`work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11`）；PR #71（只收证据和文档）合并之后又跑了一次全量和 model_check（`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`）；记它的那个日志提交请只读审查看了六次（第七次、第十二次通过；换了一位之后第八次、第九次，又换了一位第十次，再换了一位第十一次，又换了一位第十二次；中间四次不通过，必改 1、3、2、1 条，都是日志提交自己的错；第十次指的在 53a39d86 处置、第十一次复核确认，第十一次指的在 9cc786c8 处置、第十二次复核确认通过；第十二次的 2 条不阻塞在后面那个提交里处置、没有再请复核）。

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
| AC-8 演示 | **通过**（三处保留意见，见 §2） | `DSH_LITELLM_API_KEY=<key> bash scripts/demo/demo-run.sh <运行目录> <DS-Bot-0.4.7-linux-x86_64.AppImage> 3` | `m5-demo-2026-12-09/`：`runs/demo-run-final.txt`，RESULT: PASS × 3，退出码 0；三遍各 146.7、137.5、131.7 秒。第 39 轮在合并后的主线 `1f3f874c` 上又跑了两个 3 遍（公开仓库 clone、本地检出 clone），都是 PASS × 3、退出码 0（`m28-post-merge-71-2026-12-12/`） | Hivebot（脚本）；被演示的界面、Chief、成员是 DS-Bot 的 | 主 agent |
| AC-9 文档 | **部分** | 对照 PLAN §5 的六份文档；`scripts/tests/product_docs_tables_test.py` 核对 `docs/product/*.md`、`work/p10-product-polish/PLAN.md`、`docs-public/RELEASE-NOTES.md` 里表格的列数（第四次复核之后按 GitHub 的读法数：行内代码里没转义的竖线也算分隔符） | 六份都有了：SPEC.md、ACCEPTANCE.md、AI-HALLUCINATION-LOG.md（第 13 轮起），DEMO-SCRIPT.md（第 20 轮），KNOWN-ISSUES.md、RELEASE-NOTES.md。写到的版本号互不矛盾。来源标注现在三处都有：根 README 开头两段（第 33 轮重写；PR #29 那一版没有合并）用大白话说了哪些是 DS-Bot 本来的能力（Chief、建 Bot、建群、@Chief 派活、TEAM_TOOLS）、哪些是我们的（安装器、插件、健康检查），SPEC §2 是一张逐项的表，DEMO-SCRIPT 每一步后面带 [DS-Bot] / [Hivebot]。还差的：六份都标着草稿，没有一份做过逐节的独立审查（每轮只读审查核的只是当轮改动到的说法） | Hivebot | 主 agent（自查） |
| AC-10 独立复核 | **部分通过** | 非执行者按脚本复跑并署名 | 入库的验收清单整遍从头复跑过两遍（第 29 轮，记录在 `m15-wait-window-2026-12-09/reviews/`）：`40d34f9b` 上一遍（`acceptance-2-verdict.md`、`acceptance-2-run/`），`707b6720` 上一遍（`acceptance-3-verdict.md`、`acceptance-3-run/`；14 步一致、0 步不一致，03:42–04:05；跑的那个子代理没留结论，接手的验收子代理核对记录后署名）。PR 的独立审查：PR #59、#61 合并前请了只读子代理（#60、#62 只改文档和证据，没有）。真新手走查：`m19-newcomer-walk-2026-12-10/`、`m20-newcomer-walk-2-2026-12-10/`（另外两个子代理做的，不是复跑判据）。第 35 轮（2026-12-10）：不在验收清单上的三个判据（连续 20 个主路径单元、卸载逐字节还原、演示 3 遍）由另一个验收子代理在 `f6c84a93` 上从头跑过一遍（`m21-independent-rerun-2026-12-10/`）：前两个通过，演示 3 遍里 1 遍不过，顺带查出判据脚本自己的四处毛病（都已修）；作者重跑时又撞见两处（K-067、K-068），第 36 轮修掉、重跑通过（仍是作者自己跑的）。**还差的**：第 32 轮以后的入库验收清单没有再由非执行者从头复跑；不在验收清单上的判据里，版本门槛、在设置里粘 key 那条路、插件可见性还只有作者自己的实走；第 35、36 轮修判据之后的重跑都是作者做的 | Hivebot 判据；被测行为多是 DS-Bot 的 | 验收子代理两遍（第 29 轮：`40d34f9b` 上一遍、`707b6720` 上一遍）；第 35 轮一遍（`f6c84a93` 上不在清单里的三个判据）；之后没有 |

## 2. 逐项明细

### AC-1 干净安装（部分通过）

- **过了的是安装段**（2026-12-09）：在模拟的干净机器上（全新的 HOME、PATH 里没有 node / pnpm、不继承 DSH 变量、没有 DBus、自己的 Xvfb；系统还是开发机的 Ubuntu 24.04.5），一个脚本照 `scripts/dsbot-provision/README.md` 从 `git clone` 走到第 5 步，只跑教程里写的命令；界面上的点击由 CDP 代替人手。两次都 `RESULT: PASS on DS-Bot 0.4.7（repo 88e63db）`：clone 58 秒、缺 FUSE 后解包 7 秒、首次安装（含构建插件）27 秒、点模型后 11 秒 / 10 秒出开场，从 clone 到「SuperAgent 就绪」142 秒 / 134 秒，不含下载 AppImage。
- **主路径段也过了**（2026-12-09 第 19 轮）：建成员 → 建群 → 提及 Chief 派活 → 拿到结果，照 `classroom/START-HERE.md` 第 2 节的操作在图形界面里走（那个文件在 PR #29 里，还没并进主线），三次 `RESULT: PASS on DS-Bot 0.4.7`；后两次从启动到拿到结果 67.6 / 67.9 秒，第一次 141 秒。判据里「插件投进来的消息 = 0」「Chief 主会话仍是原生的」都成立。界面上具体怎么点写进了教程第 5b 节。证据 `work/p10-product-polish/evidence/m1-main-path-2026-12-09/`。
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
| 连续 20 个主路径单元 | 通过 | `m3-soak-20-2026-12-08/scripts/soak-20.sh <试验目录>` | 20/20，632 秒，中途 1 次正常退出、2 次崩溃、3 次轮转；合并后再跑 557.5 秒也通过。**第 35 轮非执行者复跑**（2026-12-10 19:04–19:14，`f6c84a93`，验收子代理）：20/20，10 分 01 秒，1 次正常退出、2 次崩溃、3 次轮转；重启后分别 52.6、57.0、51.0 秒文件自己落盘，两次崩溃后点一次 Continue 就恢复；它读脚本时指出 health-check 那一步传错了 home（K-065，已修）。**作者修好 health-check 那一步之后**在 `8d770776` 上重跑两遍，都停在暖场、20 个单元没有跑起来（K-067：第一遍 Chief 在处理引擎重启和「工作单已停止」两条通知，一步等了 79 秒；第二遍发话后 34 秒就判了没回 PONG，离 90 秒的上限还远）——这两遍既不能当通过，也不能说明产品不稳。**第 36 轮查清是判据自己的两处竞态（K-067），修掉之后重跑**（2026-12-10 21:42:43–21:55:15，`b73afb84`，作者，负载 6.84 上下）：20/20，612.2 秒，引擎启动 4 次、会话段轮转 3 次；暖场 17.2 秒回了 PONG；正常单元的结果文件 6.0 到 18.0 秒落盘、中位数 8.0 秒；单元总耗时 8.2 到 28.4 秒、中位数 14.3 秒（脚本自己印的「耗时中位数 12.3 秒」是按时间顺序取的中间一个，它的中位数不排序，K-069；这几个数是只读审查者用 `soak.json` 复算的）；正常退出后 worker 自己续跑，56.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（60.1 秒、52.0 秒文件落盘）（`m22-criteria-race-fix-2026-12-10/`）。**第 37 轮修判据之后重跑**（2026-12-11 01:19:13–01:32:15，`9a737779`，作者，负载 7.2 到 8.0）：20/20，634.0 秒，引擎启动 4 次、会话段轮转 3 次；暖场 6.0 秒回了 PONG；正常单元的结果文件 5.0 到 34.0 秒落盘、中位数 7.0 秒；单元总耗时 6.2 到 40.3 秒、中位数 11.3 秒（现在是真中位数：脚本印的和用 `soak.json` 复算的一样，K-069 已修；前一半 14.8 秒、后一半 8.3 秒，退化判据照过）；三次中断都在 worker 开工之后（3.0、9.7、7.2 秒，K-070 已修）；正常退出后自动续跑，50.6 秒文件落盘；两次崩溃后各出一条暂停的委派，点一次 Continue 就恢复（59.0 秒、65.1 秒文件落盘）。**只读审查返修之后又跑了一遍**（2026-12-11 05:20:22–05:30:56，负载 8.99 到 7.14）：20/20，521.8 秒；引擎启动 4 次、轮转 3 次；暖场 5.1 秒回了 PONG；正常单元 17 个的结果文件 4.0 到 11.0 秒落盘、中位数 6.0 秒；单元总耗时 6.2 到 19.3 秒、中位数 8.3 秒（脚本印的和用 `soak.json` 复算的一样；前一半 8.3 秒、后一半 8.3 秒）；三次中断都在 worker 开工后 2.6、10.7、8.7 秒，结果文件在 59.6、53.0、49.0 秒落盘。这一遍也是作者跑的（`m24-criteria-residue-2026-12-11/rerun4/`）。**第 38 轮**（2026-12-11 08:15:32–08:27:50，`d22d100f`，作者；K-078 改了收引擎那一行之后）：20/20，621.4 秒，引擎启动 4 次、轮转 3 次；暖场 7.1 秒回 PONG；正常单元 17 个：结果文件 6.0 到 25.0 秒落盘、中位数 9.0 秒，单元总耗时 8.2 到 26.3 秒、中位数 10.3 秒；三次中断在 worker 开工后 4.1、6.7、6.2 秒，结果文件在 57.6、56.0、54.0 秒落盘；收引擎那一行是「收之前数到 1 个」、收后 0（`m26-clone-source-2026-12-11/rerun-soak/`）。**第 38 轮返修之后**（Xvfb=0 负载 9.12, 9.78, 12.69 13:36:40 到 13:46:43，`fa85326b`，作者；RESULT 行带话那一句改了之后）：20/20，500 秒，引擎启动 4 次、轮转 3 次；暖场 5.0 秒回 PONG；正常单元 17 个：结果文件 5.002 到 12.01 秒落盘、中位数 6.001 秒，单元总耗时 6.214 到 21.366 秒、中位数 13.313 秒；三次中断：正常退出（单元 11，worker 开工后 3.6 秒，结果文件 51.6 秒落盘；重启后活被自动续跑完，不要人点）；崩溃（单元 15，worker 开工后 10.2 秒，结果文件 55.0 秒落盘；重启后出暂停的委派，点一次 Continue）；崩溃（单元 16，worker 开工后 6.6 秒，结果文件 50.0 秒落盘；重启后出暂停的委派，点一次 Continue）；收引擎那一行是「launcher=2605075 alive=no state.lock=已清 engines=0（应为 no 已清 0；收之前数到 1 个，应不少于 1）」，SOAK RESULT: PASS（后面没有带话）（`m26-clone-source-2026-12-11/rerun-soak-2/`） | `m3-soak-20-2026-12-08/`、`m21-independent-rerun-2026-12-10/`、`m22-criteria-race-fix-2026-12-10/`、`m24-criteria-residue-2026-12-11/`、`m26-clone-source-2026-12-11/`（返修那一遍在它的 rerun-soak-2/ 下） |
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
- 之后在合并后的主线上又连跑过（第 39 轮，2026-12-12，被测 `1f3f874c`）：公开仓库 clone 一遍 `RESULT: PASS × 3`，三遍 162.7、147.1、132.9 秒，clone 73.29 秒，整次 528.8 秒；本地检出 clone 一遍 `RESULT: PASS × 3`，三遍 169.1、159.6、129.0 秒，整次 472.9 秒；两个都是退出码 0，没有人工步骤。证据 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`（作者跑的；驱动是那一页的 `patches/demo39.sh`，跑的就是上面那条命令，本地检出那一遍设了 `DEMO_CLONE_URL` 指向被测检出）。
- 每一遍是一个全新的 home，走 S1 到 S8：首启并退出 → 安装 → 选模型出开场 → 健康检查与模型检查 → 建成员、建群、@Chief 派活、拿到结果 → 撤销 → 撤销后再启动。界面上该人点的地方由调试接口代替，更新框和隐私框由脚本点掉，没有人工步骤。
- 没通过时的样子也留了一份：判据写错的那次（`runs/demo-run1-before-fix.txt`）是 `RESULT: FAIL (1)`、退出码 1，没有被打成通过。
- 被拒绝时的样子也留了：调试口被占、这台机器上已有 DS-Bot 在运行 → 退出码 2，什么都不启动；没给 key → 3；AppImage 的 sha256 对不上 → 4，并打「RESULT: ABORTED」（证据目录 `runs/neg-*.txt`）。
- 三处保留意见：①第 35 轮（2026-12-10）起有非执行者复跑一遍：3 遍都从头走到 S8、没有人管，第 1 遍不过（见下面）。②自动版在 Xvfb 里跑，退出用调试接口代替托盘菜单；它说明这条路上没有需要人来解决的步骤，不代替真桌面上的人工演练，那件事还没做。③仓库只 clone 一次、三遍共用，「首次安装含构建插件」只走了第 1 遍。
- 没进「每次合并都跑的回归」：要用真模型，每遍两三分钟。
- 驱动脚本的版本：跑出这 3 遍读数的脚本是提交之前的一版（sha256 前 16 位 718e4dea130caa82，比提交里的那一版早一处改动：撤销后启动时先点掉更新框再截图）；提交里的 `scripts/demo/demo-run.sh`（前 16 位 68c4d8a34afafef6）合并后在全新 clone 上只跑了 1 遍作回测，读数记在 `work/LOG.md` 第 20 轮。
- **第 35 轮非执行者复跑**（2026-12-10 19:16–19:26，`f6c84a93`，验收子代理）：`RESULT: FAIL (2) on DS-Bot 0.4.7 × 3`、退出码 1——第 2、3 遍通过（127.2、150.8 秒），第 1 遍（198.1 秒，含首次构建插件）不过的只有主路径判据的一项：当时要求 Chief 的收尾话里带文件名，而那一遍 Chief 没有出声——它回的是一句界面不显示的静默话 `[PASS]`（DS-Bot 的设计，见 K-064），用户在群里看到的是成员回报（带文件名，文件也在）之后 Chief 没有接话。它原样补跑的 3 遍全过。到这一天为止六遍里有一遍是这样（K-064）。日志里其实有 3 行 FAIL、结论行写 (2)：脚本把自己的 FAIL 行转给计数时接了管道，少算了 2（已修）。**第 37 轮修判据之后重跑**（2026-12-11 01:32–01:40，`9a737779`，作者）：3 遍全过（156.9、151.1、176.6 秒，主路径 57.82、81.40、92.94 秒，从开始到结束 498.9 秒；`m24-criteria-residue-2026-12-11/`）。K-074 改了走查脚本的收尾（演示的主路径那一段用它），所以最后的提交 `61844b06` 上又跑了 3 遍（03:44:30–03:52:52，作者）：全过，199.8、157.0、128.1 秒（主路径 111.7、84.8、61.1 秒），从开始到结束 499.1 秒；同一证据目录的 `rerun3/`。
- **第 37 轮（界面三处核对，K-073 修后）**（2026-12-11，作者）：入库的验收清单在 `5127bdde` 上第 07 步 R1、R2、R3 全 OK（72 秒；输出里有两行「注意：15 秒内设置窗的左栏还没有出现」——是我等左栏的写法错，那一项的文字带着角标，见 H-172；判据本身没受影响）。改成只比文字的第一行之后（`61844b06`）在同一个 home 上单独重跑 3 遍：都是 R1、R2、R3 全 OK，没有「注意」，各 40 秒上下（`m24-criteria-residue-2026-12-11/accept/`）。只读审查返修（`3a851ca0`：等菜单的上限 8 秒；「没等到」不再说成「页面出错」这一条那一次只改了库函数、调用处没改，见本条末尾）之后又单独重跑 3 遍（05:18:19–05:20:22，同一个 home，负载 10.99 起）：3 遍都是 rc=0、没有「注意」、R1 R2 R3 全 OK，各 43、39、41 秒（`m24-criteria-residue-2026-12-11/rerun4/`）。复核之后给调用处补行为测试，看到 `3a851ca0` 其实没把 K-076 改完（1 仍被说成「页面出错」）；`22ec65fa` 改掉之后又单独重跑 3 遍（06:27:05–06:29:07，负载 6.08 起，同一个 home）：3 遍都是 rc=0、没有「注意」、R1 R2 R3 全 OK，各 42、40、40 秒（`m24-criteria-residue-2026-12-11/rerun5/`）。R1 现在要求预设卡片至少一张（卡片没画出来时文字里当然没有插件的预设，读早了会空过）。
- **第 43 轮（界面三处核对，K-083 修后）**（2026-12-12，作者）：隔离 home 里有 Chief、TeamTools，又在界面上建了一个名字正好叫「Team」的成员。改前（`e010848e` 的脚本，12:17 收）：R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片 3 张；默认那张显示的是「New task default」）；R2 OK: 插件行是 SuperAgent 与现在的描述；R3 FAIL: 设置窗的 Team 页上找不到名字是「TeamTools」的成员 Bot——先核对前提：这个 home 里没有这样的成员 Bot 就是前提不成立（见用法行）；有的话，就是 Team 页没把它列出来，那是界面的问题。实际是 goto_team 点到了 Overview 页上「Team」那个 Bot 的卡片、开的是它的详情页。改后（带着后来提交成 `ae0bedae` 的改法，12:18 收）：R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片 3 张；默认那张显示的是「New task default」）；R2 OK: 插件行是 SuperAgent 与现在的描述；R3 OK: Bot 的预设下拉里没有插件的预设。同一个 home 上单独跑的第 7 步，两遍都不是整遍清单（`work/p10-product-polish/evidence/m34-k083-2026-12-12/footprint/`）。
- **这一遍顺带查出判据脚本自己的毛病，都修了**（提交 `d147e1a4`、`8d770776`）：①「应用和引擎都退干净了」里的引擎那一半在 0.4.7 上从来没真查过——`engine_pids` 只认进程名是 node 的，DS-Bot 自带的 node（v24）把主线程叫 MainThread（K-063）；② 上面那个少算的计数；③ 演示脚本写死从公开仓库 clone，要测某个提交时测到的不一定是手上这一份（加了 `DEMO_CLONE_URL`，K-066）；④ 主路径判据的收尾一项改成「成员交活之后 Chief 在群里回过话」，带不带文件名只记读数（K-064）。
- **作者在修好的提交上重跑**（从本地检出 clone，`DEMO_CLONE_URL` 指到它）：第一次（`d147e1a4`）当场 `RESULT: ABORTED`、退出码 4——第一版里作者自己写错两处（clone 没给目标目录名、一行提示里留了占位符），什么都不启动。改掉（`8d770776`）后第二次：`RESULT: FAIL (15)`、退出码 1——第 1 遍通过（177.0 秒；这一遍里「首启后完全退出（应用和引擎都退干净）」是引擎真被查过的第一次通过），第 2、3 遍不过：两遍都是主路径判据建群之后读窗口标题，读成了上一个会话的「Recorder-A」，再拿这个错群名去找会话证据，六项全不过。产品本身是好的（文件 36 秒、23 秒落盘，群里回报，撤销都成了）。这是判据的又一处毛病（读群名只读一次、不核对；这次负载在 14 上下，之前十几遍负载 7 上下没出现过）。第 36 轮修掉（K-068）；修后作者重跑演示 3 遍（2026-12-10 21:55:15–22:03:55，`b73afb84`，作者）：3 遍全过（189.5、157.5、155.5 秒，从开始到结束 516.8 秒），三遍建群后读到的群名分别是「You, Chief, Recorder-A」「You, Chief, Recorder-A」「You, Chief, Recorder-A」（建群这一步 3.381、3.399、3.397 秒，发出到文件落盘 33.05、29.81、33.00 秒）（`m22-criteria-race-fix-2026-12-10/`）。
- 证据 `m21-independent-rerun-2026-12-10/`：任务书、它的报告和过程记录、各步原始输出、第 1 遍的现场（主路径输出和四张截图）、作者重跑的输出。
- 证据 `m22-criteria-race-fix-2026-12-10/`：K-067、K-068 的查清与修复——先写测试看红的输出、变异记录、在真引擎上量「会话尾什么时候到」的探针、第一版两处错的那一遍重跑输出、修好之后重跑 20 单元和演示 3 遍的输出。

## 3. 每次合并都跑的回归

| 命令 | 什么时候跑 | 最近一次 |
|---|---|---|
| `python3 -m pytest -q scripts/tests` | 每次合并 | 483 条全过（最后一次整遍全过的是 `1add7b5c`（PR #82 的合并提交，合并之后的回测），见下；收集到的条数也是 483；第 45 轮多了 5 条：证据页的入库脚本写到的 /tmp 目录、README 的「复现」一节要写到（K-086，m37）；第 40 轮多了 11 条：clone 失败时报错里的令牌 10 条、PLAN 和更新说明真的被查 1 条。按时间从近到远，整遍跑过的二十四次是：`1add7b5c`（PR #82 的合并提交，在它的干净检出上；树和 `7bdfd468` 的相同；合并之后的回测）：`483 passed, 11 subtests passed in 222.12s (0:03:42)`（`work/p10-product-polish/evidence/m40-merge-82-2026-12-12/pytest.txt`）；`7bdfd468`（PR #82 的第三个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 220.80s (0:03:40)`（`work/p10-product-polish/evidence/m40-merge-82-2026-12-12/premerge/pytest.txt`）；`dd32784e`（PR #82 的第二个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 222.10s (0:03:42)`（`work/p10-product-polish/evidence/m40-merge-82-2026-12-12/premerge/second-out.txt`）；`c97ee0f5`（PR #82 的第一个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 221.29s (0:03:41)`（`work/p10-product-polish/evidence/m40-merge-82-2026-12-12/premerge/first-out.txt`）；`52ac7fd5`（PR #81 的合并提交，在它的干净检出上；树和 `eca93cbc` 的相同；合并之后的回测）：`483 passed, 11 subtests passed in 220.18s (0:03:40)`（`work/p10-product-polish/evidence/m39-merge-81-2026-12-12/pytest.txt`）；`eca93cbc`（PR #81 的第二个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 220.77s (0:03:40)`（`work/p10-product-polish/evidence/m39-merge-81-2026-12-12/premerge/pytest.txt`）；`e1f4c624`（PR #81 的第一个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 219.64s (0:03:39)`（`work/p10-product-polish/evidence/m39-merge-81-2026-12-12/premerge/first-out.txt`）；`7ef6e23e`（PR #80 的合并提交，在它的干净检出上；树和 `8ddf36e5` 的相同；合并之后的回测）：`483 passed, 11 subtests passed in 218.65s (0:03:38)`（`work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/pytest.txt`）；`8ddf36e5`（PR #80 的第三个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 219.42s (0:03:39)`（`work/p10-product-polish/evidence/m38-stage-merge-2026-12-12/premerge/pytest.txt`）；`ba8a23b7`（PR #80 的第一个提交，在它的干净检出上；合并之前的预跑）：`483 passed, 11 subtests passed in 217.19s (0:03:37)`（`work/p10-product-polish/evidence/m37-stage-close-2026-12-12/premerge/pytest.txt`）；`f86ad56a`（PR #79 的合并提交，在它的干净检出上；树和 `c9d647ec` 的相同）：`478 passed, 11 subtests passed in 218.16s (0:03:38)`（`work/p10-product-polish/evidence/m37-stage-close-2026-12-12/pytest.txt`）；`f095e31f`（PR #78 的合并提交，在它的干净检出上；树和 `f04799d8` 的相同）：`478 passed, 11 subtests passed in 218.38s (0:03:38)`（`work/p10-product-polish/evidence/m36-post-merge-78-2026-12-12/pytest.txt`）；`4eedec91`（PR #77 的合并提交，在它的干净检出上；树和 `63eea6ba` 的相同）：`478 passed, 11 subtests passed in 217.79s (0:03:37)`（`work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/pytest.txt`）；`a8f2b8ca`（PR #77 的第五个提交，在它的干净检出上；合并前的预跑）：478 passed, 11 subtests passed in 216.40s (0:03:36)（同上的 `pre-merge-pytest.txt`）；`ae0bedae`（PR #77 的第三个提交，在它的干净检出上；测试刚多了 5 条、这一行还没跟上）：`1 failed, 474 passed, 11 subtests passed in 233.88s (0:03:53)`，退出码 1——挂的是核对这一行的那个守卫（`ui_footprint_goto_team_test.py` 写着 8 条，实际 13 条），第四个提交改掉（`work/p10-product-polish/evidence/m34-k083-2026-12-12/pytest-full.txt`）；`80aeb909`（PR #76 的合并提交，在它的干净检出上；树和 `a9c0ee39` 的相同）：`470 passed, 11 subtests passed in 216.39s (0:03:36)`（`work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/pytest.txt`）；`f00298eb`（PR #75 的合并提交，在它的干净检出上；树和 `df62f178` 的相同）：470 passed, 11 subtests passed in 218.90s (0:03:38)（`work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/pytest.txt`）；`51523a64`（PR #74 的合并提交，在它的干净检出上；树和 `23f98d44` 的相同）：470 passed, 11 subtests passed in 218.41s (0:03:38)（`work/p10-product-polish/evidence/m31-post-merge-74-2026-12-12/pytest.txt`）；`bf8fbe82`（PR #74 的第二个提交，在它的干净检出上）：470 passed, 11 subtests passed in 218.64s (0:03:38)（`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/pytest-2.txt`）；`9cb10cef`（PR #74 的第一笔，在它的干净检出上；相对 `c9c39f0e` 只多了判据脚本 clone 失败那一支、测试、文档和证据）：469 passed, 11 subtests passed in 217.95s (0:03:37)（`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/pytest.txt`）；`ed3b560e`（PR #72 的合并提交，在它的干净检出上；相对 `1f3f874c` 只多了证据、文档和文档守卫的测试）：459 passed, 7 subtests passed in 214.76s (0:03:34)（`work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/`）；`1f3f874c`（PR #71 合并之后的主线，只多了证据和文档）：457 passed, 7 subtests passed in 218.91s (0:03:38)（`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`）；`5b536066`（PR #70 的合并提交）：457 passed, 7 subtests passed in 216.62s (0:03:36)（`work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11`）；`a592d613`：455 条全过。`1f3f874c` 之后多 2 条（第 39 轮第一次复核之后：ACCEPTANCE §4 证据目录索引第三格里的提交短号（全是数字的不算）和版本号要在那一页自己的文件里找得到，不算 reviews/、tdd/；幻觉日志版本行的「覆盖到」不许早于 work/LOG.md 里最晚的带日期小节；两条守卫第二次复核之后又收紧过），只跑过三个文档守卫（36 passed，`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/`tdd/guard-20.txt；guard-19.txt 是第二次复核之后收紧的那一遍，guard-18.txt 是收紧之前的那一遍；这些之后在 `ed3b560e` 上跟着全量整遍跑过，见本格开头）。第 40 轮又多 11 条：1 条（PLAN 和更新说明真的被查，K-084）在三个文档守卫里跑过（37 passed，`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/tdd/guard-21.txt`），`clone_source_test.py` 多的 10 条是在它自己那一遍里跑过的（39 passed，`work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/tdd/green-21.txt`）；这 11 条在 `bf8fbe82` 上跟着全量整遍跑过，见本格开头。`a592d613` 到 `5b536066` 之间文档守卫多 2 条——第四次复核之后按 GitHub 的读法数表格的格数，第五次复核之后钉住它的范围——那两条当时也只跑过三个文档守卫。第四次复核之后补的那 1 条：PLAN 和更新说明里的表也一起数；第六遍清单第 7 步不过之后补 8 条：界面核对第 3 项打开 Team 页的那一下改成按左栏那一项的坐标点、点错会再点（K-082），新的 `ui_footprint_goto_team_test.py`（第三次复核之后多 5 条：成功的条件、点的坐标、每轮等的次数都钉住，同名的钮取最后一个；其中「成功的条件」「同名的钮取最后一个」两条在第 43 轮按 K-083 换掉——现在只到设置窗自己的左栏里找、只认左栏把 Team 标成当前页。第 43 轮 K-083 又多 8 条、现在 16 条：找钮和认成功的两条页面表达式交给 node、配假页面求值 4 条，计数文件改放临时目录 1 条，只读审查之后补 3 条（认成功只认看得见的当前页钮、同名的钮只取左栏里的第一个、Bot 的详情页上左栏仍把 Team 标成当前页）；补的 3 条只在它们自己那两个文件里跑过（36 passed，`work/p10-product-polish/evidence/m34-k083-2026-12-12/mut/mut-0.txt`）；478 条的整遍在 `4eedec91` 上跑过，见本格开头）；第二次复核之后补 5 条：钉住 K-081 那三处改动的时间常数，出错时的说明要说清原因——`fresh_boot_evidence_test.py` 多 3 条、`crash_probe_test.py` 多 2 条；只读复核之后、第 4 遍清单第 5 步不过之后补 11 条：fresh-boot 判据停引擎之前等 worker 接的第一件委派做完（K-081），`fresh_boot_evidence_test.py` 多 7 条、新的 `crash_probe_test.py`（当时 4 条）；第 38 轮返修之后重跑清单，开场判据 A3 的一处假 FAIL 修掉、补 3 条；只读复核之后又补 4 条：清单核对读得到走查的不通过行、读不到被测的提交时不说一致、克隆到的提交缩写更长也认成同一个、演示脚本的结论行不写地址（再加 1 条钉住开场判据的角上顺序）；第 38 轮返修，clone 的地址在输出里的说法收成一份、清单自己核对克隆到的提交，各补了测试；返修之前是 404 条，K-075、K-078 各补了测试；第 37 轮复核之后的返修是 393 条；只读审查返修之后是 390 条，返修之前是 385 条；第 36 轮是 356 条；第 35 轮是 335 条；第 34 轮是 325 条；第 33 轮是 323 条；第 32 轮 PR #61 只读审查、两次整改复查三次返修之后是 309 条；其中判定库 `verdict_library_test.py` 27 条、`xvfb_reap_test.py` 41 条、`fault_probe_quiet_test.py` 10 条、`dsbot_update_test.py` 8 条、`auto_update_tool_test.py` 10 条、`newcomer_docs_test.py` 16 条、`evidence_checksums_test.py` 5 条、`fault_injection_test.py` 9 条、`stored_key_walk_test.py` 8 条、`plugin_visibility_test.py` 6 条、`fresh_boot_a10_test.py` 4 条、`wait_window_test.py` 55 条、`engine_pids_test.py` 5 条、`verdict_rerun_findings_test.py` 8 条、`clone_source_test.py` 39 条、`fresh_boot_evidence_test.py` 77 条、`crash_probe_test.py` 6 条、`ui_footprint_goto_team_test.py` 16 条、`soak_wait_test.py` 25 条、`mp_group_title_test.py` 7 条、`main_path_evidence_test.py` 22 条、`page_wait_test.py` 20 条；含文档表格与幻觉日志计数的一致性检查，以及第二次验收复验之后加的一条——这一行写的总数和逐文件条数要和实际收集到的一致） |
| `scripts/tests/verdict_library_test.py`（在 pytest 里）加负向矩阵 `m7-verdict-2026-12-09/scripts/negmatrix.sh <仓库> <输出目录>` | 判据脚本改了 | 已迁移的几份前提不成立都是非零退出，最后一行 `RESULT: REFUSED`（找不到判定库时没有 RESULT 行，只有一行说明和退出码 2）；之前 `main-path-walk.sh` 缺 key、多一个参数是退出码 0（第 21 轮） |
| `fresh-boot.sh`（见 AC-2 的完整命令） | 每次合并；只在基线版本上出结论 | `RESULT: PASS on DS-Bot 0.4.7（repo b9d13f2a）`（第 12 轮） |
| 入库的验收清单 `m15-wait-window-2026-12-09/scripts/accept.sh`（14 步，约 19 到 23 分钟） | 判据脚本改了之后；每次合并 | 第 29 轮合并后（3139bc12）：12 步一致、2 步不一致（05、06；原因是 K-057，和这次改动无关），在同一个 home 上把两步重跑都通过；跑完留下一个 Xvfb（K-058）。证据 `m16-post-merge-regression-2026-12-10`。第 32 轮（PR #61）：在 25d390b6 上 13 步一致、第 10 步不一致（K-060，判据原有的一个竞争，当场修掉）；在 442f136b 上 14 步一致，结束时 app=0 engines=0、Xvfb :96 起跑 0 个结束 0 个，两份汇总都能按严格的 UTF-8 读（这两遍够长的片段各只有一行，旧的按字节截也不会截坏——算不上 K-059 修好了的证据，证据是那条测试和变异检查）。只读审查返修之后（`af80569b`）13 步一致，第 12 步没过是和整改复查子代理的实验撞车（它起的替身被演示脚本数成了没退的应用），单独重跑通过。整改复查返修之后（`0086dac5`）14 步一致、0 步不一致；第二次整改复查的返修之后没有再在合并前跑整遍清单。合并之后从 main（`f8dafa22`）的干净检出又跑了一遍（12:50:26–13:13:18）：14 步一致、0 步不一致；结束时 app=0 engines=0、Xvfb `:96` 起跑 0 个结束 0 个，代理口和调试口都没有监听；原始记录在 `m17-xvfb-reap-2026-12-10/post-merge-f8dafa22/`，读数表在 work/LOG.md 第 32 轮。证据 `m17-xvfb-reap-2026-12-10`。第 37 轮合并前（PR #68，`5127bdde`，02:33:56–02:56:49）：14 步一致、0 步不一致（07 这一回 PASS）；其中第 11、12 步克隆的是公开仓库当时的主干（`a16da02c`），不是被测提交（K-075）。证据 `m24-criteria-residue-2026-12-11`。合并之后从 main（`6ba1f245`）的干净检出又跑了一遍（06:46:56–07:11:09）：14 步一致、0 步不一致；结束时 app=0 engines=0、Xvfb `:96` 0 个；第 11、12 步这一次克隆到的就是合并提交；证据 `m25-post-merge-regression-2026-12-11`。第 38 轮合并前（PR #70，`d22d100f`，08:27:50–08:48:18；清单默认把被测的检出传给第 11、12 步）：14 步一致、0 步不一致；结束时 app=0 engines=0、Xvfb `:96` 0 个；第 11、12 步这一遍克隆到的就是被测提交 `d22d100f`（K-075 修掉；clone 的是本机的检出，1.7 到 1.9 秒，不是新人从 GitHub 克隆的用时）；证据 `m26-clone-source-2026-12-11`。**第 38 轮返修之后**（合并前，13:15:24 到 13:36:40，`fa85326b`，作者；清单结尾加了自己核对的几行、三份脚本的 clone 来源改从 scripts/lib/clone-source.sh 取之后）：和期望一致的步骤 14、不一致的步骤 0，accept rc=0；结束时：app=0 engines=0 Xvfb :96=0（起跑时 0） 代理口 4105 监听数=0 调试口监听数=0；清单自己核对的两行：「第 11-clean-install-walk 步克隆到的提交：fa85326b；被测的提交：fa85326b；一致」「第 12-demo 步克隆到的提交：fa85326b；被测的提交：fa85326b；一致」；第 11 步 clone 1.813 秒、第 12 步 clone 1.852 秒（clone 来源：本地检出）。这一遍之前在 `e1de334c` 上跑过一遍，第 8 步被开场判据的假 FAIL 拦下（第 8 步不一致 1 步、第 10 步没跑；K-080），判据修掉之后在 `fa85326b` 上整套重跑，上面的数是重跑的；证据 `m26-clone-source-2026-12-11/rerun-accept-2/`（前一遍在 rerun-accept-2-prev/）；只读复核之后在 `b9abbf4e` 上又跑了一遍：13 步一致、1 步不一致（第 5 步；K-081，第 2 步判据留下的状态，rerun-accept-4/）；改判据之后在 `c246752e` 上第五遍：和期望一致的步骤 14、不一致的步骤 0，清单自己核对的两行「第 11-clean-install-walk 步克隆到的提交：c246752e；被测的提交：c246752e；一致」「第 12-demo 步克隆到的提交：c246752e；被测的提交：c246752e；一致」，第 11 步 clone 1.819 秒、第 12 步 1.909 秒（clone 来源：本地检出）；证据 `m26-clone-source-2026-12-11/rerun-accept-5/`；第二次复核之后在 `d5ed77e4` 上第六遍：和期望一致的步骤 13、不一致的步骤 1（不过的是第 7 步：界面核对第 3 项打开 Team 页的那一下点错了一行，K-082，判据脚本自己的毛病），清单自己核对的两行都是 `d5ed77e4`；证据 `m26-clone-source-2026-12-11/rerun-accept-6/`；修了之后在最终提交 `a92f74d1` 上第七遍：14 步一致、0 步不一致，第 7 步 R3 OK，克隆核对的两行都是 `a92f74d1`；证据 `m26-clone-source-2026-12-11/rerun-accept-7/`；第二次复核之后在 `d5ed77e4` 上第六遍：和期望一致的步骤 13、不一致的步骤 1（不过的是第 7 步：界面核对第 3 项打开 Team 页的那一下点错了一行，K-082，判据脚本自己的毛病），清单自己核对的两行都是 `d5ed77e4`；证据 `m26-clone-source-2026-12-11/rerun-accept-6/`；修了之后在最终提交 `a92f74d1` 上第七遍：14 步一致、0 步不一致，第 7 步 R3 OK，克隆核对的两行都是 `a92f74d1`；证据 `m26-clone-source-2026-12-11/rerun-accept-7/`；第三次复核之后在最终提交 `a592d613` 上第八遍：第 2 步不过（A4-worker 偶发，K-019；02b 到 07 没跑，证据 `m26-clone-source-2026-12-11/rerun-accept-8/`），同一个提交上第九遍：14 步一致、0 步不一致，第 7 步 R3 OK，克隆核对的两行都是 `a592d613`；证据 `m26-clone-source-2026-12-11/rerun-accept-9/`；PR #70 合并之后在 main 的合并提交 `5b536066` 的干净检出上，第 11、12 步从公开仓库克隆：14 步一致、0 步不一致，两步 RESULT 行里的 repo 就是合并提交；证据 `work/p10-product-polish/evidence/m27-post-merge-regression-2026-12-11` 第 42 轮（PR #75 合并之后，在 `f00298eb` 的干净检出上，08:21:51–08:44:32；第 11、12 步 clone 的是公开仓库当时的主干）：14 步一致、0 步不一致，结束时 app=0 engines=0、Xvfb `:96` 起跑 0 个结束 0 个，代理口和调试口都没有监听；第 1 步全量 `470 passed, 11 subtests passed in 217.12s (0:03:37)`。证据 `work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12/accept/`（上一次整遍跑是第 40 轮在 `9cb10cef` 上，PR #74、#75 合并之后没有重跑）。；PR #77 合并之后（在 `4eedec91` 的干净检出上，14:54:41–15:18:25；第 11、12 步 clone 的是公开仓库当时的主干，克隆到的就是合并提交）：14 步一致、0 步不一致，结束时：app=0 engines=0 Xvfb :96=0（起跑时 0），代理口和调试口都没有监听；第 1 步全量 `478 passed, 11 subtests passed in 217.28s (0:03:37)`；第 7 步 RESULT: PASS（合并之后跑了两遍，都是；改后的判据脚本第一次跟着整遍清单在界面上跑是第一遍，43 秒）。证据 `work/p10-product-polish/evidence/m35-post-merge-77-2026-12-12/accept/`。 |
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
| `m19-newcomer-walk-2026-12-10` | AC-1（第 33 轮：没见过这个项目的人只照文档装了一遍） | 0.4.7（提交号见那一页） |
| `m20-newcomer-walk-2-2026-12-10` | AC-1（第 34 轮：第二个没见过这个项目的人照改过的文档又走了一遍） | 0.4.7（提交号见那一页） |
| `m21-independent-rerun-2026-12-10` | AC-5 连续 20 单元、AC-6、AC-8（第 35 轮：换一个人从头复跑；20 单元、卸载还原通过，演示 3 遍不通过） | 0.4.7（repo f6c84a93） |
| `m22-criteria-race-fix-2026-12-10` | AC-5（20 单元）；K-067、K-068（判据的竞态，第 36 轮查清修掉之后重跑） | 0.4.7（repo b73afb84） |
| `m23-post-merge-regression-2026-12-11` | 第 36 轮合并后回测（PR #66；13 步一致，第 07 步不过是因为判据读早了） | 0.4.7（repo eadd656d） |
| `m24-criteria-residue-2026-12-11` | K-069 到 K-074（判据的残留和收尾，第 37 轮）；入库的验收清单 14 步一致（分支上） | 0.4.7（repo 5127bdde） |
| `m25-post-merge-regression-2026-12-11` | 第 37 轮合并后回测（PR #68；14 步一致） | 0.4.7（repo 6ba1f245） |
| `m26-clone-source-2026-12-11` | K-075、K-078（判据，第 38 轮）；入库的验收清单九遍（最后一遍 14 步一致） | 0.4.7（repo d22d100f 起，各遍记在那一页） |
| `m27-post-merge-regression-2026-12-11` | 第 38 轮合并后回测（PR #70；14 步一致，从公开仓库克隆）；日志提交 PR #71 的复核结论（第七到第十二次） | 0.4.7（repo 5b536066） |
| `m28-post-merge-71-2026-12-12` | 第 39 轮：PR #71 合并后的回测；AC-8 演示 3 遍在合并后的主线上重跑（两个 3 遍都通过）；K-079 实测清楚、关掉 | 0.4.7（repo 1f3f874c） |
| `m29-post-merge-72-2026-12-12` | 第 39 轮合并后回测（PR #72，在合并提交的干净检出上）；对第五笔的复查结论入 m28 | 0.4.7（repo ed3b560e） |
| `m30-clone-failure-2026-12-12` | K-085（clone 失败时 git 报错里的令牌，第 40 轮修掉）、K-084（文档守卫，第 40 轮钉住）；日志提交第二个提交的复查结论、第 40 轮第一笔的只读审查；PR #74 第一笔上的全量和清单 | 0.4.7（repo 9cb10cef） |
| `m31-post-merge-74-2026-12-12` | PR #74 合并后的回测（在合并提交 51523a64 的干净检出上；定向、全量、model_check、m30 的核对脚本）；第五个提交的复查结论入 m31；第 40 轮验收清单在 9cb10cef 上留下的 20 张界面截图 | 0.4.7（repo 51523a64） |
| `m32-post-merge-75-2026-12-12` | PR #75 合并后的回测（在合并提交 f00298eb 的干净检出上；全量、model_check、三个文档守卫、m31 的核对脚本）；第 41 轮第二次复查的结论入 m32 | 0.4.7（repo f00298eb） |
| `m33-post-merge-76-2026-12-12` | PR #76 合并后的回测（在合并提交 `80aeb909` 的干净检出上；全量、model_check、三个文档守卫、入库的核对脚本、八个证据目录的清单）；第 42 轮第三次复查的结论入 m33 | 0.4.7（repo 80aeb909） |
| `m34-k083-2026-12-12` | K-083：验收清单第 7 步的 goto_team 在成员 Bot 正好叫「Team」时点错页——同一个 home 上改前、改后各实走一遍，第 7 步改前 R3 FAIL、改后 R3 OK，改法可重放，变异七个都红（只读审查之后补 3 条测试、2 个变异），全量 pytest（1 failed：ACCEPTANCE 的 pytest 行没跟上，第四个提交改掉） | 0.4.7（repo ae0bedae） |
| `m35-post-merge-77-2026-12-12` | PR #77 合并后的回测（在合并提交的干净检出上；全量、model_check、三个文档守卫、m34 的核对脚本、m1 到 m34 的清单）；入库的验收清单在合并提交上整遍重跑（14 步一致，第 7 步 RESULT: PASS） | 0.4.7（repo 4eedec91） |
| `m36-post-merge-78-2026-12-12` | PR #78 合并后的回测（在合并提交的干净检出上；全量、model_check、三个文档守卫、m35 的核对脚本、m1 到 m35 的清单）；入库的验收清单没有重跑（相对 4eedec91 的全部改动只有 m35 和六个文档，清单的第 2 到 12 步不读它们；第 1 步的全量 pytest 读文档，那一步在合并提交上跑过了） | 0.4.7（repo f095e31f） |
| `m37-stage-close-2026-12-12` | PR #79 合并后的回测（在合并提交 `f86ad56a` 的干净检出上；全量、model_check、三个文档守卫、m36 的核对脚本、m1 到 m36 的清单）；K-086 落成文档守卫的先红后绿（六个旧页的「复现」补齐，m23 到 m28 记在测试的表里） | 0.4.7（repo f86ad56a） |
| `m38-stage-merge-2026-12-12` | PR #80 合并后的回测（在合并提交 `7ef6e23e` 的干净检出上；全量、model_check、四个文档守卫、m37 的核对脚本、48 个带清单的目录）；最后一个提交合并之前的整遍；第三次复查 review46-3 和它四条残留的处置 | 0.4.7（repo 7ef6e23e） |
| `m39-merge-81-2026-12-12` | PR #81 合并后的回测（在合并提交 `52ac7fd5` 的干净检出上；全量、model_check、四个文档守卫、m38 的核对脚本、49 个带清单的目录）；它两个提交合并之前的两遍；第二次确认 review46-5 和它五条小处的处置；只读审查 review47-1 和它八条不阻塞的处置 | 0.4.7（repo 52ac7fd5） |
| `m40-merge-82-2026-12-12` | PR #82 合并后的回测（在合并提交 `1add7b5c` 的干净检出上；全量、model_check、四个文档守卫、m39 的核对脚本、50 个带清单的目录）；它三个提交合并之前的三遍；第三个提交的确认 review47-3 和它两条小处的处置；这一笔的只读审查 review48-1 和它七条不阻塞的处置 | 0.4.7（repo 1add7b5c） |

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
