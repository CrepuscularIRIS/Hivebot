# Windows Local 1 验证记录

2026-12-27 · [安装教程](START-HERE.md) · [PR #162](https://github.com/CrepuscularIRIS/Hivebot/pull/162) · [哈希](SHA256SUMS)

**可试用。Windows 真机交叉验收待做。** 无开发者密钥或日用团队数据随包分发。

| 环境与方法 | 结果 | 可复核证据 |
|---|---|---|
| GitHub Actions，Windows runner，代码 `b1ad9fc05` | 通过。校验 ZIP，解压到带空格和 & 的目录，用 cmd 执行 7 个入口各 2 次。替身核对发行版、路径、动作和返回码 | [Windows 日志](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52115590841/job/161148332871) · [替身代码](../../../integrations/windows/windows-test.ps1) |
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
