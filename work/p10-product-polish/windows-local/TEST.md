# Windows Local 4 验证记录

Local 4 用 [新构建实测](../local-4/README.md)核对三项导航。Windows 11 实机仍需分别测首次安装与 Local 3 更新。使用同一 WSL 用户检查团队、预览和空间数据，关闭后执行 Doctor，保存版本、来源、屏幕缩放与三页截图。回退后用原安装源诊断旧版。

第 27 轮 Windows 待验。分别从 Git 和 ZIP 安装，查看[听写](../dictation/README.md)开关。用测试账号和无敏感内容的短句，检查 Windows 麦克风授权与撤销、WSLg 输入设备、短按提示、上滑锁定、Esc 取消、切换聊天及重启。冷启动 Hive Desk 时记录首次可操作时间和错误类别。

第 26 轮 Windows 待验。用 Git 和 ZIP 安装后分别打开[空间邮件](../team-mail/README.md)，测试中文输入、缩放、切换邮箱、分别恢复回复和新邮件草稿、关闭后清空。使用隔离的测试服务及邮件模拟器检查一次确认只写入一封，拒绝与掉线不重发。禁止向真实收件人试发。

第 25 轮 Windows 待验。从 Git 与 ZIP 各装一次，核对[快捷键设置](../live-settings/README.md)。检查窗口内标注、中文输入法、Esc、Shift+Esc、重启和关闭。核对 Windows 其他窗口不受影响，保留系统原来的快捷键设置。

第 24 轮 Windows 待验。用临时账号在获授权的隔离环境中录下[反馈核对](../team-feedback/README.md)、返回编辑和确认。核对仅一次入库，复测服务关闭、限流和断线提示，不向生产服务发测试报告。

第 23 轮安装后，还需在 Windows 私聊中分别从提问和回答打开[侧边对话](../side-chat/README.md)，对照主聊天草稿、独立草稿和重启后的入口。只用临时测试数据做标签删除。

第 22 轮在[本机链接](../deep-links/README.md)验证冷启动、剪贴板及草稿恢复。Windows 验收时分别从 Git 和 ZIP 安装，测试关闭和已运行时的 Open-Link.cmd、原窗口复用、跨环境拒绝和回退。记录 Windows、WSL 版本、耗时与截图。cmd.exe 替身和 Linux 实测不能代签。

第 21 轮检查[推荐链接](../team-referral/README.md)界面与主进程。Linux 使用独立 X 剪贴板及两个临时账号核对链接和推荐归属。Windows 仍需验证 WSLg 与系统剪贴板互通、复制权限拒绝、切换空间、取消和重新登录。

第 20 轮新增共享设置入口及主进程模块自检。[Linux 回放](../team-consent/README.md)核对允许、拒绝、撤销和重置。Windows 真机需检查短窗口滚动、切换空间、取消及重启再登录后的状态。

第 19 轮安装检查新增账号模块、设置面板、ZIP 依赖。Linux 空 HOME 已复跑[账号操作](../team-account/README.md)。Windows 仍需分别测试 WSL 私人目录和挂载盘的保存、取消和同名保护，全程使用独立测试账号。

第 18 轮检查[账号选项和服务端认证](../team-auth/README.md)。Linux 实走 26 次点击，另查重设链接过期和旧会话失效。Windows 需核对独立安装后的注册、取消、密码清空、验证后首次登录、邮件链接在默认浏览器的打开与过期提示。

第 17 轮在 Linux 对 308 项安装包、设置入口和桌面分享模块进行检查。[升级及回退](../template-share/upgrade.txt)使用模拟 WSL。Windows 实机仍需核对登录、审核、筛选、创建、撤回和退出后账号隔离。

第 16 轮新增[重复操作检查](../visual-loop/README.md)。Windows 安装检查覆盖保护模块缺失或过旧。真实操作仍需在独立测试桌面核对三次相同操作后拦截、切换目标、交还与重启。

第 15 轮在 Linux 对实际构建和缺失模块样本复测，新增共享登录与审计检查。Windows 实机还需在独立测试组织核对无默认授权、取消无写入、保存新 JSONL、重名不覆盖、卸载与回退。请勿上传原始导出。见[步骤与证据边界](../organization-vault/README.md)。

[组织管理与安装检查](../organization/README.md)核对实际加载的设置文件和主进程模块。旧版本或文件不齐时请重跑同一来源的安装器。Windows 还需复核升级前后能否打开组织页、按角色筛选并安全注销。

[空间成员](../team-members/README.md)的桌面、原生输入和 PostgreSQL 记录来自 Linux。Windows 需用两个自备账号复查邀请、重开、撤权、窄窗和退出。仅包校验、Git 换行和模拟 WSL 均不能替代实机结论。

