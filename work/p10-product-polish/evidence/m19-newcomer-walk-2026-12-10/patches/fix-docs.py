#!/usr/bin/env python3
'''第 33 轮：照 newcomer-1 的报告改文档和一句输出（第一段：教程、演示脚本、model-check、根 README）。
用法：python3 /tmp/r33-newcomer/fix-docs.py [--write]    ¤ 在这里代表反引号，@@{ 代表美元符加左花括号'''
import sys
from pathlib import Path

REPO = Path('/tmp/bot-wt/r33')
WRITE = '--write' in sys.argv


def bt(s):
    return s.replace('¤', chr(96)).replace('@@{', chr(36) + '{')


def patch(rel, pairs):
    p = REPO / rel
    s = p.read_text(encoding='utf-8')
    for item in pairs:
        old, new = bt(item[0]), bt(item[1])
        want = item[2] if len(item) > 2 else 1
        c = s.count(old)
        assert c == want, (rel, c, want, old[:60])
        s = s.replace(old, new)
    if WRITE:
        p.write_text(s, encoding='utf-8')
    print(('wrote ' if WRITE else 'ok    ') + rel, len(pairs))


T = 'scripts/dsbot-provision/README.md'
patch(T, [
    ('''从 clone 到健康检查通过 142 秒（clone 58 秒、缺 FUSE 后解包 7 秒、首次安装含构建插件 27 秒、点模型后 11 秒出开场）；换一次重跑 134 秒。''',
     '''从 clone 到健康检查通过 142 秒（脚本的计时，不含下载 AppImage，也不含人读文档、点界面的时间；clone 58 秒、缺 FUSE 后解包 7 秒、首次安装含构建插件 27 秒、点模型后 11 秒出开场）；换一次重跑 134 秒。'''),
    ('''证据与可重放的判据脚本见 ¤work/p10-product-polish/evidence/m1-clean-install-2026-12-09/README.md¤。''',
     '''证据与可重放的判据脚本见 ¤work/p10-product-polish/evidence/m1-clean-install-2026-12-09/README.md¤。
>
> 2026-12-10（第三次，换一个没见过这个项目的「新人」——一个子代理——只照本页和根 README 走，从下载 AppImage 开始算）：装好 10 分 43 秒，健康检查通过 14 分 20 秒，走完第 5b 步主路径约 17 分 42 秒。其中下载 424 MB 的 AppImage 196 秒、解包 91 秒（机器在跑别的任务），其余是读文档和界面操作。上面那个 142 秒是脚本的计时，不含下载 AppImage，也不含人读文档、点界面的时间。它一路没卡死，提了 10 条别扭，都已改进本页：第 1 步先关自动更新、＋ 按钮在哪、建群对话框、健康检查在桌面安装上的输出等。证据见 ¤work/p10-product-polish/evidence/m19-newcomer-walk-2026-12-10/README.md¤。'''),
    ('''¤¤¤sh
"$APPIMAGE"    # 窗口出来后完全退出 DS-Bot（关窗口不算退出，怎么退见下面）
ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}
¤¤¤

首启会生成 profile 骨架（上面三个文件），第 3 步就写在这份骨架上。跳过会报 ¤FAIL: DS-Bot profile skeleton missing¤。

**第一次启动之前，建议先关掉 DS-Bot 的自动更新**（一条命令；原因见「自动更新」一节）：直接运行 AppImage 的机器上，它会在你第一次退出时把 AppImage 换成没验证过的新版本、删掉旧的，第 3 步里的 ¤$APPIMAGE¤ 就指向一个不存在的文件了。

¤¤¤sh
bash scripts/dsbot-provision/auto-update.sh off      # 只写 DS-Bot 的一个设置文件；想打开用 on，看状态用 status
¤¤¤
''',
     '''¤¤¤sh
bash scripts/dsbot-provision/auto-update.sh off   # ⓪ 先做这一行：关掉 DS-Bot 的自动更新（只写它的一个设置文件；想打开用 on，看状态用 status）
"$APPIMAGE"    # ① 窗口出来后完全退出 DS-Bot（关窗口不算退出，怎么退见下面）
ls "$HOME/.ds-bot/profiles/ds-bot"/{package.json,pnpm-workspace.yaml,cordis.patch.yml}
¤¤¤

首启会生成 profile 骨架（上面三个文件），第 3 步就写在这份骨架上。跳过会报 ¤FAIL: DS-Bot profile skeleton missing¤。

**先关自动更新，再首启**（原因见「自动更新」一节）：直接运行 AppImage 的机器上，DS-Bot 第一次启动后就开始下载新版本，第一次退出时把 AppImage 换成没验证过的新版本、删掉旧的，第 3 步里的 ¤$APPIMAGE¤ 就指向一个不存在的文件了。先做上面第一行就不会。已经先启动过了的，照「自动更新」一节第 2、3 条处理。
'''),
    ('''桌面上看不到托盘图标（有的 GNOME 桌面默认不显示）时，只能结束进程：¤pkill -TERM -f squashfs-root/dsbot¤（这条在解包运行的方式下实测过；直接运行 AppImage 时主进程叫什么、怎么找，没有实测）。2026-12-09 实测：主进程收到 SIGTERM 后约 10 秒，引擎自己收干净，不留 ¤state.lock¤。''',
     '''桌面上看不到托盘图标（有的 GNOME 桌面默认不显示）时，只能结束进程。先看清主进程是哪一个：¤pgrep -af squashfs-root/dsbot¤，再对它的进程号发 ¤kill -TERM <进程号>¤（上面是解包运行的写法；直接运行 AppImage 时主进程叫什么、怎么找，没有实测）。不要图省事用 ¤pkill -f squashfs-root/dsbot¤ 一把全杀——机器上同时跑着别的 DS-Bot 时会一起被杀。2026-12-09 实测：主进程收到 SIGTERM 后约 10 秒，引擎自己收干净，不留 ¤state.lock¤；2026-12-10 再测是 3 秒。'''),
    ('''上游出了新版本时，0.4.7 每次启动还会在几秒后弹一个「DS Bot x.y.z is out」更新对话框（2026-12-09 是 0.4.9，上游出了新版就会变；焦点在 **Download** 上，别直接回车），点 **Not now** 关掉——只关这一次，下次启动还会弹。这是解包启动时的样子；''',
     '''没先关自动更新的话，上游出了新版本时，0.4.7 每次启动还会在几秒后弹一个「DS Bot x.y.z is out」更新对话框（2026-12-09 是 0.4.9，上游出了新版就会变；焦点在 **Download** 上，别直接回车），点 **Not now** 关掉——只关这一次，下次启动还会弹。**上面第 1 步第一行先关了自动更新，这个框就不弹了**（2026-12-10 实测两次启动都没有）。这是解包启动时的样子；'''),
    ('''| 解包后用 ¤Squashfs-root/AppRun¤ 启动（排障表第一行的做法） | 每次启动几秒后弹「DS Bot x.y.z is out. This version can't update itself…」 | 不下载、不换版本；点 **Not now** 关掉即可 |''',
     '''| 解包后用 ¤Squashfs-root/AppRun¤ 启动（排障表第一行的做法） | 自动更新还开着时，每次启动几秒后弹「DS Bot x.y.z is out. This version can't update itself…」（照上面第 1 条先关了自动更新就不弹） | 不下载、不换版本；点 **Not now** 关掉即可 |'''),
    ('''下载开发依赖、构建插件，耗时就花在这一步，取决于网速。以后重跑直接跳过，''',
     '''下载开发依赖、构建插件，耗时就花在这一步，取决于网速。构建会在仓库目录的 ¤app/superagent/¤ 下留下约 140 MB 的依赖和构建产物（已被 .gitignore 忽略，¤git status¤ 看不到）；装进 DS-Bot 的是另一份拷贝，之后删掉仓库目录也不影响已装好的 DS-Bot。以后重跑直接跳过，'''),
    ('''DS-Bot 运行中执行，期望最后一行 ¤RESULT: SuperAgent 就绪¤：引擎在、web 在、编排面回 200、插件认出了 Chief 会话、Chief 会话的权限等于 profile 默认（¤[5/5 权限]¤ 一行）。''',
     '''DS-Bot 运行中执行，期望最后一行 ¤RESULT: SuperAgent 就绪¤。你这样装在桌面上的 DS-Bot，它引擎的 token 日志里不打印、健康检查拿不到 token，所以只查得到编排面；**桌面安装实际看到的是这几行**（2026-12-10 实测；端口和 masterId 每台机器不一样）：¤[0/5 版本] 装插件时 DS-Bot 0.4.7，现在运行的也是 0.4.7¤、¤[1/4 引擎] processes=1¤、¤[2/4 web] port=37425 code=401¤（不带 token 问它，它拒绝，正常）、¤[3/4 面板] 跳过（桌面安装拿不到 token；Chief 在不在场看界面）¤、¤[4/4 SuperAgent] http=200 orchestrator=ready masterId=…¤，末行 ¤RESULT: SuperAgent 就绪（绑定一致性未核对）¤，退出码 0。先做了第 1 步第一行的，会多一行 ¤[更新] Automatic updates 已关¤。

这几行怎么读：¤[4/4 SuperAgent]¤ 里的 ¤orchestrator=ready¤ 和 ¤masterId¤ 表示插件在线、并且认了一个主会话。「绑定一致性未核对」是说——「认的这个主会话就是 Chief」「Chief 会话的权限等于 profile 默认」这两项要读 DS-Bot 的面板接口才核得了，桌面安装读不到，所以这次没查；开发验收用的无界面引擎带着 token，那一类安装会多出 ¤[3/4 面板] chief=OK …¤ 和 ¤[5/5 权限] … OK¤ 两行，末行是 ¤RESULT: 全链健康¤。行首的编号一会儿 ¤/5¤ 一会儿 ¤/4¤，是脚本自己的历史包袱（K-061），不是出错。'''),
    ('''1. **建成员。** 侧栏底部 **New…** → **Create new Bot** → 名字框预填「New Bot」，改成你要的名字（下面以 ¤Recorder-A¤ 为例）→ **Create**。''',
     '''1. **建成员。** 点侧栏**顶部**工具条上的 **＋** 圆形图标按钮（没有文字，鼠标悬停时的提示是 **New…**；它不在侧栏底部）→ **Create new Bot** → 名字框是空的、只有灰色的占位文字「New Bot」，在里面打上你要的名字（下面以 ¤Recorder-A¤ 为例）→ **Create**。'''),
    ('''2. **建群。** **New…** → **Create group chat** → 在列表里点 **Chief** 和 ¤Recorder-A¤（各成一个可以叉掉的小标签）→ **Create group chat**。下面那个输入框留空——填了字就会当成这个群的第一条消息发出去。Chief 会先打一句招呼。''',
     '''2. **建群。** 还是点那个 **＋**（**New…**）→ **Create group chat** → 顶上的输入框提示 **Choose the group admin**：先点 **Chief**（它那一行右边的 **Make admin** 不用点；先点进去的会成为群管理员），再点 ¤Recorder-A¤——各成一个可以叉掉的小标签；选完第一个成员后才会出现 **Create group chat** 按钮，点它。下面那个消息输入框留空——填了字就会当成这个群的第一条消息发出去。建好后 Chief 标着 **Admin**，它会先打一句招呼。'''),
    ('''- 新建的成员开场那一轮会向你提一个问题，侧栏标着「Waiting for your answer」；不用回答，它照样接群里的活。''',
     '''- 新建的成员开场那一轮多半会向你提一个问题（每次问的不一样）。它用了「向用户提问」那个工具时，侧栏它那一项标着「Waiting for your answer」；只是打一句话来问的，侧栏就没有这个标记（2026-12-10 两种都见过）。不用回答，它照样接群里的活。'''),
    ('''插件在后台只监听 Chief 会话；它做没做事，看第 5 步的健康检查里「插件认出了 Chief 会话」那一行。''',
     '''插件在后台只监听 Chief 会话；它做没做事，看第 5 步的健康检查里 ¤[4/4 SuperAgent]¤ 那一行的 ¤orchestrator=ready¤，以及侧栏「SuperAgent 记账」那一项点进去的读数。'''),
    ('''¤scripts/health-check.sh¤ 的 ¤[5/5 权限]¤ 一行可以核对。''',
     '''开发验收（带 token 的无界面引擎）跑 ¤scripts/health-check.sh¤ 时有 ¤[5/5 权限] … OK¤ 一行可以核对；桌面安装拿不到 token，这一行不出现（见第 5 步）。'''),
])

