# Hivebot 规格说明（SPEC）

**当前集成版 · Hivebot Local 3**　DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack v1。SuperAgent 已从当前路径移除。见[规格、来源和验收边界](../../work/p10-product-polish/classroom/spec-boundpoints.md)和[交叉验收记录表](../../work/p10-product-polish/classroom/mvp1-acceptance.md)。

## 历史记录 · DS-Bot 0.4.7 及更早版本

以下版本号、结论和限制仅适用于相应历史提交。

> **状态：草稿**（2026-12-08 第 13 轮起草，随每轮更新）。验收项以 `work/p10-product-polish/PLAN.md` §1 为准；本文第 6 节是它的摘录，两者不一致时以 PLAN 为准，并回来改这里。哪些验收过了、证据在哪，见 `docs/product/ACCEPTANCE.md`；已知缺陷见 `docs/product/KNOWN-ISSUES.md`。
>
> **版本行**（本套文档共用；任何一份的版本行和这里不同，以最新的为准）：
> 基座 DS-Bot **0.4.7**（AppImage sha256 `9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0`）· 内嵌 DSH **0.2.2-rc.5** · 插件 dsh-superagent **0.1.0** · 安装器与脚本：仓库 `main`（提交号记在 ACCEPTANCE.md 表头）。

## 1. 这是什么

