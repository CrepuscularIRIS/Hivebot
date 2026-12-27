# 从其他助手导入 Bot · Linux 试用版

**hivebot-agent-import-v3**　[固定基线](../comparison/PLAN.md) · [功能表](../comparison/FEATURES.md) · [五个导入操作](routes.tsv) · [上一版 #146](../bot-templates/README.md)

从 DS-Bot 的「＋ → 新建 Bot → 导入 Bot」进入。[上一版](before.png)只有模板。新入口支持粘贴导出回复或选择本地文件。Hivebot 复用固定版 Rakazo 的[解析器](https://github.com/elie222/rakazo/tree/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/agent-import)和[契约](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/contracts/src/integrations/agent-import.ts)，参照[原版实走用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/bots/agent-import.spec.ts)核对。本轮没有登录上游服务。

## 两分钟演示

1. **0:00–0:30**　选 Grok Bot，[粘贴](paste.png)下方虚构数据，点「预览」。有自己的助手时也可先复制导出提示词，向原助手提问，移除回复里的密钥、私人信息和无关内容。
2. **0:30–1:00**　[展开并核对](review.png)每条指令和技能。技能会加入团队共享库。仅导入可信来源。保持 Ada 和 Ben 勾选，取消 Finch，勾选 weekly-health、docs/runbook.md 和 [Ops Team](groups.png)。未确认前不创建任何成员。
3. **1:00–1:30**　点「导入 (2)」，检查[结果](outcome.png)。只有两位新成员和一个明确选择的群聊。打开 Ada，检查私有记忆和新工作目录的 docs/runbook.md。导入本身不会触发欢迎对话。
4. **1:30–2:00**　右键 Ada，打开[编辑 Bot](restart.png)，核对技能和需自行连接的 Gmail。点「查看任务」，检查[暂停状态](paused.png)。演示到这里即可。主动发送消息或恢复任务可能产生模型用量。

```json
{
  "format": "grok-bot-export",
  "version": 1,
  "bots": [
    {
      "export_id": "ada",
      "name": "Ada",
      "title": "Account manager",
      "instructions": "Keep reports concise.",
      "memories": ["Review every Monday."],
      "apps": [{"name": "Gmail"}],
      "skills": [{"name": "Weekly Health", "description": "Prepare a weekly review.", "instructions": "Flag at-risk accounts."}],
      "routines": [{"name": "Weekly report", "instruction": "Prepare a report.", "trigger": "schedule", "schedule_cron": "0 8 * * 1", "timezone": "UTC"}],
      "workspace_files": [{"path": "docs/runbook.md", "content": "Check alerts."}]
    },
    {"export_id": "ben", "name": "Ben", "instructions": "Check the draft."},
    {"export_id": "finch", "name": "Finch", "instructions": "Keep notes."}
  ],
  "groups": [{"name": "Ops Team", "members": ["ada", "ben"]}]
}
```

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-agent-import-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-agent-import-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

回退前先暂停已启动的任务，退出应用，备份 DS-Bot 数据目录（默认 `$HOME/.ds-bot`，含凭据，请勿上传）和另选的团队工作区。用[上一版 #146](https://github.com/CrepuscularIRIS/Hivebot/commit/ac1b17c64987ce03229ca32d6910cf1bacd551e9)的 `"$HOME/.local/opt/hivebot-bot-templates-v3/hivebot/integrations/rakazo/local-start.sh"` 重新打开。可查看[原生名册与群聊](rollback.png)和已交给 DSH 的任务。尚未启动的导入任务在旧版不可管理，旧版改写团队后能否保留这些草稿待核。若要撤销数据变化，先退出并另存当前数据，再从导入前备份恢复。回退程序本身不会撤销导入或删除文件。

## 导入范围与异常处理

| 来源 | 本轮支持 | 限制 |
|---|---|---|
| Grok Bot | v1 导出回复、JSON 或 ZIP，选择多名成员，明确指定的群聊，指令、记忆、文本技能、文档与 Cron | 只创建成员全部匹配且获选的群聊。暂不处理已有群聊合并、依赖代码或附带文件的技能、应用触发器和头像 |
| Rakazo | 导出 JSON 或 ZIP，成员指令、可读记忆、重复计划的每个时段各一条暂停任务 | 聊天历史和工作区快照不迁移。一次性任务与不支持的触发方式需重新设定 |
| OpenClaw、Hermes | 选择目录、Markdown 文件或 ZIP，解析原版识别的指令和记忆文档 | 不加载提供商配置、脚本、凭据和模型设置。目录选择器只读 Markdown |
| 其他助手 | 选择「其他助手」复制提示词，粘贴带 Name、Instructions、Memory 等标题的 Markdown | 自由聊天记录未必能解析。格式错误时检查来源和完整性后重试 |

- [桌面入口](../../../integrations/rakazo/import-picker.js)使用 DS-Bot 创建面板、SelectMenu、设置行和任务页。[本机适配](../../../integrations/rakazo/agent-import.mjs)在本地解析，预览有效期 10 分钟，新预览替换旧预览。普通选择总计最多 500 个文件、4 MB，压缩包另受解压和条目限制，每批至多 100 名成员。手机和嵌入页不可调用。不要上传或粘贴含密钥的资料，过滤规则不能保证识别所有私人内容。
- 默认不勾选技能、工作区文件与群聊。成员只使用本地模型默认值和原生权限，不带入来源的密钥、授权、工作路径或审批设置。技能重名追加数字，原有内容不被覆盖。当前不自动改写指令里的旧技能名，重名后请核对引用。Gmail 等只提示用户另行连接。文件只写入团队工作目录内新建的 `import-*` 子目录，限安全路径的 md、txt、csv、json，跳过敏感路径和常见自动指令文件。
- DS-Bot 保存每位成员、技能和暂停任务，私有记忆按行通过原生写入队列去重，群聊最后创建。过长、疑似密钥或不支持的内容可能被跳过。失败时查看名册及已写入的记忆、工作目录，处理重名或磁盘问题，使用相同数据、相同勾选重试。重复提交复用已写入的成员。更改数据或勾选可能创建新副本。单次导入未提供跨成员的整体撤销，未验证强制断电后的文件清理。
- 任务由 DSH 校验。只有在原生任务页主动恢复后才交给调度服务。本机暂停副本支持逐条编辑、删除和恢复。若恢复时异常，先检查任务列表中是否已存在同一时段和内容，避免重复。

## 可复核证据

按[隔离说明](../quiet-replay/README.md)和[回放依赖](../agent-cu/README.md)准备环境。[回放脚本](replay.py)在临时 HOME、双 Xvfb、隔离总线及音频环境下工作。真实 DS-Bot Computer Use 负责前台点击，Playwright 负责输入、设置文件控件内容、视口与断言。回环模型脚本发起工具请求，DSH 真实加载技能和执行调度切换。没有连接真实外部服务。

```bash
set -eu
app="$HOME/.local/opt/hivebot-agent-import-v3"
old="$HOME/.local/opt/hivebot-bot-templates-v3"
host="$app/resources/app/node_modules/ds-bot/src/host"
p=work/p10-product-polish
out=$(mktemp -d)
node "$p/agent-import/verify.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" agent-import before
bash "$p/inbox/replay.sh" "$app" "$out/main" agent-import main "$old"
for mode in file zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" agent-import "$mode"
done
python -B "$p/comparison/verify.py"
(cd "$p/agent-import" && sha256sum -c SHA256SUMS)
```

| Linux 复核项 | 证据 |
|---|---|
| 上一版基线、新版三选二、明确群聊、私有记忆、独立文件、技能加载、重启、恢复再暂停、旧版重开 | [对照日志](before.txt) · [主链路](main.txt) · [预览](preview.png) · [技能](skill.png) |
| 切换到 Rakazo，用 JSON 文件恢复两个时段，重启仍暂停 | [文件测试](file.txt) · [时段](file.png) |
| 390×844、中文、深色、减少动效，截断输入后重新提交，重启保留 | [回放](zh.txt) · [错误](invalid.png) · [复核](narrow.png) · [完成](zh-done.png) |
| 五类解析、ZIP、只读、伪造选择、写盘失败、记忆写入中断与重试、双任务分别编辑删除 | [主机测试](verify.mjs) · [回归](checks.txt)。故障由替身注入，手机和嵌入页隔离在安装后的真实通道上测试 |

[构建](build.txt)中 728 项通过，跳过一个 Windows 原生探针，空 HOME 启动和重启通过。[Pstack 三项](bindings.txt) · [运行文件](runtime.txt) · [校验和](SHA256SUMS)。Windows 桌面、真实上游账户对照、陌生用户干净安装计时、20 轮主路径与跨组签字均待核。

本机在独立目录安装，未更改默认启动方式。`rsync -rlpc --link-dest` 只复用与 #146 相同的文件，主进程、界面与启动脚本另行复制。368 个独立普通文件共 17,838,531 字节，按内容对比构建目录无差异。避免原地编辑共享文件。首次安装用上方独立构建命令。

[成员导入草稿 PR #147](https://github.com/CrepuscularIRIS/Hivebot/pull/147) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/147/checks) · [实现 6aacac1c](https://github.com/CrepuscularIRIS/Hivebot/commit/6aacac1c816714f980cbaced30ee1891a841d463)
