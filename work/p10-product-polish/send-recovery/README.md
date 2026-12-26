# 恢复发送和核对定时任务

2026-12-26 · Linux x64 试用版 hivebot-send-recovery-v2 · [版本基线](../comparison/PLAN.md) · [功能验收表](../comparison/FEATURES.md) · [接口映射](../inbox/routes.tsv) · [创建定时任务](../routines/README.md) · [上一版](../transcript/README.md)

## 断线后要不要重发

| 看到的情况 | 操作 | 预期 |
| --- | --- | --- |
| 普通消息的「投递未确认」卡片 | 先查原聊天。若仍未出现，用卡片的「重试」 | 沿用原请求号，在输入框里新写的下一条仍保留。重新输入并发送会创建新请求 |
| 任务已选，尚未确认就关闭窗口 | 重开原聊天，点「恢复任务」，检查标签、正文，再发送 | 恢复仍然有效的选择。弹窗会再次要求确认。放弃任务保留正文 |
| 点过运行，但没收到回执 | 还在确认框可用「重试」。重启后回到原聊天，点「核对投递」 | 弹窗重试沿用原编号。重启后的核对只查已有记录，绝不会代为执行 |
| 显示已投递 1/1 | 先到任务所属 Bot 查结果，再回原聊天检查正文 | 已投递表示调度已接收。任务与正文分步提交，缺正文时只发送正文 |
| 部分已确认、没有回执或查不到记录 | 先查每个 Bot 的[投递记录](../routine-runs/README.md)，核对时间和结果 | 不自动补跑。没有回执无法证明未执行。关闭回执只移除本机提醒 |
| 任务已变化 | 到定时任务核对标题、指令和目标，再从菜单选择 | 已失效的确认不会启动任务 |

**两分钟试用**　在 Nova 建立启用中的测试任务 `Weekly review`，把下次触发设在未来。在 Lead 私聊输入 `@wee`，从菜单选择 Nova 的任务，另写一句说明。退出重开，点「恢复任务」。发送时核对目标后先取消，检查未执行、正文仍在。再确认运行一次，检查 Nova 的投递记录以及 Lead 的正文。结束后暂停或删除这个测试任务。丢回执等故障使用下方临时环境复测，无需关闭系统网络。

## 安装

