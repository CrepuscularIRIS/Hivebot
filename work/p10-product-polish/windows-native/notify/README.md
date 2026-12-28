# 验证通知、静音和来电

[前台提醒](../activity/notice.png) · [无系统通知服务](../activity/test-notice.png) · [点击后](../activity/notification-after.png) · [回放日志](../activity/notifications.txt)

- 窗口在前台时切到 Other，收到 Tester 新问题的一条提醒，只显示名称和通用提示。点击后定位到 Tester 的提问。开启减少动效后横幅无入场动画。开启来电后同一问题不会出现第二条提醒。静音后没有来电和提醒，原问题留在聊天。
- 成员提醒使用 DS Bot 的原有判断和 Electron 通知接口，复用 Local 4 的前台横幅和「测试通知」。窗口在后台时请求系统通知，明确失败后再显示窗口内提醒。系统静默拦截时可能没有失败信号，「已请求」不能证明已显示。
- Windows 工作流用一次性托管机测试前台定位、开关、静音和请求反馈。Windows 11 接收者需核对真实桌面和通知中心。请用两名测试成员把窗口切到后台，点入提醒后确认成员正确，移除测试数据。
- Linux 双 Xvfb 验证使用临时会话总线和只接收本次测试通知的 D-Bus 服务。以临时 Tk 窗口获取焦点后，从真实 Electron 收到测试通知。由接收器触发默认操作，原应用打开对应提问。此项没有点击 Windows 的真实系统横幅。

在仓库根目录使用[隔离桌面步骤](../GOAL.md#成员电脑)准备临时 Linux 应用。注意复制补丁后的 app/src/notifications.mjs、main.mjs 和 preload.cjs。需要 Xvfb、Tk、Playwright、dbus-daemon 和 /usr/bin/python3 的 dbus、gi 模块。APP 应指向临时 dsbot 可执行文件，OUT 为临时输出目录。

```sh
bash work/p10-product-polish/quiet-replay/run.sh python -IB integrations/windows-native/notice_smoke.py "$OUT" "$APP"
bash work/p10-product-polish/quiet-replay/run.sh python -IB work/p10-product-polish/windows-native/notify/run.py "$OUT" "$APP"
```

[旧 CI 失败记录](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52373597348/job/161995822214)中，Local 4 听写回放的首次设置引导遮住 Models，后续 20 轮未执行。改为等到具体引导出现再点它的跳过按钮，取消按时间猜测和全局查找 Skip。独立空目录三次执行 `bash work/p10-product-polish/inbox/replay.sh "$LOCAL4_DIR" "$FRESH_OUTPUT" dictation`。未放宽设备拒绝、草稿和重启检查。
