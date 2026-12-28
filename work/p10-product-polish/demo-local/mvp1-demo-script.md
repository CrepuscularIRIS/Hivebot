# Hivebot Local 3 · 从群里派工到桌面交付

2026-12-27 · [PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164) · Linux 桌面自动演练 · [计时原件](timing.txt)

## 两分钟主流程和 30 秒可选演示

在本地用浏览器打开 [index.html](index.html)，保持 shots 目录和 timing.txt 在旁边。按左右方向键切换，点击截图可放大。GitHub 网页只显示源码。前 11 张图取自 84869fcfa 的首轮实走，后 5 张图为独立的浏览器分享实测。现场若要看真实运行，请用下方复跑命令，预留约六分钟。

| 时间 | 画面 | 操作和核对 |
|---|---|---|
| 0–15 秒 | 1 | 空团队在界面选回放模型，等 Chief 问候。说明模型按剧本回复，应用、工具、文件操作都实际运行。 |
| 15–45 秒 | 2–5 | 让 Chief 建 Finch01 和 Lab01，群里点名让它交付 Proof01.md。核对单条请求、回复和交付卡。脚本在写完文件后终止测试 Host，等自动恢复，再完整重启应用。打开卡片，核对 Release 01 和核对人。 |
| 45–75 秒 | 6–7 | 切换到另一个临时团队。两位成员同时交付 brief.md，分别打开核对 Blue 和 Green。输入中文并在相似的名字中用键盘选第二项“小禾”，避免派给“小禾二号”。 |
| 75–105 秒 | 8–10 | 展开、折叠再打开群头，只有一条请求。只读预览后审批仍待处理。脚本在测试窗口点 This time，授权仅限当前会话。观察小禾在隔离的 Hive Desk 创建 Ship demo，用 Ctrl+S 导出并交付 Markdown。 |
| 105–120 秒 | 11 | 重启后再打开文件。确认归属、内容、单张卡片、其他聊天没有收到文件，也没有留下长期授权。展示计时原件。 |
| 120–150 秒 | 12–16 | 可选。浏览器保存分享文件，选择 Finch，核对群聊和个人草稿互不影响，手动发送。扩展和选择器由 Hivebot 开发，草稿和附件由 DS-Bot 提供。见[独立实测](../share-in/README.md)，不计入下面三遍计时。 |

Chief、TEAM_TOOLS、会话、审批和预览来自 DS-Bot。DSH 驱动桌面输入。Hivebot 负责集成、点名交互、工作桌面、交付关联、恢复和回归脚本。第二段通过测试接口预置团队，与第一段使用独立 HOME。两段都保留审批，只有脚本在隔离测试会话内作出选择。

## 三次连续运行

| 遍次 | Chief | 并发和桌面交付 | 合计 | 重启后文件 |
|---|---|---|---|---|
| 1 | [46 秒](chief-1.txt) | [57 秒](desk-1.txt) | 103 秒 | [首段](shots/document.png) · [次段](shots/reopened.png) |
| 2 | [46 秒](chief-2.txt) | [56 秒](desk-2.txt) | 102 秒 | [首段](document-2.png) · [次段](reopened-2.png) |
| 3 | [45 秒](chief-3.txt) | [54 秒](desk-3.txt) | 99 秒 | [首段](document-3.png) · [次段](reopened-3.png) |

同一命令连续完成，无人干预。每遍两段各有 4 和 13 次工具调用，后者包括并发任务。Host 恢复及历史核验用时 6.30、6.40、6.38 秒。计时包含启动、重启和核验，不含安装。隔离 GTK 测试应用报告 IBus 找不到 machine-id，中文组合输入通过受控浏览器事件验证。未验证 Windows 输入法。

Ubuntu 24.04.5 x64，Z790 EAGLE AX、i9-14900K。DS-Bot 0.4.15，DSH 0.3.0-rc.5，Node 24.24.0，加载 Pstack。使用本机回环模型和测试数据。chief 日志中的 ZIP 为 hivebot-sand.zip 外观包。未调用外部模型，未验收五模型自主派工、Windows 真机、独立安装或外组签收。

## 在 Linux 复跑

在仓库根目录执行。准备含 Pstack 和 Hive Desk 依赖的[测试构建](../agent-cu/README.md)、Python venv、可用的 Electron 沙箱、中文字体和[隔离桌面](../quiet-replay/README.md)。将 app 指向该构建。不要指定个人资料目录。演练不需要 API Key。

```bash
set -e
p=work/p10-product-polish
out=$(mktemp -d)
python3 -m venv "$out/env"
"$out/env/bin/python" -m pip install --only-binary=:all: -r "$p/soak/requirements.txt"
export PATH="$out/env/bin:$PATH"
app="$HOME/.local/share/hivebot-win/current"
bash "$p/demo-local/rehearse.sh" "$app" "$out/show"
(cd "$out/show" && sha256sum -c SHA256SUMS)
(cd "$p/demo-local" && sha256sum -c SHA256SUMS)
```

已安装 Google Chrome 时，另跑 `bash "$p/quiet-replay/run.sh" python -B "$p/demo-local/check.py" "$out/gallery"`。两种视口的[离线浏览结果](gallery.txt)只覆盖讲解页。

## 中止和回退

失败时脚本停止，保留输出目录内的 timing.txt 和相应日志。结束测试进程后换新目录重跑三遍，保留失败轮次。若现场断网可改用本地截图并明确告知观众。不要开启 Always 或扩大 Chief 权限。演练本身不替换日用安装。若另行试装了新版，Linux 退出后切回原构建，Windows 按[安装说明](../windows-local/START-HERE.md)执行 Rollback.cmd，保留个人数据。
