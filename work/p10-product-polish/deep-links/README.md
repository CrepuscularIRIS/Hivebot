# 从本机链接回到指定聊天

2026-12-27 · Local 3 集成分支第 22 轮 · [使用前安装](../windows-local/START-HERE.md) · [功能验收表](../comparison/FEATURES.md)

只适用于这台电脑、当前系统用户下的 Hivebot 本机空间。右键菜单、聊天、设置、审批和弹窗组件来自 DS-Bot。Hivebot 提供本机地址、空间检查、待确认队列、重启交接与启动器。**请勿用这个链接邀请别人或跨设备共享。** 链接含本机目标标识，不含会话内容、文件、凭据或授权。

## 打开、取消与恢复

1. 右键展开侧栏中的 Bot 或群聊，选[复制本机链接](copy.png)。点左上角空间名 → **打开本机链接** → [粘贴](paste.png)。Windows 用户还可在 Git 检出根目录或完整解压目录双击 Open-Link.cmd，按提示粘贴、回车。先用这一版 Install-Hivebot.cmd 更新一次。
2. [核对空间、类型和名称](room.png)。点「打开」[进入群聊](opened.png)。按 Esc 或点取消可留在原地。链接不会代发消息、提交审批或调用电脑操作。使用预览环境时，可用 `hivebot://preview/app?space=main&settings=models` 练习[打开模型设置](settings.png)。Team 使用 team，预览使用 preview。
3. 跨空间时先[确认切换](switch.png)。请结束未完成的工作，处理待审批和待发送附件。桌面重启后[再次核对目标](confirm.png)。第二次取消将停留在已切换的空间。要返回，请从左上角选原空间。首次进入新空间需另配自己的模型凭据。
4. 同一时间只处理一条链接。两分钟内没有确认请重新打开。看到[会话不可用](archived.png)时检查原空间和归档区，确认是自己的聊天后从列表恢复并重新复制。旧版或正在升级时先完成升级。回退请退出程序，在解压目录运行 Rollback.cmd，旧程序可能没有此功能。回退不会撤销空间数据。

## 复核范围

- [三版源码对照](drift.txt)中 [Exact 链接契约](https://github.com/elie222/rakazo/blob/a6cd9c99000dc097a7061678d1a0812106ad5c4b/apps/exact/src/links/web-links.contract) 一致。上游会等账号和聊天列表就绪。这里使用明确的本机环境和空间，检查当前可见聊天，设置只接受白名单。本轮未做系统协议注册、已登录远端选择、外部会话、网页固定链接、移动端、OAuth 或真实 Windows WSLg 验收。**links 仅部分验证。**
- [隔离 Linux Electron 实走](run.txt)使用临时 HOME、两个 Xvfb 显示和回环模型。冷启动[确认](cold.png)，已有窗口通过私有套接字接收，检查主进程 PID、真实剪贴板、拒绝覆盖、错环境、缺失与归档、跨空间往返、原始草稿。只观察人工操作输入和聊天变化，未实测计费模型。另见[安装与回退模拟](upgrade.txt)及[构建、模型路由与负向测试](checks.txt)。原生 Windows kernel32 探测在 Linux 跳过。
- [上游变动及新增八项](../comparison/routes/README.md)单独跟踪。基线见[计划](../PLAN.md)。本轮没有切换 DS-Bot、DSH、模型或权限策略。

## 重放

使用独立构建的 Local 3 应用目录 APP，安装 [Python 依赖](../soak/requirements.txt)和安装器列出的 Linux 桌面依赖。准备空输出目录 OUT。仓库根目录执行以下命令。不要将 APP 指向日用数据目录。

```bash
set -e
p=work/p10-product-polish
node --test integrations/rakazo/{desktop-links,spaces,desktop-recovery}.test.mjs
python3 -B integrations/windows/wake_test.py
python3 -B integrations/rakazo/spaces_test.py
python3 -B integrations/windows/navigation_test.py
python3 -B integrations/windows/navigation.py "$APP"
python3 -B integrations/windows/package.py --check
python3 -IBu "$p/deep-links/desktop.py" "$APP" "$OUT/links"
xvfb-run -a python3 -IB "$p/local-3/upgrade.py" "$APP"
(cd "$p/deep-links" && sha256sum -c SHA256SUMS)
```

[三轮计时演示](timing.txt)分别为 104、100、100 秒。回环模型，自动操作，不能折算为新用户安装时间或独立验收。

## 第一次回归未通过

- [首轮 Windows CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52186973388/job/161377515939) 在 cmd.exe 验证 11 个启动入口各两种退出状态后，功能统计输出中文键触发 UnicodeEncodeError。Linux 用 `PYTHONIOENCODING=cp1252 python3 -B work/p10-product-polish/comparison/verify.py` 复现。统计改为 ASCII 标签与计数，中文台账按 UTF-8 读取。
- [首次 20 轮回放摘录](soak-failed.txt)第 10 轮换 Host 后已恢复，第 19 轮完成后 Playwright 报 Target crashed。故障截图操作也失败，未取得足以归因的原始堆栈。保留本次失败，后续监测浏览器崩溃事件并避免截图异常覆盖首次错误。复跑单独记录，不将本次算作通过。用户日用目录未参与。
- [第二次空 HOME 启动](soak-timeout.txt)已出现团队窗口，首次退出等待 4 秒、终止后又等 8 秒仍超时，未到第 1 轮。该次与临时构建缓存搬移重叠。随后错开搬移和桌面测试，保留相同用例与超时。没有充分证据将前一次渲染器崩溃归因于磁盘或内存。
- [首轮 CI 摘录](ci-first.txt)中 Linux 完成 20 轮与重启核对，接下来的链接桌面未启动。bubblewrap 在隔离网络中配置回环地址失败。CI 现在先运行安装器同款探针，仅在 GitHub 托管且启用用户命名空间限制的 Ubuntu 运行器上，为系统包提供的 /usr/bin/bwrap 加载临时 [AppArmor 应用规则](https://documentation.ubuntu.com/release-notes/24.04/)，重跑探针，子任务结束后卸载。保留原有沙箱、网络隔离和整机策略，安装包无此操作。Windows 的 [eeb470eb7 适配器检查](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52187413382/job/161378924704)已通过。
- [第三次回放](soak.txt)从空 HOME 起步，第 10 轮[恢复引擎](returned.png)，连续交付 20 轮，每轮一个请求、一条回复和一张交付卡。重启后逐一核对 [20 个群](reopened.png)和文件并[打开最后一份文档](document.png)，80 次工具调用无重放，共 158.41 秒。使用 [soak/run.sh](../soak/run.sh) 和回环模型。单次通过不能证明间歇崩溃已消除。
