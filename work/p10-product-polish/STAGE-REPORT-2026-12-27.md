# Hivebot 阶段交付与复盘

**2026 年 12 月 27 日（美东） · Local 3 集成分支 · 研发已暂停**
[两页汇报 PDF](STAGE-REPORT-2026-12-27.pdf) · [GitHub 固定快照](https://github.com/CrepuscularIRIS/Hivebot/tree/d183ee521cb23d8ab1622b6111531e6a5607b241) · [草稿 PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) · [验收记录表](classroom/mvp1-acceptance.md)

**交付结论**　可以在准备好的 Linux 隔离环境演示派工、审批、交付和重启恢复。可把指定分支交给测试人员试装。尚不能承诺 Windows 开箱即用、Rakazo 全量等价或新用户半小时独立完成。暂停时没有合并本分支或为它发版。

## 一分钟汇报稿

Hivebot 最早尝试复现 Grok Bot。后来我们复用了 DS-Bot 的桌面、Chief 和团队工具，把开发重点转到五模型分工、项目记忆、受控电脑操作和跨平台安装。现在可以让团队接任务、把结果写到指定目录，并在重启后找回交付物。我们在 Linux 上连续演示了三遍，最快 93 秒。另一次连续回归跑了 20 轮，第十轮替换引擎进程，5 秒后复核到历史记录，重启后没有重复执行。这批测试使用了可重复的模型回复。真实服务的分工效果和 Windows 安装体验需要单独验收。最重要的复盘是，Windows 自动检查通过也回答不了用户打开程序能否看到聊天、动态和电脑这三个入口。

## 1　交付版本和边界

| 位置 | 暂停时的状态 | 对接手人的意义 |
|---|---|---|
| 主线 | [Local 3 · 0177dd25f](https://github.com/CrepuscularIRIS/Hivebot/tree/0177dd25f9cb81aa95bbd121b85e3df6afe5d04b) | 只拉 main 无法复现本报告里的集成分支增量 |
| 可复核快照 | [第 27 轮 · d183ee521](https://github.com/CrepuscularIRIS/Hivebot/commit/d183ee521cb23d8ab1622b6111531e6a5607b241)，分支 `codex/hivebot-rakazo-parity` | PR 仍为草稿。[CI 三项通过](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52198456166)，未取得本阶段独立签收 |
| 本地工作区 | 第 28 轮有已暂存和未暂存的改动，包括邮件地址处理、测试、安装包和教程 | 未提交。不要用工作区 ZIP 复核第 27 轮校验值。保留原目录，另行检出固定提交 |
| 本次交接 | 本文、同名 PDF 和本地补充记录 | 只整理现有证据，没有重新跑测试。旧报告按各自提交解读 |

[运行基线](PLAN.md)为 DS-Bot 0.4.15（e818174f）、DSH 0.3.0-rc.5、Node 24.24.0、Pstack v1。机器为 Gigabyte Z790 EAGLE AX、i9-14900K，Ubuntu 24.04.5 x64。桌面回归使用本机 OpenAI 兼容测试网关 `litellm/ui-replay` 和隔离 Xvfb。Windows 交付设计为 WSL2 + Ubuntu 24.04 + WSLg。Rakazo 固定参照 ed5775f，增量核查到 e1279b9。核查源码不改变运行基线。

## 2　我们交付了什么

| 环节 | 沿用和集成的内容 | 复核入口 |
|---|---|---|
| 桌面与引擎 | DS-Bot 提供界面主体、Chief、TEAM_TOOLS、群聊与审批。DSH 执行模型和工具请求。当前路径不加载 SuperAgent | [项目沿革](classroom/README.md)、[引擎记录](rc5/README.md) |
| 团队协作 | Hivebot 将 Pstack 与 continual-learning 接入成员分工、群目录和经验复用。Rakazo 提供功能对照 | [派工实测](dispatch/README.md)、[记忆](memory/README.md)、[空间](spaces/README.md) |
| 日常操作 | 在原桌面接入聊天、动态、电脑、工作台与连接器。Hive Desk 允许审批后操作隔离桌面和人工接管 | [侧栏](sidebar/README.md)、[授权与拒绝](agent-cu/README.md)、[连接器](connect-apps/README.md) |
| 近期增量 | 空间邮件支持阅读、标签、草稿和回复。按住说话默认关闭，支持上滑锁定和取消，文本留在草稿等待发送 | [邮件模拟投递](team-mail/README.md)、[语音手势](dictation/README.md) |
| 安装交付 | Hivebot 维护插件适配、安装脚本、Windows 套件、健康检查和回退。DS-Bot 安装包由使用者从上游取得 | [对应提交的安装教程](https://github.com/CrepuscularIRIS/Hivebot/blob/d183ee521cb23d8ab1622b6111531e6a5607b241/work/p10-product-polish/windows-local/START-HERE.md) |

**正式团队的七个成员**　Plan 使用 Kimi K3.1 Pro 写方案。Lead、Scout、Verify 使用 DeepSeek V4.1 Flash 统筹、查证和复验。Build 1 使用 GLM-5.4 开发与测试。Desktop 使用 Hy4.1 Flash 做视觉操作。Expert 使用 MiniMax M4 给第二意见。DeepSeek 与 HY 使用 OpenCode Go，其余三家各用接收者自己的密钥。已有真实派工记录属于相应历史构建，本次回环测试不能证明五条线路当前均可用、计费正确或自动派工质量达标。

## 3　验收证据

| 检查 | 留存结果 | 仍需证明 |
|---|---|---|
| 连续演示 | [97、97、93 秒](dictation/timing.txt)，每遍包含 Chief 交付和桌面操作 | 环境已备好，计时不含首次安装、真实模型排队或新用户学习 |
| 空 HOME、恢复与状态 | [20 轮用时 124.52 秒](dictation/soak.txt)，80 次工具调用。第十轮替换 Host，5.00 秒复核历史，重开核对 20 个房间和文档，无重放 | 真实网关长时负载、Windows 恢复及历史偶发退出原因 |
| 失败保护 | [四类故障](faults/README.md)有 Linux 记录。[升级与回退](dictation/upgrade.txt)覆盖不兼容、构建失败、重试和数据标记 | 安装测试含模拟 WSL。仍需实机检验失败重试、卸载前后差异及数据恢复 |
| 交付物 | [公开检出记录](dictation/public.txt)核对 326 项输入，Linux 模拟 Windows 换行。GitHub 的 Ubuntu、Windows 适配器和 Linux 桌面回归通过 | Windows 用户从零安装、输入法、缩放、通知、左栏和回退 |
| 语音、邮件 | [桌面手势](dictation/desktop.txt)覆盖无模型提示。[离线组件](dictation/gesture.txt)使用模拟录音和识别。[邮件](team-mail/README.md)只投递到模拟器 | 麦克风、识别质量、真实收发与跨端同步 |
| 本地第 28 轮 | [33 次前台点击](mail-review/desktop.txt)覆盖新信缺主题、重复地址、[两位收件人和两位抄送人](mail-review/recipients.png)及退回编辑。四人邮件未发送，单独的回复仅入模拟器一次 | 新建邮件要求主题，回复仍可空主题。本轮没有可归档的完整三遍演示、20 轮回归或 PR 检查结果 |

[功能分组](comparison/TRIAGE.md)与[增量记录](dictation/ledger.txt)合计 96 项。原表 88 项中 78 项有局部证据，补充 8 项均有局部证据。**86 项有局部证据，10 项待核，0 项完整签收**。局部证据可能只覆盖一个平台或一种交互，不能换算为完成率。固定表的 20 条[路由差异](comparison/routes/README.md)及后续 D21、D22 单列。核查版有 95 个 ID，另保留固定项 board。接口名从 550 变为 553，详见[源码差异](dictation/drift.txt)。

待核的十项为其他登录方式、计费、钱包、管理后台、OAuth 回调、消息渠道、公开页面、通话、会议和语音设置。手势测试不覆盖语音设置全流程。

## 4　接手试装和回退

建议在独立 Windows 11 x64 测试环境使用普通 PowerShell。先按固定版教程准备 Git、WSL2、Ubuntu 24.04 非 root 用户和 WSLg。以下命令只适用于新目录，任一步报错就停止。Git 快照固定在第 27 轮。

```powershell
git clone --branch codex/hivebot-rakazo-parity https://github.com/CrepuscularIRIS/Hivebot.git Hivebot-stage27
if ($LASTEXITCODE -ne 0) { throw "Clone failed" }
Set-Location .\Hivebot-stage27
git switch --detach d183ee521cb23d8ab1622b6111531e6a5607b241
if ($LASTEXITCODE -ne 0) { throw "Checkout failed" }
$sha = (Get-FileHash .\downloads\Hivebot-Windows-Local.zip -Algorithm SHA256).Hash
if ($sha -ne '23e2dc6c621e91a50b19f64e1cfb40d2d7b2d72faacd6e592e13c38f3561243f') { throw "Kit mismatch" }
.\Install-Hivebot.cmd
```

1. 安装器可在测试机从 [DS-Bot 官方](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)取得 Linux amd64 包，也可提前下载同名 deb 放到安装入口旁。选 **P** 先看界面。选 **T** 创建正式团队，终端内填写自己的四家凭据，可能产生费用。不要复制开发者环境、密钥或私有聊天。
2. 退出后执行 `wsl -d Ubuntu-24.04 --exec /bin/bash ./integrations/windows/checkout.sh doctor`。核对版本和 `Source matches kit`。运行 `.\Start-Hivebot.cmd`，检查 Chats、Activity、Computer。缺入口时先记提交、来源检查、窗口大小和侧栏状态，再排查启动了哪个实例。
3. 正式验收按[脚本](demo-local/mvp1-demo-script.md)走模型就绪、Chief 开场、建 Bot、选群目录、派工、取得文件和重启复核。预建团队不能代替新建 Bot 验收。始终保留审批，Hive Desk 的 Linux 画面不能证明能操控 Windows 原生窗口。
4. 更新前完全退出，私下备份 Ubuntu 的 `~/.local/share/hivebot-win/`。已有上一成功版本时，把上文 doctor 参数换为 `rollback` 切换程序。首次安装没有上一版。程序回退与数据恢复分开操作。停用保留目录和 WSL 共享依赖，完整卸载仍待核。

## 5　暂停交接和复验顺序

1. **先保全本地改动。** 用 `git status --short`、`git diff` 和 `git diff --cached` 区分暂存、未暂存和新增文件。核对第 28 轮邮件测试、Windows 套件和文档一致性，补齐未完成的回归。禁止拿第 27 轮结果替代。
2. **再验证用户主路径。** 追查[历史桌面异常](live-settings/README.md)，补 Linux 干净机器和真实 Windows 的独立 30 分钟试装、五模型归属、权限、恢复和卸载记录。失败保留截图及去敏日志。
3. **逐项收齐差距。** 对照[逐项表](comparison/FEATURES.md)补齐未核功能、已测功能的失败分支及跨端差异。记录上游变更、使用成本与用户收益。
4. **最后收齐审查和签字。** [规格边界](classroom/spec-boundpoints.md)、[规格问题](classroom/spec-badpoints.md)、[AI 误判日志](classroom/ai-hallucination-log.md)、[补丁表](classroom/mvp1-patch-list.md)和[验收表](classroom/mvp1-acceptance.md)供外组使用。核对 Agent 评审、人工裁决、整改复查。第 6 节由验收方署名。条件满足后再考虑合并、许可核查、正式发布和公开下载复验。
