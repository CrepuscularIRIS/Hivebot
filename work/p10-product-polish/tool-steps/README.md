# 查看单聊回复背后的工具步骤

2026-12-26 · Linux x64 试用版 hivebot-tool-steps-v3 · [迁移基线](../comparison/PLAN.md) · [验收表](../comparison/FEATURES.md) · [上一版](../failed-run/README.md)

## 两分钟演示

1. 在「设置 → 通用」打开「显示工具步骤」。此选项默认关闭，保存在当前设备。语言、主题和模型沿用 DS-Bot。
2. 在测试团队的工作目录放一份 release.md。打开主成员单聊，发送「请读取 release.md，检查安装步骤，并把原文件交付给我」。真实模型可能选择不同的工具。下文有固定数据和操作的回放。
3. 运行中查看最近 6 组步骤。点击标题可收起，再点一次展开。折叠步骤不会代替你回答问题或同意审批。
4. 回复结束后展开标题。标题统计调用次数和整轮用时。连续同类成功调用合并为一行，×2 表示两次，旁边是两次调用用时之和。失败单列。若有交付文档，点眼睛图标预览。关掉开关后仍可使用原来的交付卡片。
5. 工具失败和回复失败分别看。一项读取失败时，Bot 仍可能完成其余工作。若回复本身失败，请按[失败恢复](../failed-run/README.md)核对已执行的操作。

## 安装和回退

若这台 Linux 机器已有本轮安装，可退出上一版后运行 `"$HOME/.local/opt/hivebot-tool-steps-v3/hivebot/integrations/rakazo/local-start.sh"`。首次安装先自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[基座说明](../local/README.md)准备含 `dsbot` 与 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 环境中，从本仓库根目录运行以下命令。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-tool-steps-v3"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

输出路径必须全新。在 DS-Bot 的模型设置中填写自己的服务和密钥。不要拷贝其他人的配置或 .env。构建自动获取固定版 Rakazo，也可以在 `--engine03` 后附加 `--rakazo "$RAKAZO"` 使用本机 Git 检出。

