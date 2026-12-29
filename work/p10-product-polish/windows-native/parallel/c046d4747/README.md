# Hivebot Windows Native · c046d4747 验证结果

2026-12-29 · [PR #169](https://github.com/CrepuscularIRIS/Hivebot/pull/169) · [逐项复验和限制](https://github.com/CrepuscularIRIS/Hivebot/blob/c046d4747/work/p10-product-polish/windows-native/parallel/README.md) · [Windows 11 核对单](https://github.com/CrepuscularIRIS/Hivebot/blob/c046d4747/work/p10-product-polish/windows-native/WIN11-CHECK.md)

**提交 c046d4747 的 6 项托管检查全部成功。** 这份记录在 CI 完成后导出。只含测试证据。安装程序请单独下载 [Hivebot-Windows-Native.zip](https://github.com/CrepuscularIRIS/Hivebot/raw/c046d4747f72377c15ca2648555f3ec6856ce18f/downloads/Hivebot-Windows-Native.zip)。

| 证据 | 观察到的结果 |
|---|---|
| [Windows Native 和驱动](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52561225753) | Windows Server 2025。安装加自检用时 26 分 59 秒，未计入依赖准备。DS Bot 0.4.15、DSH 0.2.2-rc.5、CUA 0.28.0。首次拒绝没返回图像，审批后桌面成员点击 Win32 测试窗。群回复与窗口回执相符。|
| [窗口预览](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52561225737) | 取消后无视频流。同一窗口从红色变成蓝色，视频流无声音。|
| [双平台适配和连续交付](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52561225769) | Ubuntu、Windows 各一项适配，另有 Linux 回环模型的 20 轮交付。重启后 20 个群和文档都在，共 80 次工具调用，无重放。双来宾审批、WebKit 浏览器和独立笔记读回成功。|
| [托管记录](hosted.txt) | 按作业保留带时间的成功行。应用内通知与系统横幅分开验收。|
| [本地记录](linux.txt) | 最终适配代码在独立 HOME 和 Xvfb 下运行 18 组，含英文与中文电脑操控、DSH 本地语音识别。另有 79 项 Node、9 项 Python、4 项插件宿主、7 项记忆复核。|

## 现场核对

1. [私聊拒绝](windows/direct-denied.png) → [群聊审批](windows/crew-consent.png) → [成员交付](windows/crew-reply.png)。在 hosted.txt 查找 16:47:11 UTC，核对 Win32 点击和标题回读。审批由脚本操作。
2. [群聊用量](windows/model-usage-change.png)显示记录起点后的变化。五路为本地协议替身，只证明工具和路由行为。真实账单、模型质量和自主决策未测。
3. [原生窗口](windows/zh-compact-live.png) · [文档冲突](windows/draft-conflict.png) · [会议听写](windows/speech-meeting.png)。录音使用测试音频，DSH 执行本地识别。
4. windows/ 为托管截图选集，根目录 PNG 为本地隔离回放。windows-native.zip 为 [Actions 原始截图包](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52561225753/artifacts/18165000762)，共 87 张，SHA256 为 8210cca42757da61749aa522f404066eb47653ca0b96d5d271562221f4a86797。

## 补测记录

[日志与实际坐标](supplement.txt)。以下测试在相同版本的 Linux 隔离 Electron 上运行，未改产品代码和交付 ZIP。

- P0-03、P1-01 至 P1-03　[双桌面复查](parallel-review.png)。两个 DSH 会话并发请求，交叉审批被拒。接管 Chief 后，Buddy 获准输入并保存。两份文件独立读回。成员从原生操控切到来宾再退出后，需重新批准原应用，另一位成员的授权未受影响。
- P1-06　[200% 右下角](corner.png)。在 2560×1440 虚拟显示器上分别以 125%、150%、200% 启动 Electron。每次检查设备缩放比、采集图像尺寸、中心及两角实际绘制的红圈，九次各轴误差均小于 5 个采集像素。全部取消，草稿无图，CU 仍关闭。150% 下实际帧为 2559×1439。初测曾在弹窗动画期间量取边界，动画结束后点击，出现约 22 像素偏差。现等待动画稳定后测量。原 1320×860 显示器在 200% 下触发测试框架的窄屏模拟，实际倍率变成 1，该次不计。虚拟分区实验中 Electron 只枚举到一个显示器，不能证明多屏切换。
- P1-08　[公开预览](public-preview.png) · [仅授权 Tester](public-granted.png) · [确认移除](public-removed.png)。匿名读取 Rakazo ed5775f 固定示例。首轮自动问候触发本地拒绝端点，后按建队流程关闭问候。公开目录与离线示例对 README 占位的处理不同，先独立重算预览摘要，再验证提交、目录和技能正文。只导入单个文本技能，初始无授权。回读成员清单授权、撤销、删除后均符合预期。最终回放无模型请求，无 MCP 连接。外部文本技能不代表任意第三方可执行包。

### 从仓库根目录复跑补测

沿用[临时宿主准备](../README.md#复现)。APP 指本轮临时 Linux Electron 可执行文件，OUT 是新的测试目录。仅最后一条需要匿名访问公开 GitHub。省略 --public 不发出网络请求。

```bash
Q=work/p10-product-polish/quiet-replay
W=work/p10-product-polish/windows-native
G=integrations/windows-native
bash "$Q/test.sh"
bash "$Q/run.sh" --hidpi bash "$Q/test.sh" inside
bash "$Q/run.sh" python -IB "$G/desk_parallel_smoke.py" "$OUT/parallel" "$APP"
bash "$Q/run.sh" python -IB "$G/control_smoke.py" "$OUT/switch" "$APP" --live-preview --guest-switch
for scale in 1.25 1.5 2; do
  bash "$Q/run.sh" --hidpi python -IB "$W/parallel/point_scale.py" "$OUT/scale-$scale" "$APP" "$scale" || exit 1
done
bash "$Q/run.sh" python -IB "$W/parallel/public_market.py" "$OUT/public" "$APP" --public
```

宿主撤权检查另见[测试命令](../../fullscreen/README.md#宿主回归)。首次临时副本缺少父级依赖 semver，恢复与已安装宿主相同的依赖路径后通过。高分辨率与默认入口各拒绝 11 个错误隔离环境。

## 未验

Windows 11 实机、从空机按 README 安装计时、自备凭据的五路真模型、物理混合 DPI、多设备双向音频、真实会议、系统横幅、Windows 11 到 WSL2 来宾及外部 DSH 可执行插件的升级回退仍需分项核对。未签署人工或外组验收，PR 保持草稿。没有在用户日用机安装或打开虚拟机。
