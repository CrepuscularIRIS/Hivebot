# Hive Lab 群派工与成员电脑审批

[操作步骤](../START-HERE.md#在群里派给-desktop) · [Windows 11 核对单](../WIN11-CHECK.md) · [隔离回放日志](linux.txt)

## 一次审批发生在哪里

1. 在群里要求 Lead 把界面复验交给 Desktop。可在群顶部看到等待审批。切到「电脑」，选择 Desktop，再点「进入电脑」。
2. [成员电脑页](crew-member.png)会显示等待应用审批和请求所在群。选择「前往审批 · Hive Lab」后回到[原生审批卡](crew-consent.png)。此时测试模型还没有收到窗口图。拒绝或会话授权均由用户决定。历史截图中的 This time 在[新版](../fullscreen/README.md)标为 This conversation。
3. [审批后的群聊](crew-reply.png)保留原始派工记录。演示的服务回答由脚本生成。检查测试日志里的派工回执、模型收到的图像、目标程序收到的操作，不能仅看聊天内容判定操控成功。

## Windows 实测

[e60b142d1 的 Windows Server 2025 托管回放](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52399078721/job/162082621740) · [日志摘录](windows.txt) · [成员电脑](windows-member.png) · [群内授权](windows-consent.png) · [回到群聊](windows-reply.png)

从安装包构建后实际加载 DSH 实验版 CU，独立窗口、私聊任务和群聊 Desktop 任务均收到 Win32 点击事件。缺包和恢复分别验证了撤权。模型使用回环服务。此记录不替代 Windows 11 上使用自己模型和目标应用的复查。

## 覆盖范围

- 从新建团队的七位成员开始。真实 DS Bot 0.4.15、内嵌 DSH 0.2.2-rc.5、Pstack 和 PTC 执行器。服务地址在临时团队内全部替换为回环服务，模型按脚本响应。Lead 走 DS 路由，Desktop 走 HY 路由。DSH 在 PTC 下只向模型公开 run_code，电脑工具在 tools 上调用。
- 先按进程列出窗口，再按进程和窗口句柄读取测试窗。只允许回环模型接收获批图，检查没有留下永久应用授权。Linux 运行到这里就停止。Windows 托管回放另要求一次后台点击，只有自建 Win32 窗口发回事件才通过。测试机上没有真实用户文档。
- 从群切到成员电脑时，侧栏可能在菜单展开后恢复滚动位置。回归主动触发一次滚动，要求 Desktop 仍可选择。群目录和独立桌面的选项取自群列表。DS Bot 会按群 ID、会话 ID 及历史会话索引同一个群，直接枚举索引会导致重复选项。
- 私聊拒绝、接管和撤权由 control_smoke.py 独立验证。用户机需要另查真实服务是否会选对成员、是否识图和是否完成操作。

## 复验

[Windows 托管脚本](../../../../.github/workflows/windows-native.yml)用 fixture-standard.ps1 -GroupReplay 启动隔离回放。脚本仅用于临时托管机，用户在自己的电脑上可使用安装器的 C 测试及上面的群聊步骤。

在 Linux 使用[原生适配的临时副本](../GOAL.md)。可执行文件和运行时需在 /tmp 外，保持工作区沙箱开启。在仓库根目录运行以下命令，传入该副本的实际路径。依赖包括 Python Playwright、Tk、Xvfb、xdotool、xprop 和 Fluxbox。

```sh
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/crew_smoke.py /tmp/native-shots /path/to/isolated/dsbot
```

回退前先关电脑操控并核对成员的授权记录。退出托盘后按安装指南切回旧构建。切换构建不负责撤销已有应用授权。
