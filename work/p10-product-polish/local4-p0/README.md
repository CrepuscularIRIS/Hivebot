# Local 4 · 两项 P0 复核

2026-12-27（纽约） · [PR #165](https://github.com/CrepuscularIRIS/Hivebot/pull/165) · [安装教程](../windows-local/START-HERE.md) · [后续 TODO](../TODO.md)

沿用 [PLAN](../PLAN.md) 的 DS-Bot 0.4.15、DSH 0.3.0-rc.5、内嵌 Node 24.24.0 和 Rakazo ed5775f。沿用 Local 4 桌面构建，更新 Windows 安装检查、独立窗口工具与凭据录入。DS-Bot 提供会话、群聊和工具执行，Hivebot 负责套件、派工规则适配、检查与回放。本轮不修改日用团队，不恢复 SuperAgent。

## P0 一　Windows 安装与电脑操控

| 检查 | 可复核结果 | 边界 |
|---|---|---|
| Git 和 ZIP | [套件记录](health.txt)含 329 项、SHA-256 和源标识 `a029ff1005f7`。Git 入口校验解压前的本地副本，损坏样本在执行前被拒绝 | 检测同一提交内的混用和损坏。下载者仍需核对来源 |
| 安装、升级、回退 | [隔离回放](desktop.txt)覆盖候选缺 Node、构建失败、保留旧版、重试、回退和 Doctor 运行实际 Node | Linux 下模拟 WSL，系统安装和 sudo 使用替身 |
| Windows 原生窗口 | [Windows Server 2025 日志](windows.txt)及[对应运行](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52208045355/job/161445083031)记录了 300×300 合成窗口的颜色检查、错误进程和关闭窗口拒绝。另有 11 个启动器 × 2 种退出状态 | 此次 CI 对应 b09e141b2，窗口代码相同。启动器用模拟 WSL。未验桌面选窗和 WSLg 跨系统粘贴 |
| 桌面稳定性 | [Hive Desk 截图](desk.png)与[图形恢复截图](graphics.png)。实点聊天、动态、电脑、窄屏抽屉，重复启动唤回同一窗口。连续三次终止测试 GPU 子进程，自动重开一次，保留草稿，再启动仍使用软件渲染 | Linux 临时 HOME 与 Xvfb，使用模拟模型。GPU 子进程与 DSH 引擎的恢复分别验收 |

可选入口 **Window-Hivebot.cmd** 只在本地选定单个原生主窗口并预览，确认后才复制到系统剪贴板。回到目标会话自行粘贴并检查附件。取消用 Esc。不会自动发送或授予 Bot 全局键鼠权限。Windows 脚本策略、黑屏、剪贴板历史与敏感内容注意事项见教程。

本机两份 Windows 测试镜像均停在账户密码过期界面，没有可用的 Windows 自托管 runner。未修改账户或系统设置。干净 Windows 11 安装计时、原生窗口授权操作、20 轮稳定性和外组签收仍待完成。

## P0 二　模型派工、插件和用量归属

Linux 两份独立空白 Hive Lab，均用正式安装配置及本机接收人持有的密钥。通过原生 DS-Bot Host 发起实际请求，未连接日用会话。未提交凭据、原始日志或聊天数据库。两组测试分开统计。

| 成员 | 模型与预设服务商 | 本次结果 |
|---|---|---|
| Scout，Lead，Verify | DeepSeek V4.1 Flash，OpenCode Go | Scout 私聊成功。Lead 编排和汇总，Verify 独立复验 |
| Plan | Kimi K3.1 Pro，Kimi Coding | 提交方案 |
| Expert | MiniMax M4，MiniMax 直连 | 独立提交第二意见，本次有输出，未代派 |
| Build 1 | GLM-5.4，智谱直连 | 交付按钮名称校验函数 |
| Desktop | HY 4.1 Flash，OpenCode Go | 私聊两条 turn 调用记录，其中一次零输出，最终成功。本次纯文字群任务没有调用 Desktop |

[五路私聊](private.txt)按会话 ID 匹配最终 Bot 回复与用量表，只统计 turn。五个模型均回复 HIVE_OK。[群派工](group.txt)记录一条请求，Plan 与 Expert 并行，随后 Build 1、Verify、Lead。四个阶段有证据，五张卡都有结果，四张成员卡均绑定回报，无多余卡。目标运行 345 秒，用户发出请求至最终回复 420 秒。该耗时只代表本次样本。人工核对后将交付函数写入[独立测试](button.test.mjs)，13 个边界输入通过。

第一次派工把临时程序放在 /dev/shm，bubblewrap 的私有 /dev 遮住了 Node。两次工具启动失败后出现提权请求，未批准，终止该测试。改用常规用户目录重新建队，权限仍为 workspace-write，9 条有显式权限的会话记录均保留 ask。安装和 Doctor 增加沙箱内 Node 检查。首次恢复回放还发现旧断言依赖英文句首大写，现核对拒绝退出码和完整关键短语。

Pstack 阶段门槛与群记忆限制共存，本次没有新增群长期记忆。删除一条成员回报的测试副本被拒绝。另见[既有记忆隔离、限额和指点提问复验](../dispatch/README.md)。这不能覆盖所有插件组合或证明每次派工均成功。

服务商由本次预设路由和本地用量记录核对。更换密钥时跨服务商复用同一值会在写入前被拒绝，包含保留的备用槽。同一 OpenCode Go 账号允许 DS 与 HY 共用。不同值填反仍可能出错。本次未取得服务商账单，未确定此前套餐耗尽原因。M4 直连成功不改变[旧记录](../dispatch/receipts.txt)中限额失败的事实。

## 复跑

在仓库根目录，APP 指向[已装配的测试应用](../../../integrations/windows/README.md)，路径位于普通 Ubuntu 用户目录。需 Node 24、PyYAML、Playwright 以及 Xvfb 环境。仅在独立测试机运行恢复脚本。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
python3 -B integrations/windows/package.py --check
python3 -B integrations/windows/checkout_test.py
python3 -B integrations/windows/keys_test.py
node integrations/rakazo/wish/check-routes.mjs "$APP"
node --test integrations/rakazo/{team-routing,pstack-policy,usage-routes,desktop-recovery,local-delivery}.test.mjs "$p/local4-p0/button.test.mjs"
python3 -IBu "$p/windows-local/navigation_test.py" "$APP" "$out/nav"
bash "$p/quiet-replay/run.sh" python -uB "$p/local-3/upgrade.py" "$APP"
bash "$p/quiet-replay/run.sh" python -uB "$p/desktop-recovery/desktop.py" "$APP" "$out/recovery"
(cd "$p/local4-p0" && sha256sum -c SHA256SUMS)
```

Windows PowerShell 运行 `.\integrations\windows\window-test.ps1`，仅验证自建窗口。真实模型另需两个独立测试 HOME，使用自己的密钥，会产生用量。第一份分别向 Scout、Plan、Build 1、Expert、Desktop 发送「模型线路验收，请只回复 HIVE_OK，不委派任务，不调用工具。」第二份只在 Hive Lab 发一次下列文字。

> 请用 Pstack 分阶段派工完成小型验收。第一阶段由方案与顾问分别独立给出一个空状态中文按钮名及理由，限 15 字。第二阶段让开发成员写一个仅接受非空按钮名的 JS 单行函数，复验成员核对边界和文案后再总结。每项按阶段开卡并回报。只需文字回复，不操作电脑，不读写文件，不开外部工具。不存入记忆。

待团队空闲、退出程序后执行。检查器只读测试 HOME 中 .ds-bot 下的记录。阶段结构、产物和耗时可能随模型回答变化。

```bash
python3 -IB work/p10-product-polish/local4-p0/audit.py private "$PRIVATE_HOME"
python3 -IB work/p10-product-polish/local4-p0/audit.py group "$GROUP_HOME"
```