**旧检出复核**　Windows 风格克隆从旧提交一路快进到 0e8a11283，model-probe/checks.txt 保留 CRLF，原地校验失败。全新检出和导出索引的副本都通过当轮新增的 36 项核验。现在运行 `python -B work/p10-product-polish/windows-local/checkout_eol.py` 会把 Git 暂存区的文件导出到临时目录，再检查两个入口、233 个脚本和 93 份证据。该命令不会修改工作目录。

[启动和图形故障实测](../desktop-recovery/README.md)使用 Linux 私有显示和受管预览空间。Windows 验收另需检查最小化后再次启动、退出时立即启动、更新互斥、任务栏与 WSLg 图形恢复。

[本版构建、桌面、通知与升级验证](../local-3/README.md) · [本版安装包哈希](SHA256SUMS) · [PR #163](https://github.com/CrepuscularIRIS/Hivebot/pull/163)

## 集成分支 Windows 预检 · 2026-12-27

[Windows Git 换行复查](checkout-eol.txt) · 匿名检出 84869fcfa 后，安装器校验通过，独立验收脚本因 CRLF 无法在 Bash 运行。修复后从仓库根目录运行 `python -B work/p10-product-polish/windows-local/checkout_eol.py`，以 core.autocrlf=true 重建脚本和证据并验证。旧检出若仍报 pipefail，请在新目录克隆集成分支。未执行 Windows 图形界面。

[安装器状态机复验](../faults/installer.txt)覆盖版本不符、同版本不同源码、构建失败重试、回退和保留用户资料。使用真实 Linux 文件系统和模拟 WSL 环境，不计入下表 Windows 实机通过数。

[aba4561b1 双平台 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52138091978)通过。另从公开提交重新下载并[核对 Windows 安装源 ZIP](../recovery/rc5/download.txt)。窗口操作和[引擎恢复](../recovery/rc5/README.md)在 Linux 实测，未替代 Windows 实机。

[用量筛选代码 96c05fc77 的双平台 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52133655381)通过。Windows runner 的九个启动入口使用模拟 WSL，不能替代以下整机测试。

| 系统 | 条件 | 结果 |
|---|---|---|
| 项目 Windows 11 镜像 A | QEMU/KVM，4 vCPU、6 GiB，临时 QCOW2 差分盘，复制的 UEFI 和 TPM 状态，断网 | 进入登录界面后提示测试账户密码过期 |
| 项目 Windows 11 镜像 B | 相同 CPU、内存和磁盘隔离，复制该镜像配套 UEFI，断网 | 同一登录提示 |

两次启动都使用当前系统时钟。未更改原镜像或账户。两份截图像素相同，仅保留[一份](preflight-login.png)。验证止于登录前，未读取 WSL 状态，未运行安装，计时和 Windows 验收继续留空。后续使用可正常登录的干净 Windows 11 测试环境，先记录 OS 构建号、机器和虚拟化条件，再按下方真机记录单执行。

## 历史记录 · Local 2

2026-12-27 · [安装教程](START-HERE.md) · [PR #162](https://github.com/CrepuscularIRIS/Hivebot/pull/162) · [历史哈希](https://github.com/CrepuscularIRIS/Hivebot/blob/6083cc93d/work/p10-product-polish/windows-local/SHA256SUMS)

**可试用。Windows 真机交叉验收待做。** 无开发者密钥或日用团队数据随包分发。

## Local 2 · 仓库安装与窗口交互

- **更正**　旧提交 `b1ad9fc05` 的 PowerShell 用例表写错，启动循环执行 0 次。撤回此前「7 个入口均通过」的记录。修正后用计数断言防止空跑。[Windows runner](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52124963039/job/161178273101) 在 `1207e3c6c` 对 ZIP 七个和仓库两个入口各测成功和失败一次，18 次均通过。真实 cmd，模拟 wsl.exe。[脚本](../../../integrations/windows/windows-test.ps1) · [Ubuntu runner](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52124963039/job/161178273364)
- **本地构建**　校验上游 deb，使用固定源码镜像与 npm 缓存。Ubuntu 24.04.5 x64 / Z790 EAGLE AX 从新 ZIP 构建，252 + 476 通过，0 失败，跳过 Windows kernel32 探测 1 项。DSH 核对 381 个包，空 HOME 与重启通过。六条模型路由用模拟请求。[构建、交互与升级摘要](local2.txt)
- **升级模拟**　临时 HOME 的旧版指针、团队标记和新版构建，替换 WSLg 目录检查、系统装包、构建和最终启动，运行 install → doctor → install → rollback。识别旧版、切换、再次安装复用、回退后保留团队。自检只证明资源存在。
- **实际交互**　Linux Xvfb 中打开新版 Electron，Playwright 在空预览点击。确认三项都可见且点击中心未被遮挡，切换聊天、动态、电脑，拖动折叠，隐藏侧栏，在 768、620、390 像素开关抽屉，收到 Hive Desk 实时画面。Chief 眼睛横向读数从 −0.585 到 +0.585，移出和减少动效已验证。未由此推断 Windows 原生窗口可控。

| 检查点 | 画面 |
|---|---|
| 旧版问题 | [窄窗口](narrow-before.png) · [头像列](rail-before.png) |
| Local 2 | [宽窗口](wide.png) · [头像列](rail.png) · [底部导航](narrow.png) · [抽屉](drawer.png) |
| 眼睛随指针移动 | ![左上](look-left.png) ![右下](look-right.png) |

在完成依赖安装的 Linux 测试机上，用已安装 Python Playwright 和 Xvfb 的环境执行[回放脚本](navigation_test.py)。第一个参数指向构建好的应用目录。脚本另建临时 HOME 和显示器。

```bash
python3 work/p10-product-polish/windows-local/navigation_test.py ~/.local/share/hivebot-win/current "$(mktemp -d)"
```

## Local 1 · 历史验证

| 环境与方法 | 结果 | 可复核证据 |
|---|---|---|
| GitHub Actions，Ubuntu runner | 通过。包内容与源码一致，检查 Bash 语法、模拟密钥轮换、取消、锁与既有记录保留 | [Ubuntu 日志](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52115590841/job/161148333309) |
| Ubuntu 24.04.5 x64，Z790 EAGLE AX，Xvfb | 真实上游 deb 构建。252 + 476 通过，0 失败，跳过 Windows kernel32 真探测 1 项。381 个 DSH 包核对通过，空 HOME 和重启通过 | [构建摘要](linux.txt) |
| 新目录、模拟凭据、无真实模型消费 | 七名成员、五个模型、六条提供方路由、Pstack、workspace-write、电脑操控默认关闭。预览与正式团队均打开窗口 | [测试输出](linux.txt) · [分工断言](../../../integrations/windows/team.mjs) |
| 隔离桌面，Playwright 点击页面 | 从 Hive Lab 进入[动态](activity.png)与[电脑](computer.png)，[操控权限默认关](control.png)，开启后[就绪](provider.png)，测试后已关闭。手动[接管](desk.png)看到 960 × 600 画面，结束后回到仅查看 | [带图说明](START-HERE.md) |
| Linux 模拟 WSL 启动流程 | 仅将脚本副本的 `/mnt/wslg` 存在检查换为本地目录，使用外层 Xvfb。Doctor、两次回退和启动成功。未执行 Windows 下的 sudo 装包或 WSLg 输入验证 | [入口](../../../integrations/windows/setup.sh) |

构建使用从上游下载并校验的 deb、固定 Rakazo 本地 Git 镜像和已有 npm 缓存。完整构建后对预览路径、锁释放和凭据输入的修订做了分项复测。使用假值测试配置，截图时将模型地址指向不提供服务的回环端口。本轮未实测新用户付费模型、Windows 桌面驱动、30 分钟首装或 20 轮稳定性。

**本轮发现与修复**　空凭据会让引擎拒绝绑定模型，预览和正式建队已拆开。长路径导致 Electron 的 SingletonSocket 超限，改为独立 HOME 和短临时目录后已打开预览窗口。Doctor 的临时显示曾短暂持有安装锁，关闭继承后连续两次切换成功。

## 真机记录单

接收组记录 Windows 版本与机器型号、`wsl --version`、`wsl -l -v`、ZIP 哈希、下载和安装起止时间。计时包含环境准备、重启和排障。测试前遮住用户名、私有路径、密钥、登录链接及消息内容。

| 项目 | 操作与通过条件 | 证据链接 / 结果 |
|---|---|---|
| S1 环境 | 全新 Windows 11 x64，仅依照教程完成，记录是否在 30 分钟内 | 待验 |
| S2 安装 | Install → P，Doctor 输出版本，预览不要求密钥。重启后仍能打开 | 待验 |
| S3 团队 | Install → T，四家自有密钥，七人分工正确。每个模型各一次真实回复，记录服务商和模型 ID | 待验 |
| S4 主路径 | Lead 开场、派工、动态、结果文件与复验记录，无重复消息。重启检查群记忆 | 待验 |
| S5 操控 | 手动接管并交还，另测 Desktop 获批读取看板、拒绝后无操作、撤销后停用。原生 Windows 应用另列 | 待验 |
| S6 恢复与评审 | 更新失败重试，回退不丢团队。核对 PR 中的评审意见、人工裁决和整改复查 | 待验 |
| S7 签字 | 由独立验收组填写通过、整改或阻塞，列问题和复查日期 | 验收人 ______ 日期 ______ |
