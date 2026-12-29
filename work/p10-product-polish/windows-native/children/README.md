# P1-07 · 在动态页跟踪 DSH 子任务

[Windows 操作步骤](../START-HERE.md#跟踪-dsh-子任务) · [核对单](../WIN11-CHECK.md) · [Linux 结果摘录](linux.txt)

## 回放看点

- [父会话已结束，一项还在运行，另一项失败](children-running.png)。展开「动态」可见标题、执行者、状态和用时。优先显示异常，超过四项可以展开。
- [独立结算](children-settled.png)。ledger 完成后，verify 仍为失败。父会话的回答不能用来判定两个子任务都成功。
- [从 Chief 切到 ledger 的原始会话](children-detail.png)。点 verify 能打开另一份记录，再点「父会话」回到发起人。DS Bot 顶部的 Inactive 指会话当前不活跃，侧栏的 Completed 指最后一次执行成功。
- 退出隔离进程后从同一份测试数据重启，再打开子任务记录。DSH 持久化投影能区分完成与未完成，无法稳定区分失败和中断。冷启动按投影显示，耗时取累计记录。运行时按最近一次激活计时。

## 如何复核

在仓库根目录执行以下命令。Windows 的界面回放按 [CI](../../../../.github/workflows/windows-native.yml) 使用独立测试机，预先从这版套件执行 I，安装 Python Playwright。脚本会创建专用数据目录和回环服务，并终止它启动的测试进程。

```powershell
node --test integrations/windows-native/subagent-state.test.mjs
python -X utf8 -IB integrations/windows-native/subagent_smoke.py native-shots
```

Linux 复验使用相同的原生适配，解压 ZIP，把 renderer.apply 和 pstack.stage 应用到固定版源码与隔离应用副本，重新构建 UI。准备方式见[原生桌面回放](../GOAL.md)。传入临时副本的可执行文件。

```sh
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/subagent_smoke.py /tmp/native-shots /path/to/isolated/dsbot
```

## 证据范围

- DS Bot 0.4.15 和 DSH 0.2.2-rc.5 实际创建、调度和保存子会话。回环模型按脚本发起两次 subagent 调用，一路等待测试释放，另一路返回 HTTP 400。未接入外部供应商。Windows 11 用户机和真实模型须单独核对。
- Hivebot 在原生桌面使用已有的 Classic 子会话目录和执行事件。状态接口不返回正文、错误原文或提示词。最近 512 次不同子会话的激活保存在内存，旧任务回读 DSH 记录。单测覆盖过期事件、重复结束、权限变化、取消、外部任务和无记录的情况。
- 动态页只轮询选中的父会话，运行时约 1.2 秒，空闲约 4 秒。页面隐藏后停止刷新。打开前重新核对父子路径，交给原生会话组件显示。普通 Bot 沿用群内派工，权限和审批保持原样。回退使用[上一构建](../START-HERE.md)，已有子会话仍由 DSH 保存。

## Windows Server 2025 复核

[97d96e111 的原生回放](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52392068277/job/162058876658) · [测试摘录](windows.txt) · [并行时](windows-running.png) · [完成后](windows-settled.png) · [原记录](windows-detail.png)

托管机从 89 文件套件解压安装到自检耗时 21 分 33 秒。DSH 子任务回放用时 27 秒，覆盖一路失败、一路完成、切换和进程重启。模型使用回环响应。另有 [Linux 20 轮回归](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52392068261/job/162058876182)，独立核对重启后的 20 个群和文档。
