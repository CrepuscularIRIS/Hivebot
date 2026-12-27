# Hivebot Local 3 · 通知与更新

2026-12-27 · [PR #163](https://github.com/CrepuscularIRIS/Hivebot/pull/163) · [安装与回滚](../windows-local/START-HERE.md) · [测试摘录](checks.txt) · [校验值](SHA256SUMS)

## 使用与验收

**设置 → 通用 → 基础 → 通知**。沿用 DS-Bot 的总开关、会话静音、角标和系统通知。Hivebot 增加了「测试通知」、前台提示和撤销。测试按钮不调用模型，不带聊天正文。收到的只是提交回执时还要查看系统横幅。关掉开关后测试按钮也会停用。

![系统通知服务不可用时的提示](settings.png)

| 操作 | 预期 | 本轮证据 |
|---|---|---|
| 切到其他会话，Bot 完成回复 | 右上角提示，点击回原会话，同一状态不重复 | ![回复](reply.png) |
| 有待确认事项 | 显示会话名和简短提示，处理后撤掉，隐藏问题正文 | ![待确认](question.png) |
| 稍后提醒与静音 | 稍后提醒只推迟普通消息，有待确认事项仍可见。单独静音及总开关优先 | [策略用例](../../../integrations/rakazo/local-delivery.test.mjs) |
| 退到后台，系统通知不可用 | 系统拒绝或报告派送失败时保留窗口内提示。过期、已处理或被替换的通知不能再打开会话 | [模拟系统事件](native.mjs) |

### Linux 系统实际派送

另启独立 Xvfb、D-Bus 和 Dunst 1.9.2。点击「测试通知」，系统服务返回显示数量 1，下图取自显示器右上角。再通过桌面桥向当前 Chief 发送带会话标识的测试提醒，用 Dunst 触发默认操作，观察设置页关闭。该步骤没有跨会话切换，也没有请求真实模型。

![Dunst 实际显示的测试横幅](os.png)

**设置 → 关于 DS Bot → 更新 → Hivebot Local 3**。点击「检查更新」后，桌面主进程读取 [main 版本文件](https://github.com/CrepuscularIRIS/Hivebot/blob/main/integrations/rakazo/local-release.json)，只接受指定渠道的正整数版本，成功结果缓存一分钟。检测到新版本后点「升级指南」，退出应用，再按安装教程拉取并运行安装器。不要用相邻的 DS Bot 或 DSH 更新按钮代替。更新失败可以重试，已有团队保留。程序回退和用户资料恢复分别操作。

![版本检查](version.png)
![发布前版本源不可用时的重试](retry.png)

## 实测范围

Ubuntu 24.04.5 x64 / Z790 EAGLE AX，DS-Bot 0.4.15 + DSH 0.3.0-rc.5，Rakazo ed5775f。使用本机已解包基座、临时副本、固定提交与 npm 缓存。空 HOME，Xvfb，模拟模型路由。两个构建测试集共通过 728，跳过 Windows kernel32 实机探测 1 项。另有 23 项定向测试通过。窗口切换、窄屏、眼睛跟随和 Hive Desk 实时画面复测通过。

- Playwright 操作真实 Electron 设置。隔离环境没有系统通知服务，可复现失败提示。发版前 main 还没有版本文件，可复现重试入口。检查新版本、非法响应与失败后重试用模拟 HTTP 响应测试。
- 在空预览中挂载构建产物里的通知组件，输入模拟会话状态，断言点击传递的目标 ID、去重、撤销、静音和隐私。替换、过期、重复点击和异步失败用系统替身补测。尚未验证 Windows 通知中心、真实工作流回跳、关闭应用后的推送。
- 升级用临时目录替代系统装包、WSLg、编译和最终启动，保留真实切换逻辑与新版自检。验证失败重试、保留团队与预览标记、回退再恢复。没有实现 Rakazo 的后台下载和退出时自动安装。
- 尚无 Windows 真机和独立验收组签收，两项均记「部分」。本次无基座升级，不附用户资料或凭据。

## 重放

在已有构建的 Linux 测试机仓库根目录执行。需要 Node 24、Python Playwright、Xvfb。`app` 指向安装目录。脚本使用单独的 HOME，切勿向他人提供个人配置。

```bash
app="$HOME/.local/share/hivebot-win/current"
e=work/p10-product-polish/local-3
node --test integrations/rakazo/{inbox,hover-gaze,local-delivery,team-routing,pstack-policy}.test.mjs
node "$e/native.mjs" "$app"
xvfb-run -a python3 -B "$e/upgrade.py" "$app"
# 以下系统测试另需 Dunst、dunstctl、dbus-run-session 和支持 X11 的 Pillow
python3 -B "$e/linux_notice.py" "$app" "$(mktemp -d)"
python3 -B "$e/desktop.py" "$app" "$(mktemp -d)"
python3 -B work/p10-product-polish/windows-local/navigation_test.py "$app" "$(mktemp -d)"
python3 integrations/windows/package.py --check
python3 work/p10-product-polish/comparison/verify.py
```
