<!-- downloads -->
## Download / 下载

| System / 系统 | Download / 下载 | Size / 大小 |
|---|---|---|
| **Windows 10/11 (64-bit / 64 位)**<br>Double-click to install / 双击安装 | [DS-Bot-0.4.9-win-x64.exe](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-win-x64.exe) | 347 MB |
| macOS, Apple chip / Apple 芯片 | [DS-Bot-0.4.9-mac-arm64.zip](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-mac-arm64.zip) | 443 MB |
| macOS, Intel | [DS-Bot-0.4.9-mac-x64.zip](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-mac-x64.zip) | 459 MB |
| Linux, AppImage | [DS-Bot-0.4.9-linux-x86_64.AppImage](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-linux-x86_64.AppImage) | 405 MB |
| Linux, deb (Debian, Ubuntu) | [DS-Bot-0.4.9-linux-amd64.deb](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-linux-amd64.deb) | 316 MB |
| Android (phone app / 手机 App) | [DS-Bot-0.4.9-android.apk](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-android.apk) | 59 MB |

The `.blockmap`, `latest*.yml` and `ds-bot-*.tgz` files and the source code archives are for updates and the plugin: you do not need to download them.

`.blockmap`、`latest*.yml`、`ds-bot-*.tgz` 和源代码是给自动更新和插件用的，不用下载。

To check a download, compare its SHA-256 with [SHA256SUMS.txt](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/SHA256SUMS.txt). / 下载后可以用 [SHA256SUMS.txt](https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/SHA256SUMS.txt) 核对 SHA-256。
<!-- /downloads -->

紧急修复 `v0.4.8` 重启后弹出异常暂停卡片挡住聊天区的问题。

- 移除输入框上方、收件箱与 Bot 互聊中的暂停确认卡片，不再遮挡聊天界面（#3533）
- 重启后若对话曾短暂挂起，再次给 Bot 发消息会自动恢复，且不重复执行旧任务（#3533）

---

Hotfix removing unexpected pause cards blocking the chat view after restarting `v0.4.8`.

- Removed paused-work confirmation cards from above the composer, Inbox, and Bot exchange view (#3533)
- Sending a message now automatically resumes a paused Bot chat without replaying old tasks (#3533)

