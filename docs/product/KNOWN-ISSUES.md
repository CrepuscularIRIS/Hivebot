# 已知缺陷与限制

更新到 2026-12-08（第 6 轮），对应 main=8d49caa4，基座 DS-Bot 0.4.7。

怎么读：**归属**写明是 DS-Bot 的（上游，我们不改）还是我们的（插件、安装器、Windows 包、健康检查）。**状态**只有三种：未修、已修（写提交或 PR）、待定（要用户拍板）。每条给出处，没有出处的观察不写进来。

## 一、还没修的（归我们）

| 编号 | 现象 | 影响 | 状态 | 出处 |
|---|---|---|---|---|
| K-010 | 插件自带的两个中文 Agent preset（「dsh-superagent 执行器」等）出现在用户的 Settings → Agent presets 页和每个 Bot 的下拉里；写着「不供手动选择」，却有「Set as new task default」。Bot 详情面板的 Agent preset 下拉还有文字重叠、裁切（成因未确认是不是这两个长名字造成的） | 用户会看到一个选了也没用的预设；观感和原生不一致 | 未修 | [走查 0.4.7](../../work/p10-product-polish/evidence/product-audit-047-2026-12-08/REPORT.md) N04、N05 |
| K-011 | 插件在 Plugins 页和 Engine diagnostics 里叫「Superagent」，描述还是「Watch one GitHub repository…」，没有版本号 | 用户不知道装的是什么、是哪一版 | 未修 | 同上 N10；0.3.8 走查 F07 |
| K-012 | `health-check.sh` 的 `[1/4 引擎] processes=N` 数的是全机的引擎进程，不是这个数据目录的 | 机器上还有别的 DS-Bot 时读数偏大（只影响这一行的数字，判定用的是端口和编排面） | 未修 | 同上 N11；0.3.8 走查 F12 |
| K-013 | SuperAgent 在 DS-Bot 里现在只记账：界面上看不到它做了什么，主路径里它没有任何存在感 | 「插件做的事在界面上看得见」这条验收还没达标 | 待定（三个方向：只记账加只读面板 / 给 Chief 一小组兜底工具默认关 / 都要） | 0.3.8 走查 F08；0.4.7 走查「主路径零插件卡片」；PLAN §6 |
| K-014 | 第 3 轮起的改动都没有经过独立审查：这个会话的审查通道在第 4 轮超时后被判为已用过，上一目标遗留的 12 条未核实项还挂在台账上 | 结论只有作者自己的实测和变异测试背书 | 待定（换新会话再派，或用户侧安排人复核） | work/LOG.md 第 4、5 轮；PLAN §6 |
| K-015 | Windows 增强包没在 Windows 上跑过：等价验证用的是 Linux 上的 pwsh 7.4.6；目标机的 PowerShell 5.1、注册表找安装目录、`DS Bot.exe` 以 Node 模式跑合并脚本都没验 | Windows 上可能装不上或行为不同 | 未修（排在 M4，需要 Windows 虚拟机） | work/p10-product-polish/evidence/m1-win-package-2026-12-08/README.md |
| K-016 | 模型的 key 靠环境变量 `DSH_LITELLM_API_KEY`。桌面启动的 DS-Bot 看不到它时，首屏只有「Sign in to DeepSeek / Open settings…」，没有任何提示；安装器现在会在结尾提示，但界面里仍然没有 | 第一次用最容易卡住的一步 | 未修（界面内提示做不到，只能靠文档） | 0.3.8 走查 F03；0.4.7 走查 N03；scripts/dsbot-provision/README.md 环境地雷 |
| K-017 | 实证用的是本机私有网关（127.0.0.1:4001）；验收方自带环境时要换成他们自己的 OpenAI 兼容网关和模型，这条路没有走过。首次安装还需要联网构建（仓库里没带构建产物时），外网中断会报 `ERR_PNPM_MINIMUM_RELEASE_AGE_VIOLATION` | 别人照教程自装时可能卡在网关或构建 | 未修 | 安装器 README 排障表；work/LOG.md |
| K-018 | 被 0.4.7 写过的数据目录换回 0.3.8 没有实测 | 回退只能回到「升级前备份」那个目录 | 未修 | 安装器 README「升级 DS-Bot」 |