Hivebot 是一个装在别人机器上的「开箱即用的桌面 AI bot 团队」：使用者从上游下载 [DS-Bot](https://github.com/Fei-Craft/DS-Bot)（一个独立的 Electron AppImage，自带固定版本的 DSH），再由我们的安装器把 **模型路由**和 **SuperAgent 插件**并进它的配置。装好之后打开 DS-Bot，给主 bot Chief 选一个模型，就能让 Chief 带着 worker bot 干活：建 bot、群里 @ 派活、拿结果。

它**不是**一个新的桌面应用：界面、Chief、worker、多 bot 编排、会话与权限都是 DS-Bot 的。我们做的是让这套东西在一个私有的 OpenAI 兼容网关上能用、装得上、撤得掉、出了问题查得清。

## 2. 来源：哪些是 DS-Bot 的，哪些是我们的

对外表述、演示口径、验收表都按下表标注。没标来源的句子，默认是在描述 DS-Bot 的行为。

| 部分 | 来源 | 说明 |
|---|---|---|
| 桌面应用、会话界面、侧栏、设置与插件页 | DS-Bot | AppImage，Apache-2.0（2026-12-08 核实） |
| 主 bot Chief、worker bot（如 TEAM_TOOLS）、建 bot / 群聊 / 派活 | DS-Bot | 多 bot 编排由 DS-Bot 原生的 TEAM_TOOLS 提供 |
| 开场白（kickoff）、重启后「Picked up its work after a restart」、崩溃后的 Try again、Paused delegation 卡片 | DS-Bot | 我们只写说明和判据，不改行为 |
| 会话权限、沙箱、审批 | DS-Bot（DSH） | 插件不设权限（第 4 节 FR-6） |
| SuperAgent 插件（dsh-superagent） | Hivebot | `app/superagent/`；现在只监听并记账（FR-5） |
| 安装器（provision / uninstall / runtime）、补丁合并、安装记录、版本清单 | Hivebot | `scripts/dsbot-provision/` |
| 健康检查、模型链路自检 | Hivebot | `scripts/health-check.sh`、`scripts/model-check.sh` |
| Windows 增强包（setup.bat、install.ps1、uninstall.ps1） | Hivebot | `scripts/win-package/`；包里带上游的官方安装器，分发前核实许可证 |
| 回归与判据脚本 | Hivebot | `scripts/fresh-boot.sh` 及 `work/p10-product-polish/evidence/*/scripts/` |

## 3. 运行形态

使用者机器上（Linux x64，路径以 `$HOME` 为例；安装器的第一个参数就是它，下文叫 home）：

| 位置 | 内容 | 谁写的 |
|---|---|---|
| DS-Bot AppImage（任意路径） | Electron 壳、内嵌 DSH、自带的 node v24.21.0 / pnpm 11.7.0 / yaml | 使用者从上游下载 |
| `<home>/.ds-bot/profiles/ds-bot/` | DS-Bot 的 profile：`cordis.yml`、`cordis.patch.yml`、`package.json`、`node_modules/` | DS-Bot 首启建骨架；安装器并入三项并装插件 |
| 同上 `node_modules/dsh-superagent` | 插件的已装副本 | 安装器（整份换入并核对摘要） |
| `<home>/.ds-bot/superagent-src/` | 插件源码的暂存副本 | 安装器 |
| `<home>/.ds-bot/superagent-state/` | 插件的状态库（`orchestrator.sqlite` 等） | 插件运行时 |
| `<home>/.ds-bot/profiles/ds-bot/.hivebot-install.json` | 安装记录：装的时候 DS-Bot 是哪个版本、验证过没有、插件摘要、来源 | 安装器 |
| `<home>/.ds-bot/profiles/ds-bot/cordis.patch.yml.pre-hivebot` | 接入前 `cordis.patch.yml` 的备份 | 安装器（第一次接入时） |
| `<home>/.ds-bot/profiles/ds-bot/package.json.pre-hivebot` | 接入前 `package.json` 的原件备份（撤销时逐字节放回；你接入后改过别的条目则保留并留档） | 安装器（第一次接入时，Linux） |
| `<home>/.ds-bot/bot/`、`<home>/.ds-bot/sessions/` | bot 身份、会话记录、团队工作区 | DS-Bot |

安装器并入 `cordis.patch.yml` 的只有三项：模型路由（provider `litellm`，`apiKeyEnv: DSH_LITELLM_API_KEY`）、默认模型（`agent-default-model`）、插件的 `stateDir` / `dataDir`。这个文件 DS-Bot 自己也在写（设置界面、插件启停），所以安装器只做条目级合并，不整份覆盖。

## 4. 功能需求

每条后面的「验收」指向第 6 节。标 **[DS-Bot]** 的是基座自带的行为，我们只保证不破坏它并写进说明。

| 编号 | 需求 | 来源 | 验收 |
|---|---|---|---|
| FR-1 安装 | `scripts/dsbot-provision/provision.sh <home> --appimage <AppImage>` 一次做完：①并入上述三项（原文件备份）②把插件装进 profile ③注册进 `package.json` 的 `dsh.profile.bundles` ④核对 DS-Bot 的版本 ⑤写安装记录。输出里给出下一步。DS-Bot 没带 `--appimage` / `--app-dir` 时用 PATH 上的 node / pnpm | Hivebot | AC-1、AC-7 |
| FR-2 版本门槛 | 版本不在 `verified-versions.txt`（现为 0.3.8、0.4.7）里就停下，数据目录一个字节不动，退出码 2，并说明两条出路；读不到版本时不拦、如实说明，记录写 unknown。显式放行：`--allow-unverified`（Windows：`-AllowUnverified`） | Hivebot | AC-5（基座版本不符） |
| FR-3 运行中拒绝 | DS-Bot 正在这个 home 上运行时，安装和撤销都拒绝 | Hivebot | AC-1 |
| FR-4 可重试、可升级 | 安装失败后重跑是安全的；重跑会把已装的插件文件更新成当前源码的构建并核对摘要（`up to date` 表示已是最新）；源码比构建新时自动重建 | Hivebot | AC-5、AC-6 |
| FR-5 模型就绪 | 装好并启动后，Chief 首屏出现「glm-5.3-flash · LiteLLM (local)」按钮；前提是 DS-Bot 进程看得到环境变量 `DSH_LITELLM_API_KEY`（key 只经环境变量传给进程，安装器不把它写进任何文件）。默认网关 `http://127.0.0.1:4001/v1`、模型 `glm-5.3-flash`，可用 `--base-url` / `--model` 改 | Hivebot | AC-1 |
| FR-6 插件只监听 | 插件盯住 Chief 的会话（Chief 出现后自动发现并绑定），对每条人类消息记一个 trigger 和一个判定（ignore / watchOnly）；不往 Chief 的对话里投消息，不替 Chief 派活，不设任何会话的权限；也不在 DS-Bot 的会话库里自建任何主会话——Chief 出现前的那段空窗里也不建（第 17 轮，K-040）。状态经 `/orchestrator/api/state` 可读 | Hivebot | AC-2、AC-4、AC-6 |
| FR-7 撤销 | `uninstall.sh <home>`：patch 里只摘掉安装器写的那些键（接入前就有的值按备份放回，使用者后来在设置界面里做的改动照留）、去掉 bundle 注册与依赖、删插件与源副本、删安装记录；没有别的依赖时清掉 `node_modules` 和 `pnpm-lock.yaml`。插件状态默认保留，`--purge-state` 才删 | Hivebot | AC-6、AC-7 |
| FR-8 健康检查 | `health-check.sh` 不依赖 node，依次读：安装版本与运行版本是否一致、引擎端口、web、Chief、SuperAgent（是否就绪、绑定是否一致）、会话权限是否等于 profile 默认；末行 `RESULT:` | Hivebot | AC-2、AC-4 |
| FR-9 模型链路自检 | `model-check.sh` 一条命令分清：网关停了、key 不对、网关上没有这个模型 | Hivebot | AC-5 |
| FR-10 Windows 增强包 | 官方安装器加 overlay，`setup.bat` 一键；安装、合并、撤销、版本门槛、安装记录与 Linux 同一套语义 | Hivebot | AC-7 |
| FR-11 崩溃与重启 **[DS-Bot]** | 引擎崩溃后启动窗口给失败页，点 Try again 约 2 秒恢复；被打断的委派显示 Paused delegation 卡片，点 Continue 继续（任务从头重做，K-033）。我们负责把这些写进说明并做成判据 | DS-Bot | AC-5 |
| FR-12 等 bot 干活时看得出在忙 **[DS-Bot]** | worker 等后台任务时侧栏写「On it…」，会话页有带计时的状态行和停止键 | DS-Bot | —（第 12 轮复核） |

## 5. 非功能需求

| 编号 | 需求 | 怎么验 |
|---|---|---|
| NFR-1 凭证 | key 不落盘、不进仓库、不进日志和证据；证据入库前做密钥扫描 | 每个证据目录的扫描记录 |
| NFR-2 最小改动 | 只动第 3 节表里标「安装器」「插件运行时」的位置；不改 DS-Bot 的其它配置条目 | AC-6 |
| NFR-3 权限 | 插件不给会话设权限；旧版本留下的全权在升级后收回 | AC-4（含负向变异） |
| NFR-4 可重放 | 主路径回归每次合并都跑；回归输出写明被测的 DS-Bot 版本，不是基线版本就拒绝出结论 | AC-5 |
| NFR-5 上手时间 | 从「空 home、还没下载安装包」到「主路径拿到结果」不超过 30 分钟，不需要我们在旁边 | AC-1 |
| NFR-6 平台 | Linux x64 桌面；Windows 与 Linux 同一套语义 | AC-7 |
| NFR-7 许可证 | 对外分发任何 DS-Bot 文件之前核实许可证和 NOTICE；演示数据用合成 key | 发布前核对 |

## 6. 验收标准（摘自 PLAN §1）

| 编号 | 通过的含义 |
|---|---|
| AC-1 干净安装 | 空 home 起、到主路径拿到结果止，不超过 30 分钟；每步打时间戳；key 不靠人工 export |
| AC-2 主路径零回灌 | Chief 会话里插件投进来的消息数 = 0；每条 trigger 恰好一个判定且都是 ignore / watchOnly；重启后 Chief 用的仍是 DS-Bot 原生系统提示与工具 |
| AC-3 插件看得见 | 界面上有三个能做 DOM 加文本断言的锚点，改一次状态接口界面跟着变 |
| AC-4 最小权限 | 运行时沙箱模式与审批策略成对读，等于 profile 默认；把权限设置加回去，判据必须变红 |
| AC-5 稳 | 回归每次合并都跑且通过；20 个主路径单元跨轮转与重启零退化；四种故障各有界面反馈和恢复办法 |
| AC-6 卸载逐字节还原 | 首启清单 A = 卸载后清单 B（DS-Bot 自己的会话数据除外） |
| AC-7 Windows | 与 Linux 同一套语义；虚拟机里干净安装实走留证 |
| AC-8 演示 | 计时版演示脚本在全新 home 上连跑 3 遍，各自退出码 0，没有人工步骤 |
| AC-9 文档 | 六份文档齐备、版本行一致；来源标注可查 |
| AC-10 独立复核 | 关键验收项至少一次由非执行者按脚本复跑并署名 |

## 7. 约束与假设

- 依赖：一个 OpenAI 兼容网关及其 key；能访问 npm registry（第一次安装要构建插件，除非仓库里已有构建产物）；Linux x64。
- 基线：本套文档的结论只在版本行写的那组基座上成立；换基座要单独一轮并留证，旧证据作废。
- 上游在持续发版（0.4.7 之后一周内又发了 0.4.8）。默认不跟；是否跟进按「用户可见收益对比升级成本」单独决定。

## 8. 不在范围内

- 自建的 Grok Bot 复刻界面（B1 到 B45）：2026-11-20 起封存，仓库里的 `app/ui`、`app/sdk`、`docs/README.md` 描述的是那套旧东西，不属于本产品的交付面。
- 手机联通（`scripts/phone-link/`）等其它任务线。
- 重做 DS-Bot 已有的功能（界面、编排、权限、会话）。

## 9. 术语

| 词 | 意思 |
|---|---|
| DSH | DeepSeek Harness：DS-Bot 内嵌的 agent 运行时（cordis 插件体系） |
| home | 安装器作用的目录（`$HOME`）；DS-Bot 的数据在 `<home>/.ds-bot/` |
| profile | DS-Bot 的配置目录 `<home>/.ds-bot/profiles/ds-bot/`，插件装在这里 |
| Chief | DS-Bot 的主 bot（state.json 的 mainBotIds） |
| worker | 被派活的 bot（如 TEAM_TOOLS），由 DS-Bot 的团队工具调度 |
| 主路径 | 启动 → 模型就绪 → Chief 开场 → 建 bot → 群聊派活 → 拿到结果 |
| 基线四元组 | DS-Bot 的 AppImage sha256、内嵌 DSH 版本、pnpm 版本、操作系统与机器 |

## 10. 还没定的

- AC-3 的三个界面锚点没有定稿：插件现在只记账，界面上看不到它做了什么（等用户在 PLAN §6 的 A / B / C 里拍板）。
- AC-6「逐字节还原」的口径：撤销保留使用者在接入之后于 DS-Bot 设置界面里做的改动（见 FR-7），所以清单 A 等于清单 B 只在「安装 → 操作 → 卸载」期间没有改过 DS-Bot 设置时成立；验收脚本要按这个口径写，并在证据里写明。安装器和插件自己留下的东西都算在内：撤销后 `sessions/`、`storages/` 下不该多出任何东西（第 17 轮起 R3b 计分）。
- 文档集的「版本号」现在用第 0 节的版本行（基线四元组加提交号）；要不要给安装器单独定版本号，冻结前再定。
- Windows 的验收（AC-7）要在真机或虚拟机上做，目前只有 Linux 上用 PowerShell 的等价验证。
