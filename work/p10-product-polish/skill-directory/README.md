# 搜索技能并让 Bot 读取参考文件

**Linux 试用版 hivebot-skill-directory-v2**　[固定基线](../comparison/PLAN.md) · [接口对照](routes.tsv) · [全量进度](../comparison/FEATURES.md) · [离线市场演示](../plugin-market/README.md)

## 试用

1. 打开「设置 → 插件 → 插件市场 → 技能」。默认只在当前目录筛选。[旧版](before.png)和[新版关闭联网时](offline.png)都可以本地搜索。不想发送搜索词时请保持「搜索 skills.sh」未勾选。
2. 若要查询公开目录，输入 `react` 并勾选「搜索 skills.sh」。**已有的搜索词也会发送**。之后每次停顿 300 毫秒，2 至 100 字符的搜索词会自动发给 skills.sh。切换分类或关闭市场后失效。不要输入私密信息。[等待状态](pending.png) · [实际结果](results.png)
3. 核对仓库名再点「预览」，此时匿名访问 GitHub。检查提交、摘要和技能清单。点击[技能名称](pack.png)可[展开附件](expanded.png)。目录按仓库展示，一个仓库可能包含多个技能，安装会加入整组。技能页不会增删 MCP 连接器，管理连接器请切到「全部」。
4. 需要固定演示数据时，在技能页下方「从 GitHub 添加」填写以下地址，点「预览」。这是 Rakazo 自己用于界面设计的技能，演示如何提供原始参考文档。请用可丢弃的测试团队。

   ```text
   https://github.com/elie222/rakazo@ed5775f18219387c9f31d97cae4e241a1c96ea2e#.agents/skills/ui-design
   ```

   确认[两个参考文件](resources.png)后点「安装」。在[已安装](installed.png)中检查条目。新技能默认不分配给任何 Bot。
5. 使用自己的模型密钥，在「设置 → 工具 → 能力」为测试 Bot 分配 `ui-design`。给该 Bot 发送「使用 skill 加载 ui-design，再用 read 读取 references/components.md 的前六行，告诉我其中写的样式名」。预期能读取 `base-nova`。模型口头回答不能单独作为证明，要核对实际工具返回。[读取](read.png) · [重启再读](restart.png) · [工具记录](main.txt)
6. 在「已安装」点「移除 → 确认移除」，确认[条目消失](removed.png)。本机技能卸载时回收当次挂载的临时目录，移除关联，不修改原仓库。

## 安装与回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-skill-directory-v2/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-skill-directory-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

若保留了[#153 的安装](../plugin-market/README.md)，请先在本版移除带附件的技能，再退出本版，运行 `"$HOME/.local/opt/hivebot-plugin-market-v2/hivebot/integrations/rakazo/local-start.sh"`。[回退](rollback.png)使用同一个测试 HOME。上一版没有提供附件目录。没有覆盖默认启动器。

## 行为和边界

- 使用固定版 Rakazo 的[搜索实现](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/api/src/integrations/skill-directory.ts)、[查询门槛与筛选](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/integrations/plugin-catalog.ts)和[原版交互](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/integrations/skills-dialog.tsx)。DS-Bot 提供设置页、插件卡片、共享能力和成员权限。Hivebot 增加显式联网开关，把上游筛选和技能解析接到原生界面与 DSH 资源目录。
- 按仓库忽略大小写去重，保留安装量最高的一条，最多返回 12 个仓库，排除已展示的本地来源。默认浏览隐藏已安装或未推荐的包，搜索时仍能找到。短词及时清空远端结果，延迟返回的旧查询不能覆盖新查询。成功查询在当前面板内存缓存 60 秒。服务超时、重定向、错误响应或超过 512000 字节时显示重试，仍可使用本地条目。仅当用户点预览时读取对应仓库。
- 未审核结果可能含脚本或不可信指令。只安装信任的包。沿用[上游文本资源筛选](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/adapters/src/integrations/plugin-skill-resources.ts)。预览列出文件名，确认安装后保存技能和附件。原始参考文件正文不随能力列表回传。分配并挂载后，按挂载创建私有目录，每个文件在 Linux 权限为 `0400`，安装器不运行其中的脚本。模型仍可能请求通过解释器执行代码，保留 DSH 审批。不要批准未核查的命令。
- 每个包最多 100 个组件，桌面端序列化后的组件合计不超过 2000000 字节。单技能最多 300 份文本附件，文件路径要可跨平台。二进制文件、可执行位、远端计算机同步、组织审核、强制终止后回收临时文件、真实模型、Windows 桌面仍待核验。

## 复现与证据

先看[桌面依赖](../agent-cu/README.md)与[隔离说明](../quiet-replay/README.md)。回放只在隔离的临时 HOME、Xvfb 和静音环境运行。`before` 复核上一版，`zh` 和 `browse` 会向 skills.sh 发送 `react`，`browse` 还会从 GitHub 预览搜索结果。公开服务的响应时间、条目和版本可变。本次 react 查询返回 8 个仓库，预览 vercel-labs/agent-skills 时有 9 个技能。对比[首次预览](dense.png)与[折叠后的清单](pack.png)，两次使用同一个 Git 提交，均未安装该包。`main` 只在临时团队安装上面的固定示例，通过原生接口分配给测试 Bot，用回环 SSE 指示真实 DSH 连续调用 `skill` 和 `read`，检查返回的原文并重启复验。普通 CI 使用离线数据。

真实搜索 `react` 时，[一次请求未成功](unavailable.txt)，界面保留搜索词并显示[重试按钮](unavailable.png)。仅凭页面提示无法确定是网络、服务响应还是上游 5 秒期限所致。可点「重试」，或关闭联网搜索继续本地浏览。脚本最多点击三次重试，仍不可用会如实失败。

```bash
set -eu
app="$HOME/.local/opt/hivebot-skill-directory-v2"
old="$HOME/.local/opt/hivebot-plugin-market-v2"
p=work/p10-product-polish
host="$app/resources/app/node_modules/ds-bot/src/host"
out=$(mktemp -d)
node "$p/skill-directory/resources.mjs" "$host"
node "$p/skill-directory/verify.mjs" "$host"
bash "$p/inbox/replay.sh" "$old" "$out/before" skill-directory before
bash "$p/inbox/replay.sh" "$app" "$out/main" skill-directory main "$old"
for mode in zh browse; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" skill-directory "$mode"
done
(cd "$p/skill-directory" && sha256sum -c SHA256SUMS)
```

[原版对照](before.txt) · [真实搜索](zh.txt) · [结果预览](browse.txt) · [安装、读文件与回退](main.txt) · [构建和空 HOME](build.txt) · [Pstack](bindings.txt) · [运行时](runtime.txt) · [回归](checks.txt) · [校验清单](SHA256SUMS)

[技能目录草稿 PR #154](https://github.com/CrepuscularIRIS/Hivebot/pull/154) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/154/checks) · [实现 449f4640](https://github.com/CrepuscularIRIS/Hivebot/commit/449f4640810d05be5344547370c8ff71e82c3c0d)