先退出旧试用窗口。如果本机已有本版，直接运行 `"$HOME/.local/opt/hivebot-send-recovery-v2/hivebot/integrations/rakazo/local-start.sh"`。首次构建请自行获取 [DS-Bot 0.4.15 Linux x64](https://github.com/Fei-Craft/DS-Bot/releases/tag/v0.4.15)，按[原版安装说明](../local/README.md)准备含 `dsbot` 和 `resources/app` 的独立目录。在 Ubuntu 24.04 x64、X11、Python 3.12 和 npm 可用的环境，从 Hivebot 仓库根目录运行。

```bash
set -eu
sudo apt-get install git patch util-linux bubblewrap xvfb xauth xdotool x11-utils python3-tk python3-pil python3-gi gir1.2-gtk-3.0 adwaita-icon-theme fonts-noto-cjk xterm fluxbox ffmpeg
scratch=$(mktemp -d)
npm install --prefix "$scratch" --ignore-scripts --no-audit --no-fund --save-exact node-linux-x64@24.24.0 npm@11.16.0
export PATH="$scratch/node_modules/node-linux-x64/bin:$scratch/node_modules/.bin:$PATH"
git clone --depth 1 --branch v0.4.15 https://github.com/Fei-Craft/DS-Bot.git "$scratch/base"
app="$HOME/.local/opt/hivebot-send-recovery-v2"
python3 -B integrations/rakazo/build.py --engine03 "$scratch/base" "$HOME/.local/opt/dsbot-0.4.15" "$app"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

构建自动获取固定版 Rakazo。已有 Git 检出可在 `--engine03` 后附加 `--rakazo "$RAKAZO"`。输出路径必须全新，失败可安全重试。输入的 DS-Bot 安装目录和源码保持原样。请勿把本机构建目录当作可分发安装包。

首次启动按 DS-Bot 引导自行添加模型，填写你自己的网关、模型名和密钥。与真实模型对话可能产生费用。下方自动复测使用本机模拟服务，无需填写密钥。不要复制他人的应用数据或 .env。

## 对照与复现

对照 Rakazo 固定提交的[发送失败场景](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/e2e/chat/composer-send-failure.spec.ts)和[发送实现](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/composer/use-composer-actions.ts#L689-L800)。DS-Bot 提供输入框、文字草稿、发送卡、附件暂存和请求号。Hivebot 增加[选择恢复](../../../integrations/rakazo/task-draft.mjs)、[提示与确认](../../../integrations/rakazo/routine-chips.js)和[只读核对](../../../integrations/rakazo/routine-mentions.mjs)。任务与聊天分开发送，任务已投递时正文仍可能未发。

| 场景 | 操作与结果 |
|---|---|
| 丢失任务回执 | [上一版](before.txt)重启后[只见正文](before.png)。本版在调度接收后[截断返回](lost.png)，[重开](restart.png)后用原编号[查到 1/1](confirmed.png)。核对没有发起执行或确认请求。单独发正文后[只见一份结果](one-result.png)，[同一临时目录回退复验](run.txt)仍各一份。 |
| 同名任务 | [日志](retry.txt)记录两个不同 Bot 的同名任务。弹窗取消不投递。丢回执后在原弹窗重试，沿用同一编号，每个 Bot 收到一次。 |
| 未发送的任务 | [选择](selected.png)后关窗，另一个聊天不显示。回到原聊天[看到提示](draft.png)，[恢复](restored.png)仍需确认。[取消后零执行](draft.txt)。 |
| 任务被改 | [第一版截图](initial-stale.png)错误提示投递待确认。修正后仅在执行前明确拒绝时移除提醒。[私聊](changed.png)与[群聊](group-changed.png)均要求重选。[私聊日志](changed.txt)与[群聊日志](group.txt)记录重开后保留正文、未投递。 |
| 普通消息 | [合成输入](ime.png)期间回车不提交。[503 后重试](failed.png)保留下一条草稿。另一条在切换聊天时丢失成功响应，[回到原会话](reconciled.png)未重复发送。[重开后两条各一份](normal.txt)。 |
| 附件 | [两份元数据相同的文件](two-files.png)内容不同。[明确拒绝](refused.png)后改正文，[重新发送](accepted.png)沿用两个暂存编号。[核对字节和重启结果](files.txt)，仅出现修改后的正文。 |

准备 Python Playwright、Pillow、zstandard 和[电脑测试依赖](../agent-cu/README.md)。对照版请在 [#133 对应提交](https://github.com/CrepuscularIRIS/Hivebot/tree/b0c2553d78841664cbc76766a027b7d113856e7e)按[上轮说明](../transcript/README.md)独立构建。以下命令从本版仓库根目录运行。[双层私有 Xvfb](../quiet-replay/README.md)使用临时 HOME，CuaDriver 点击真实 Electron 控件，Playwright 注入输入与传输故障。[聊天脚本](compose.py)和[附件脚本](files.py)由统一入口启动，勿直接在登录桌面执行。

```bash
set -eu
app="$HOME/.local/opt/hivebot-send-recovery-v2"
old="$HOME/.local/opt/hivebot-transcript-v2"
rel=resources/app/node_modules/ds-bot/src/host
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/{task-draft,routine-mentions}.test.mjs
node "$p/routine-mentions/verify.mjs" "$app/$rel/upstream/page-kit" "$app/$rel" "$old/$rel"
bash "$p/inbox/replay.sh" "$old" "$out/before" send-recovery baseline
bash "$p/inbox/replay.sh" "$app" "$out/check" send-recovery recover "$old"
for mode in changed draft normal; do bash "$p/inbox/replay.sh" "$app" "$out/$mode" send-recovery "$mode"; done
bash "$p/inbox/replay.sh" "$app" "$out/files" send-files
bash "$p/inbox/replay.sh" "$app" "$out/group" routine-mentions group
bash "$p/inbox/replay.sh" "$app" "$out/live" routine-mentions
(cd "$p/send-recovery" && sha256sum -c SHA256SUMS)
```

[构建](build.txt)通过 728 项，跳过 Windows 专用探测 1 项。[专项测试](tests.txt)11 项包含在[检查](checks.txt)的 145 项 Node 测试中。另有 7 项 Python 测试与 42 项文档检查。[运行时摘要](runtime.txt)用于校验本轮安装目录。UI 证据使用回环模拟模型。输入法验证只覆盖 Chromium 合成事件和键码 229。未验系统输入法、真实断网、真实模型、两窗口同时写入、跨设备和 Windows 桌面。

## 数据与回退

本机 localStorage 的 `hivebot:task-picks:v1:<chat>` 只记录任务编号、版本摘要和可空请求号。没有保存确认、指令、正文、附件或密钥。写入前比较旧值，无法保证多个窗口同时写入的原子性。存储不可用时停止新的任务投递。核对按原聊天、任务次序、版本及请求号查本机记录。手机和页面不可调用。

回退前先在原聊天核对未决回执并记录结果，暂停测试任务，完全退出应用并备份个人数据目录。运行 `"$HOME/.local/opt/hivebot-transcript-v2/hivebot/integrations/rakazo/local-start.sh"`。旧版忽略新增的本机提醒，不能撤销已完成的投递。不要为清理提示删除整个用户目录。实测回退覆盖已核对的临时团队，未覆盖执行到一半的强制降级。

[发送恢复草稿 PR #134](https://github.com/CrepuscularIRIS/Hivebot/pull/134) · [自动检查](https://github.com/CrepuscularIRIS/Hivebot/pull/134/checks) · [实现 76ad406d](https://github.com/CrepuscularIRIS/Hivebot/commit/76ad406d58e7ccd48f42993621ea7ff051547bcb)
