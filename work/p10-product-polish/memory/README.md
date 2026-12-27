# 直接管理 DS-Bot 记忆

**Linux 试用版 hivebot-memory-v3**　[基线](../comparison/PLAN.md) · [13 个公开操作](routes.tsv) · [功能进度](../comparison/FEATURES.md) · [上一版](../teach-skills/README.md)

## 两分钟演示

1. **0:00–0:25**　选择演示 Bot，打开「电脑 → 记忆 → ⋯ → 全部记忆」，核对[分区名称和容量](notes.png)。打开摘要页可能触发 DS-Bot 原有的模型摘要，模型由使用者自己配置。
2. **0:25–0:55**　点成员记忆右侧的加号，填「先写观测地点」，保存。悬停该条目，点铅笔，[修改](editing.png)为「每次标注样地和日期」。在团队分区增加「每周五交周报」。团队里的所有 Bot 都能读团队分区。不要填写真实身份信息、密码或令牌。
3. **0:55–1:25**　[搜索](zh-search.png)「周报」。搜索只筛选屏幕，下载按钮导出所在分区全部有效条目。清空搜索，分别点击两个下载按钮，核对 `memory-own.md` 和 `memory-team.md`。导出会创建普通明文文件。
4. **1:25–2:00**　点击团队条目的垃圾桶，再次确认。回到「⋯」的第二项，在[变更历史](history.png)中确认撤销。重新启动后检查两个分区。演示结束时清除本次添加的样例及下载文件，保留其他人的内容。

## 与上游逐项对照

[Rakazo 记忆说明](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/docs/memory.md)和[路由实现](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/routes/memory.ts)支持文档读写、建议审批、按可见文档导出及外部服务。这里按行为映射，未启动 Rakazo 服务器。

DS-Bot 提供记忆面板、作用域、容量、写入队列、重复及敏感内容检查、历史、删除和撤销。Hivebot 复用原生移动端的手动写入逻辑，在桌面条目页增加直接编辑、按正文或主题筛选、Markdown 下载。在写入队列中同时核对所在分区、主题、ID 和原文。冲突时关闭并重开列表后重新核对，避免覆盖其他更改。直接增改和导出不经过「询问或更新」。不接入额外模型或外部记忆服务。

本轮导出按分区整理当前条目，省略过期条目、日志和来源元数据。主题单独分节，容易被当作链接或标签的符号转义。未实现 Rakazo 文档原文和成员级修订同步。默认条目上限 300 字符，成员、团队主页分别为 8,000、4,000 字符，按 DS-Bot 实际配置显示。提示词选取、归档、建议列表与逐条审批、默认共享范围和外部服务均须另验。DS-Bot 的自动回顾与用户逐条批准分开记录。

## 安装及回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-memory-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-memory-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出新版本后，从上一版独立目录启动 `"$HOME/.local/opt/hivebot-teach-skills-v2/hivebot/integrations/rakazo/local-start.sh"`。切回程序会保留用户写下的记忆和已经下载的文件。需要撤销记录时使用变更历史。没有新建另一份记忆库，也未改变权限或 Pstack 绑定。

## 复现与证据

按[隔离说明](../quiet-replay/README.md)和[回放依赖](../agent-cu/README.md)准备临时 HOME、专用 Xvfb 对、独立总线和静音环境。Computer Use 在隔离桌面前台点击，Playwright 填写表单和断言。模型是脚本化回环服务。scope 用本机接口创建两名成员与一个群，复验导出和读取权限。请使用专用演示数据。

```bash
set -eu
app="$HOME/.local/opt/hivebot-memory-v3"
old="$HOME/.local/opt/hivebot-teach-skills-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/memory/verify.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" memory before
bash "$p/inbox/replay.sh" "$app" "$out/main" memory main "$old"
for mode in zh scope; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" memory "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/memory" && sha256sum -c SHA256SUMS)
```

| 范围 | 可复核材料 |
|---|---|
| 旧版条目页 | [截图](before.png) · [日志](before.txt) |
| 英文浅色、编辑、筛选、下载内容、删除与撤销 | [编辑](editing.png) · [筛选](search.png) · [实走日志](main.txt) |
| 中文深色、取消与保存 | [编辑](zh-editing.png) · [列表](zh-notes.png) · [日志](zh.txt) |
| 两个 Bot 和一个群，重启前后核对 | [接口记录](scope.txt) · [回放源码](replay.py) |
| 覆盖旧值、受保护条目、只读、手机和嵌入页访问 | [自动化用例](verify.mjs) · [回归记录](checks.txt) |
| 程序与回退 | [构建](build.txt) · [Pstack 对照](bindings.txt) · [运行文件指纹](runtime.txt) · [材料校验](SHA256SUMS) |

构建时先修正了记忆面板意外引入文件预览依赖的问题，又将下载函数放入独立文件，避免与上游已有的 `file-save.js` 重名。完整重建后 728 项通过，Windows 专用探针在 Linux 跳过。重复添加相同条目在上游属于成功且不产生变更，回放核对写入前后的全部条目。未验收 Windows 实机、真实外部服务或陌生人安装计时。

同一临时账户[重开新版本](reopened.png)后再[回到 #148](rollback.png)，仍可读取两条记忆。另有[中文重启截图](zh-reopened.png)。本次对比对象是 #148 和本次构建，未将固定提交的源代码对照计作 Rakazo 客户端实测。

[记忆管理草稿 PR #149](https://github.com/CrepuscularIRIS/Hivebot/pull/149) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/149/checks) · [实现 e43886d8](https://github.com/CrepuscularIRIS/Hivebot/commit/e43886d8d53e07a3d911046d2f961f0536464fbd)
