# 预览和指点的媒体组件实测

使用固定版 Electron 44.7.0 与安装器实际复制的 native-view.mjs 和 point.mjs。只在一次性 GitHub 托管 Windows 会话和本项目双 Xvfb 隔离环境运行。生产安装包不含本目录。测试使用真实窗口枚举、捕获、像素读取、全屏切换、轨道关闭和显示器裁剪。菜单的选择回调由脚本触发，不替代用户亲自选窗或多显示器实机验收。

[托管机工作流](../../../../.github/workflows/windows-media.yml)只保留验证文字。选择随机标题窗口，检查画面由红转蓝。指点时只在内存里读取测试屏的 PNG 宽高，核对右下角裁剪范围，不上传截图。[Linux 回执](linux.txt)在本项目双 Xvfb 和 Fluxbox 上取得。同版本 Linux Electron 仅在临时副本中以 test.mjs 作为主入口，将两个待测模块放在同级目录并创建空的 profile 文件夹，由 quiet-replay/run.sh 启动。

[Windows Server 2025 托管机回执](windows.txt) · [原始作业 ba6af25bb](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52366627603/job/161971837373)。取消无流，选定的测试窗口从红色变蓝色，退出全屏并结束后视频轨道关闭。拒绝非目标窗口，显示器为 1024 × 768，右下角裁剪未越界。

## 单窗口指点提问

[来源选择](../activity/point-source.png) · [局部图确认](../activity/point-window.png) · [隔离桌面日志](point-window.txt) · [Windows 操作步骤](../START-HERE.md#point-ask)

Rakazo 的 PointAskSettings 提供托盘与快捷键设置。Hivebot 复用 DS Bot 托盘，在已有聊天提供「指点提问」。托盘项调用团队窗口的显示和消息通道，只打开来源选择。没有安装系统级热键。聊天切换和页面隐藏会丢弃未完成的选点。显示器仍用原先的单屏选择与裁剪，窗口使用预览的原生选窗权限和无声视频，只取一帧就关闭轨道。查看局部图时不继续录制。原生附件会暂存到本地团队，直到用户发消息才把图片交给所选模型。不要在真实账号上用私人内容做回放。

在已按 [构建说明](../GOAL.md#套件复测)准备好的临时 Linux 桌面中运行以下命令。不要把登录桌面或日用应用作为回放目标。

```bash
node --test integrations/windows-native/point.test.mjs integrations/windows-native/native-view.test.mjs
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/point_smoke.py /tmp/display-shots /path/to/desktop/dsbot
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/point_window_smoke.py /tmp/window-shots /path/to/desktop/dsbot
```

第一组回放键盘操作显示器菜单，检查取消、重选与草稿。第二组回放选择独立红色窗口，验证来源大于 640 像素、裁剪后宽度 640、视频轨道结束、取消没有图片请求，以及明确发送后测试模型收到的 PNG 与预览画布导出内容相同。仅使用临时团队和本机测试服务。托盘测试使用原生菜单项回调，Windows 的选窗由测试入口严格匹配专用进程标题，不代表人工操作过系统托盘。没有实测物理双屏与混合缩放，也没有调用付费识图服务。

[5e31e625f 在 Windows Server 2025 的实测记录](point-win.txt) · [选择来源](../activity/win-point-source.png) · [单窗口裁剪](../activity/win-point-window.png)。两次取消均未产生附件或识图请求，确认发送后本机接收端只收到一张与预览相符的 PNG。托盘入口由菜单回调触发，仍需人工核对 Windows 11 物理托盘。
