# 内置 Bot 模板 · Linux 试用版

**hivebot-bot-templates-v3**　[基线与总体计划](../comparison/PLAN.md) · [功能表](../comparison/FEATURES.md) · [对应接口](routes.tsv) · [回退版本](../open-work/README.md)

点侧栏「＋ → 新建 Bot → Bot 模板」。每套模板有一段说明、一项技能和一个初始暂停的定时任务。创建后由你发起第一轮对话。示例使用虚构数据，预览不会读取用户的邮件、代码或日历。

| 模板 | 用途 | 开启后的本地时间 | 可选应用 |
|---|---|---|---|
| 晨间简报 | 汇总需要处理的事项、日程、天气和新闻 | 周一至周五 07:30 | Google 日历、Gmail |
| 收件箱整理 | 分类邮件并起草回复 | 周一至周五 08:00、15:00 | Gmail |
| PR 审查员 | 审查等待处理的拉取请求 | 周一至周五 09:00 | GitHub |
| 话题追踪 | 整理一周内关注话题的变化 | 周一 09:00 | 无指定应用 |

## 两分钟试用

1. **0:00–0:30**　打开[四套模板](list.png)，选「晨间简报」。浏览[输出示例](sample.png)，展开[添加技能](skill.png)、说明和定时任务内容。也可以在深色主题试用[收件箱整理](narrow.png)。
2. **0:30–1:00**　点「使用模板」，把名字改成 Dawn。若看到[重名提示](clash.png)，换一个未用的名字。可选工作文件夹、头像与模型。确认后点「创建」。[右侧设置](created.png)应列出技能、应用和已暂停的计划。创建后仍可修改标签和说明。
3. **1:00–1:30**　用自己的模型私聊「请加载晨间简报技能，告诉我简报包含哪几项，不访问外部应用」。可在设置中检查技能。模板不会连接外部服务。要访问真实数据需用户自行配置相应工具与授权，是否支持取决于本机配置。
4. **1:30–2:00**　重新打开同一模板，按钮变为「打开」，进入原成员。重启后点「模板设置 → 查看任务」，核对[暂停状态](paused.png)。只做演示时保持暂停。若要实际运行，请先检查时区与提示，手动开启后会显示[下次时间](started.png)，可随时再暂停。清理时只删除本次测试任务和成员，技能可能已由其他成员复用。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-bot-templates-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-bot-templates-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前先暂停已交给 DSH 的任务，退出程序，备份 DS-Bot 的本机数据目录（默认 `$HOME/.ds-bot`，含凭据，请勿上传）。用[上一版 #145](../open-work/README.md)的 `"$HOME/.local/opt/hivebot-open-work-v4/hivebot/integrations/rakazo/local-start.sh"` 重新打开。已启动过的 DSH 任务、成员仍能打开，[模板入口消失](rollback.png)。从未启动的暂停项保存在本版团队数据中，旧版无法管理。未验证旧版重写团队数据后这些暂停项的保留情况。必要时先退出，另存当前数据，从升级前的备份副本恢复。

本机用 `rsync -rlpc --link-dest` 复用与 #145 内容、权限相同的文件，主进程、界面与启动脚本另行复制。367 个独立普通文件共 16,701,844 字节，校验构建输出一致。请勿原地修改共享文件，新机器按以上命令做独立安装。

## 对照、选择与已知缺口

- 固定版 Rakazo [模板原文](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/bots/bot-templates.ts)、[中文资源](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/i18n/locales/zh-CN/messages.po)与[创建逻辑](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/bots/bot-templates.ts)定义了预览范围、每模板一个在用成员、版本校验、技能复用及默认暂停。[Web 实走用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/bots/bot-templates.spec.ts)还检查四个选项、键盘焦点、设置清单和再次打开。本轮对照固定源码与测试，未启动上游在线账号。
- [桌面界面](../../../integrations/rakazo/template-picker.js)复用 DS-Bot 创建表单、折叠动画、Markdown、设置行和计划列表。入口放在新建 Bot，用户选择模板后仍可核对成员资料与工作目录。中文名称、摘要与示例从上游构建。技能原文与说明保留英语。应用一栏跳到 DS-Bot 连接设置，显示可选项，不代表本机支持或已连通。
- [本机适配](../../../integrations/rakazo/bot-templates.mjs)只接受内置标识、版本和用户的原生创建选项。DS-Bot 负责会话、模型、权限、技能加载与持久化。模板定义、技能与任务由主机重新计算。技能名按 DS-Bot 规则改成小写短横线形式，同名且内容不同便追加数字并更新任务引用。同一团队已有活动副本时复用。归档后允许重新创建。账号和私有空间的归属规则待验。
- [上游路由](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/bot-templates.ts#L20-L27)明确要求模板成员不自动开场。[v2 对照](before.txt)曾在用户发消息前请求模型。v3 仅为模板创建跳过即时和延期问候，保留普通成员的原生开场。四套模板回放会检测用户发消息前是否出现携带模板指令的模型请求。测试中模型已配置，未测试无模型时添加服务的完整界面流程。
- DSH 0.3.0-rc.5 的 `ScheduleService.create` 直接以 active 创建。Hivebot 先调用 DSH 的 `createCronScheduleRecord` 校验本地时区，在成员保存事务中保存暂停项，由 DS-Bot 原生计划列表显示。手动恢复时才创建真实 DSH 任务。首次开启前可改任务标题、内容、时区和 Cron。收件箱的两个时间合并为一个计划，避免只启用一半。未开启的项尚不在 DSH 的模型端任务目录中。
- 创建遇到版本或技能冲突时重新预览再确认。若启动中断，先检查计划列表。再次点恢复会检查同成员、时间、标题和内容一致的 DSH 任务，唯一匹配才确认交接。无法确认时保留待核副本，先核实原生计划，再决定是否移除副本。实际执行可能产生模型用量。
- 共享、社区模板、管理员审核、账号同步、完整导入检查清单、真实服务访问、Windows 桌面与独立验收仍待核。仅模板创建和技能加载可在本轮证据中复核。没有发送邮件、连接代码库或测试对外发布。

## 复现与证据

按[隔离说明](../quiet-replay/README.md)与[回放依赖](../agent-cu/README.md)准备环境。每次使用临时 HOME、双 Xvfb、独立总线地址与静音设置。DS-Bot Computer Use 负责前台点击，Playwright 负责输入、窗口、断言和故障注入。DSH 运行真实技能，回环模型脚本负责请求工具和生成确认回复。批量测试直接调用本机桌面通道。没有[上版源码](https://github.com/CrepuscularIRIS/Hivebot/tree/172bcfaea3b02af7b9d2857f2c87f479dc1ed86d)构建的桌面时，可省略 main 命令末尾的 `"$old"`，这时不验证回退。

```bash
set -eu
app="$HOME/.local/opt/hivebot-bot-templates-v3"
old="$HOME/.local/opt/hivebot-open-work-v4"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/bot-templates/verify.mjs" "$host"
bash "$p/inbox/replay.sh" "$app" "$out/main" bot-templates main "$old"
for mode in batch zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" bot-templates "$mode"
done
bash "$p/inbox/replay.sh" "$app" "$out/plain" new-bot main
python -B "$p/comparison/verify.py"
(cd "$p/bot-templates" && sha256sum -c SHA256SUMS)
```

若保留了[旧版实现](https://github.com/CrepuscularIRIS/Hivebot/commit/a79069b38dbde0b1c5771a43276db5ce26b575c6)的构建，可用 `bash "$p/inbox/replay.sh" "$HOME/.local/opt/hivebot-bot-templates-v2" "$out/before" bot-templates before` 复现额外问候。仅用回环模型。

| Linux 复核项 | 实测范围 | 证据 |
|---|---|---|
| 创建与实际技能 | Tab 落到第一项，查看预览，重名阻止提交，改名创建，DSH 接收到指令，加载技能正文，重复打开复用同一成员 | [主路径记录](main.txt) · [技能](skill.png) · [回环回复](invoked.png) |
| 状态交接 | 重启前后检查暂停状态，手动启用后检查唯一原生任务，再暂停，回退 #145 重开 | [重启](restart.png) · [启用](started.png) · [回退](rollback.png) |
| 批量与冲突 | 版本、未知标识及技能冲突被拒，重新预览改名后创建，重复请求仍为四个成员和四项计划。过期编辑拒绝 | [桌面通道](batch.txt) · [成员列表](all.png) |
| 中文窄窗 | 390 px 深色、减弱动效，中文收件箱创建后重启保持暂停 | [记录](zh.txt) · [列表](zh-list.png) · [详情](narrow.png) |
| 旧入口 | Chief 建成员、手动创建、重名、故障重试、取消和导出 512×512 头像、重启 | [回放](plain.txt) |
| 故障模拟 | [主机测试](verify.mjs)用替身模拟写盘失败、并发、归档复用、定时服务拒绝、回复丢失和确认写盘失败。实际 DSH 计算两个收件箱时间 | [综合检查](checks.txt) |

[构建](build.txt)728 项通过，跳过 1 项 Windows 探针，空 HOME 启动与重启通过。[Pstack 三项对比](bindings.txt) · [运行文件](runtime.txt) · [校验和](SHA256SUMS)。

[内置 Bot 模板草稿 PR #146](https://github.com/CrepuscularIRIS/Hivebot/pull/146) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/146/checks) · [首版实现 a79069b3](https://github.com/CrepuscularIRIS/Hivebot/commit/a79069b38dbde0b1c5771a43276db5ce26b575c6)