D = 'docs/product/DEMO-SCRIPT.md'
patch(D, [
    ('''侧栏底部 **New…** → **Create new Bot** → 名字框预填「New Bot」，改成 ¤Recorder-A¤ → **Create**。''',
     '''点侧栏**顶部**工具条上的 **＋** 圆形图标按钮（悬停提示是 **New…**）→ **Create new Bot** → 名字框里只有灰色的占位文字「New Bot」，打上 ¤Recorder-A¤ → **Create**。'''),
    ('''2. **建群。** **New…** → **Create group chat** → 在列表里点 **Chief** 和 ¤Recorder-A¤，各成一个可以叉掉的小标签 → **Create group chat**。下面那个输入框留空，填了字会当成这个群的第一条消息发出去。Chief 会先打一句招呼。''',
     '''2. **建群。** 还是点那个 **＋**（**New…**）→ **Create group chat** → 顶上的输入框提示 **Choose the group admin**，先点 **Chief**（它那一行右边的 **Make admin** 不用点），再点 ¤Recorder-A¤，各成一个可以叉掉的小标签；选完第一个成员后才会出现 **Create group chat** 按钮，点它。下面那个消息输入框留空，填了字会当成这个群的第一条消息发出去。建好后 Chief 标着 **Admin**，它会先打一句招呼。'''),
    ('''- **会被问到的一点。** 新建的成员开场那一轮会向你提一个问题，侧栏标着「Waiting for your answer」和问号（K-044）。不用回答，它照样接群里的活；''',
     '''- **可能会被问到的一点。** 新建的成员开场那一轮多半会向你提一个问题：它用了「向用户提问」那个工具时，侧栏它那一项标着「Waiting for your answer」和问号（K-044）；只是打一句话来问的，侧栏就没有这个标记（2026-12-10 两种都见过，演示前先看一眼是哪一种）。不用回答，它照样接群里的活；'''),
])