## 二、还没修的（归 DS-Bot，演示和验收时要绕开或说明）

| 编号 | 现象 | 出处 |
|---|---|---|
| K-020 | 群里同时 @ 两个 Bot，实际是一个做完另一个才开始；Chief 作为群管理员全程不发言 | 走查 0.4.7 N01 |
| K-021 | 第一次启动的隐私框里「Anonymous usage statistics」默认开，点 Continue 当即发一次匿名日活上报（随机 ID、版本、系统、Bot 数量档位、用了哪些内置功能）；不想参与要点「Turn all off」 | 走查 0.4.7 N02；安装器 README 第 1 步 |
| K-022 | Chief 建一个 Bot 要 85 秒；手动建 Bot 点 Create 后右侧直接弹出这个 Bot 的 Settings；建群必须先点 Make admin、成员列表会重排、群没有名字；Settings 第一次打开的 5 步引导气泡挡点击；Models 页的「Local agents」扫的是真实机器的 PATH | 走查 0.4.7 N06、N07、N08、N09、N12 |
| K-023 | 引擎重启后 DS-Bot 自动续跑被打断的 turn（往会话里插一句「DeepSeek Harness restarted while you were working on this…」）；同一个 TEAM_TOOLS turn 被重启打断 3 次后不再自动续跑。在一个 10 分钟内被重启 6 次的数据目录上，Chief 仍能正常回答，但 `/new-part` 一直被拒（「Wait for the current turn to finish before starting a new part」），原因没有查 | work/p10-product-polish/evidence/m3-startup-convergence-2026-12-08/README.md |
| K-024 | 每个 Bot 一条连续会话：它忙着时，后发的话先排队，等这一轮说完才进会话 | 同上（startup-race） |
| K-025 | 0.3.8 上看到、0.4.7 上没有复测的两条：Bot 没资料时会编日期；要求回一行却回两行 | 0.3.8 走查 F11 |

## 三、已经修掉的（留档）

| 编号 | 现象 | 修在 |
|---|---|---|
| K-001 | 插件把 Chief 和 worker 的会话设成 `danger-full-access`：工作区外写文件不提示 | PR #5（63e56e27） |
| K-002 | 引擎重启后插件把 Chief 当成自己的会话来装饰：系统提示从 19.8K 字的原生内容换成 41.9K 字的插件提示，16 个工具被收走 | PR #10（a8376d5c） |
| K-003 | 你在 Chief 对话里发的第一句话就让插件往会话里投一张 candidate 卡 | PR #10 |
| K-004 | 重跑安装器不更新已经装着的插件文件（pnpm 把 file: 依赖当成已满足） | PR #7（a1e97e95） |
| K-005 | 先装增强包再第一次启动时，插件最长 60 秒绑不到 Chief（实测 57.8 秒） | PR #13（8d49caa4），现在 259 毫秒 |
| K-006 | 升级或崩溃后，上一进程留下的进行中评估要等 120 秒才重判 | PR #13，现在 44 毫秒 |
| K-007 | `health-check.sh` 在引擎刚起来时、以及 Chief 换过一段之后误报「绑定漂移」 | PR #13 |
| K-008 | 安装器结尾不提 `DSH_LITELLM_API_KEY` | PR #7 |
| K-009 | 0.3.8 每次启动都弹更新框、焦点还在 Download 上 | 换到 0.4.7 后不存在 |

## 四、说明

- 「已修」的依据是作者自己的实测加变异测试（把修复拿掉，判据必须变红），没有第二家人复核过（见 K-014）。
- 这份清单随每轮更新；演示脚本里对 K-021、K-022、K-023 要有对应的说法或绕法。
