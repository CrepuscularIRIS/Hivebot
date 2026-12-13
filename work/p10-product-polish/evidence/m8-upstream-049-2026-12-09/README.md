# 上游 DS-Bot 0.4.9 预评（只读；要不要升基线等用户定）

> **一句话结论**：上游在 2026-12-09 03:15Z 发了 0.4.9（0.4.8 的紧急修复）。在它上面，我们插件和安装器的回归用 `--allow-unverified` 放行后全部通过，安装器的版本门槛对真的 0.4.9 也生效（rc=2，什么都没动）。内嵌的 DSH 和全部 dsh-* 包与 0.4.7 完全相同（0.2.2-rc.5）。**0.4.9 还没有升为验证过的基线**：升不升要用户定；升了之后崩溃恢复判据的口径要重写（0.4.9 去掉了重启后挡住聊天区的暂停卡片）。这份评估是只读的：没有改仓库里任何文件，没有重跑图形界面判据。

版本行：被评的是上游 DS-Bot **0.4.9**（AppImage sha256 `13f010e7f8bab6d3c88f749f00a0305e8f5fddc5d662b6a0bec21116aff4fc63`，425147356 字节，与上游的 SHA256SUMS.txt 一致）· 基座基线仍是 0.4.7 · 仓库 main 76295631 · Ubuntu 24.04.5（开发机）· 2026-12-09 08:07–08:27。执行者本人，没有独立复核。

## 上游说了什么（releases 页的说明，2026-12-09 08:07 读）

- **v0.4.8**（12-08 19:19Z）：统一的模型与本地 CLI Agent 切换器、配额探测；远程访问（Tailscale / SSH / 自定义 relay）；DS Bot 账号登录与 OAuth 2.0 / OIDC；Side App（Canvas、Reader）；群里的 /new-part、定时消息；Stable / Alpha 两条更新通道；ViewCard 统一；主机耐久性修复（原子写、WAL）。说明里没看到不兼容改动或迁移说明。从这一版起还有 linux-amd64.deb 和 android apk。
- **v0.4.9**（12-09 03:15Z）：修 0.4.8 重启后弹出异常暂停卡片挡住聊天区的问题——移除输入框上方、收件箱、Bot 互聊里的暂停确认卡片；重启后给 Bot 发消息会自动恢复，并且不重复执行旧任务（上游 #3533）。
- 原文存在 `notes-048.md`、`notes-049.md`（上游 release 说明的副本）。

## 做了什么、读到什么

| 步骤 | 做法 | 读数 |
|---|---|---|
| 下载 | curl 从 GitHub 下 AppImage | 200；425147356 字节；166 秒（08:07:40–08:10:26）；sha256 与上游清单一致 |
| 解包 | `--appimage-extract` | 1.4G；自带 node v24.21.0；app 0.4.9 |
| 内嵌依赖 | 读 `resources/app/node_modules` 里各包的版本 | `@deepseek-ai/dsh` 与全部 dsh-* 共 664 行都是 0.2.2-rc.5（和 0.4.7 相同）；cordis 4.1.0；schemastery 3.19.0。插件声明的 peer 范围（^0.2.1-alpha.2）覆盖 |
| 安装器门槛 | 空 home 首启后不带标志跑 `provision.sh <home> --app-dir <0.4.9 的解包目录>` | **rc=2**；`FAIL: DS-Bot 0.4.9 还没验证过（验证过：0.3.8、0.4.7）——什么都没动。` |
| 首启回归 | `fresh-boot.sh` 的**临时副本**（不在仓库里）：四处安装调用加 `--allow-unverified`，`DSBOT_EXPECT_BASE=0.4.9` 放行，A1.7 / A1.8 里对 versionState 的两处期望改成 unverified | **rc=0**；`RESULT: PASS on DS-Bot 0.4.9（repo 76295631；试验目录 /tmp/dsbot-trial-049）`；A2.5 绑定 260 毫秒；A5 Chief 权限 workspace-write / ask；A8 预设登记 4 个；A6 plugin_messages=0；A7 chief-native=ok；A9 fallback-residue=ok。完整输出在 `fresh-boot-049.txt` |
| 图形界面首屏 | 已接入的 home，Xvfb | **没有更新框**（页面文字里 is out 出现 0 次）；隐私框在（Turn all off）；Chief 的开场是中文：「嗨！我是 Chief,你的首席管家 🫡」。截图 `shots/049-first-screen.png`（1320×860，我打开看过） |
| 收尾 | 数进程 | app / engine / Xvfb 都是 0；真实的 ~/.ds-bot 不存在 |

## 结论与没做的

- **兼容性**：就这份回归覆盖到的范围，插件、安装器、健康检查在 0.4.9 上和 0.4.7 上行为一致。
- **没做**：主路径判据、崩溃恢复判据、故障注入、演示脚本、20 单元都没有在 0.4.9 上跑；Windows 包没有重打；0.4.8 没有单独评（0.4.9 是它的紧急修复，直接评 0.4.9）。
- **和我们的判据直接相关**：0.4.9 去掉了「暂停的委派」卡片一类的东西。崩溃恢复判据（`crash-recovery-check.sh`）的 C3 现在认两种恢复形态，其中一种就是「被打断的委派出现在暂停的委派里等人决定」——升到 0.4.9 之后这一支大概率和 0.4.7 不一样，判据要重新对着界面写，旧证据作废。这是「换基座单独一轮」的工作量，不在这一轮做。
- 0.4.9 的 AppImage 和解包目录留在开发机的 `/tmp/bot-demo-049/`（不入库）。

## 文件

| 文件 | 内容 |
|---|---|
| `scripts/eval-049.sh` | 评估脚本（当时跑的那一份，原样） |
| `eval-049.txt` | 评估的完整输出（732 行，其中 664 行是依赖版本清单） |
| `fresh-boot-049.txt` | 首启回归在 0.4.9 上的完整输出（44 行，上面一行里的各项读数的原文） |
| `dl.txt` | 下载计时 |
| `upstream-SHA256SUMS.txt` | 上游的校验和清单（副本） |
| `notes-048.md`、`notes-049.md` | 上游两版 release 说明（副本） |
| `gui-049-text.txt` | 图形界面首屏的文字 |
| `shots/049-first-screen.png` | 首屏截图 |
| `SHA256SUMS` | 本目录每个文件的校验和 |

## 复现

```sh
curl -L -o DS-Bot-0.4.9-linux-x86_64.AppImage https://github.com/Fei-Craft/DS-Bot/releases/download/v0.4.9/DS-Bot-0.4.9-linux-x86_64.AppImage
sha256sum DS-Bot-0.4.9-linux-x86_64.AppImage   # 应为 13f010e7f8bab6d3c88f749f00a0305e8f5fddc5d662b6a0bec21116aff4fc63
bash scripts/eval-049.sh   # 先看它开头的参数：试验目录、AppImage 路径
```

评估脚本里的路径写的是当时开发机的位置，换机器要改：/tmp/bot-demo-049（0.4.9 的 AppImage 和解包目录）、/tmp/dsbot-trial-049（试验目录）；还借用 /tmp/bot-demo-047 下 0.4.7 自带的 node。