patch('scripts/model-check.sh', [
    ('''echo "[2/3 key]   用的是$KEY_FROM"''',
     '''case "$KEY_FROM" in DS-Bot*) KEY_SP=" " ;; *) KEY_SP="" ;; esac   # 后面跟英文时中间留一个空格，跟中文不留
echo "[2/3 key]   用的是@@{KEY_SP}$KEY_FROM"'''),
])

R = 'README.md'
patch(R, [
    ('''# Hivebot

DS-Bot AppImage + DSH SuperAgent 双插件产品形态。内部代号 pbots。
''',
     '''# Hivebot

**给第一次来的人：Hivebot 是什么、装了能干什么。** Hivebot 是给开源桌面应用 [DS-Bot](https://github.com/Fei-Craft/DS-Bot) 配上的一套东西：一条命令把 DS-Bot 配好、接到你自己的模型网关上（安装器）；一个跟在它的助手 Chief 身后记账、不插话的插件（DSH SuperAgent）；还有几条命令告诉你装没装对、模型通不通（健康检查）。装好以后你跟 Chief 说要做什么，它把活派给 Bot、把结果报回来——建 Bot、建群、@Chief 派活、在团队工作区拿到文件，这些是 DS-Bot 本来的能力。

**想装**：照下面「一键开始」做，卡住了看[逐步教程](scripts/dsbot-provision/README.md)。2026-12-10 让一个没见过这个项目的人只照文档走了一遍：从下载 DS-Bot 算起，装好并验证大约 15 分钟，再走一遍主路径 3 分多钟。

下面几段是技术上的说法。DS-Bot AppImage + DSH SuperAgent 双插件产品形态。内部代号 pbots。
'''),
    ('''- 配置指南：¤docs/CONFIG-GUIDE.md¤
- 当前状态与证据：¤work/integration-rebuild/STATUS-2026-11-20.md¤
- 打磨计划、验收标准与证据：¤work/p10-product-polish/PLAN.md¤
- 公开 README（发布树）：¤docs-public/README.md¤''',
     '''- 配置指南：¤docs/CONFIG-GUIDE.md¤
- 公开 README（发布树）：¤docs-public/README.md¤

给维护者（内部资料：打磨计划、验收标准和证据；不看也能装用）：

- 当前状态与证据：¤work/integration-rebuild/STATUS-2026-11-20.md¤
- 打磨计划、验收标准与证据：¤work/p10-product-polish/PLAN.md¤'''),
])