退出后可启动 [#140](../failed-run/README.md) 的 `"$HOME/.local/opt/hivebot-failed-run-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版忽略新开关。不要让两版同时读写同一份会话。

测试机在私有 tmpfs 完成构建，持久化安装用 `rsync -rlpc --link-dest` 复用 #140 内容和权限相同的运行时文件。主进程、界面与启动脚本单独复制。比对无差异，独立普通文件 361 个，共 16,020,516 字节。请勿原地改写共享硬链接。新机器请按上文使用新目录。

## 实现和边界

- Rakazo 固定提交的[步骤合并](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/messages/events.ts#L575)、[总数](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/chat/tool-activity-view.ts)、[时间格式](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/packages/core/src/routines/routine-runs.ts)、[开关解析](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/lib/chat/tool-activity-preference.ts)和[实时窗口大小](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/components/messages/ToolActivityDisclosure.tsx)直接参与构建。对照[上游用例](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/tool-activity.spec.ts)的实时展开、完成收起、手动开合、关闭后重新启用与窄窗。
- DS-Bot 提供 Chief、TEAM_TOOLS、DSH 会话事件、问答与审批、偏好控件和交付文件。Hivebot 从[可见会话行](../../../integrations/rakazo/tool-trace.mjs)提取步骤，复用[聊天控件](../../../integrations/rakazo/tool-steps.js)和已有文件预览。未提交的工具参数不计数，原始输入输出、私密推理、脚本内容和服务商错误原文不进入列表。仅展示已识别的错误类别，缺少时间时省略用时。
- [接口表](routes.tsv)列出历史、订阅与代码模式的证据范围。受限于当前已加载的直接会话，早期分段或尚未加载的调用可能不计入总数。原生思考显示、助手活动和传统模式各自独立。工具附注、嵌套脚本实走、群聊、跨端恢复、实际模型与 Windows 桌面待验。

## 隔离回放

按[隔离要求](../quiet-replay/README.md)与[图形依赖](../agent-cu/README.md)准备 Playwright、Pillow、Tk、zstandard、websocket-client 和 Xvfb。从 [#140 固定提交](https://github.com/CrepuscularIRIS/Hivebot/tree/b8be77a31b62203760f6a0066a35ba7fe1c122ee) 构建对照版。入口只在双层虚拟桌面与临时 HOME 中操作。真实 Electron、DSH 与工具使用本机模拟模型，不需要个人密钥。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
app="$HOME/.local/opt/hivebot-tool-steps-v3"
old="$HOME/.local/opt/hivebot-failed-run-v2"
host="$app/resources/app/node_modules/ds-bot/src/host"
node "$p/tool-steps/verify.mjs" "$host/upstream/page-kit"
bash "$p/inbox/replay.sh" "$old" "$out/before" tool-steps before
bash "$p/inbox/replay.sh" "$app" "$out/main" tool-steps main "$old"
for mode in off ask zh; do
  bash "$p/inbox/replay.sh" "$app" "$out/$mode" tool-steps "$mode"
done
(cd "$p/tool-steps" && sha256sum -c SHA256SUMS)
```

## 上游行为对照

在私有桌面运行以下命令，Chrome 路径按本机安装位置替换。`RAKAZO` 需要指向固定提交的 Git 仓库。脚本读取 Git 对象，不运行对方项目的安装钩子。

```bash
ref=$(mktemp -d)
npm install --prefix "$ref" --ignore-scripts --no-audit --no-fund --save-exact @base-ui/react@1.9.0 clsx@2.1.1 tailwind-merge@3.7.3 lucide-react@1.70.0 react@19.3.1 react-dom@19.3.1 esbuild@0.28.2
bash work/p10-product-polish/quiet-replay/run.sh python -B work/p10-product-polish/tool-steps/reference.py "$RAKAZO" "$ref" /usr/bin/google-chrome
```

[对照结果](reference.txt)使用上游 ToolOnlyNarration、ToolActivityDisclosure、Collapsible 与原始 8 步样例。两种宽度都验证了实时只列 6 步、同阶段保留手动选择、完成自动收起、键盘展开及附注。翻译和纯文字附注使用简化渲染，不加载远程代码详情，也未比较整套上游应用的样式。Hivebot 采用 DS-Bot 图标、主题和原生交付文件入口。

## 初测发现

[初测摘录](initial.txt)记录了两次开关点击后状态未变。复测等待设置页稳定，并在点击前核对开关中心的命中元素。第一次单测还把准备行误当成执行起点，改为核对原始行顺序和首个真实调用的位置。

- [第一版](first-layout.png)误用已有进度条样式，导致标题与内容并列。改为独立类名，回放按实际位置检查标题在内容上方。
- [第二版](early-done.png)在用户回答前显示 Done。DS-Bot 发布问题后就关闭该工具轮次。第三版额外核对问题或表单所属会话、调用编号和实时卡片记录。

## 最终版桌面记录

| 场景 | 实测结果 | 证据 |
|---|---|---|
| 同一组 9 次调用 | #140 与本版默认关闭时都保留原生交付卡和回复，不额外显示步骤 | [对照日志](before.txt) · [对照图](before.png) · [默认日志](off.txt) · [默认图](off.png) |
| 单聊打开开关 | 实时显示最近 6 组和前 2 组计数，手动折叠可恢复。结束后收起。展开能看到 9 次调用、8 组、用时、一次找不到文件和交付入口 | [设置](setting.png) · [实走](main.txt) · [运行中](live.png) · [结束](done.png) · [展开](expanded.png) · [预览](preview.png) |
| 关掉再打开 | 隐藏列表后原回复只有一份，交付卡可用。重新打开开关，重启后可用回车展开，切回 #140 仍可读 | [关闭](disabled.png) · [重启](restart.png) · [同一临时 HOME 回退](rollback.png) |
| 先提问再回答 | 看到等待回答，折叠步骤后仍可选择 Install 并提交，完成后重启保留一个工具步骤 | [日志](ask.txt) · [等待](waiting.png) · [已答](answered.png) |
| 中文、深色、减少动效 | 390 × 844 下内容不横向溢出，箭头无过渡，文件错误可读 | [日志](zh.txt) · [截图](narrow.png) |

[构建记录](build.txt)包含空 HOME 启动、重启、728 项通过及 1 项 Windows 专用跳过。[回归记录](checks.txt)含固定提交的 88 项与 550 条 RPC 对照、2048 次相邻读取合并、跨会话和未识别错误处理、148 项 Node、7 项 Python、42 项文档与 11 组隔离反例。[安装文件摘要](runtime.txt) · [证据校验和](SHA256SUMS)。

[工具步骤草稿 PR #141](https://github.com/CrepuscularIRIS/Hivebot/pull/141) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/141/checks) · [实现 8f7ec1f5](https://github.com/CrepuscularIRIS/Hivebot/commit/8f7ec1f5950031e85ae91806f725cac4db14009c)
