# 把网页、文字或附件放进指定会话

Local 3 集成分支 · 2026-12-27 · [浏览器菜单](menu.png) · [分享预览](extension.png) · [选择会话](picker.png) · [私聊草稿](draft.png) · [群草稿](group.png) · [主动发送后](sent.png)

## 在 Hivebot 内直接分享

打开要使用的空间，在侧栏点 **＋ → 分享到会话**。输入或粘贴文字，拖入文件或点「添加文件」。可以移除单个附件。搜索一个 Bot 或群聊，点它的名字。Hivebot 在已有草稿后追加内容。核对会话、文字和附件后再发送。选择前按 Esc 退出可丢弃本次分享。已经放入草稿时，请在会话里删掉不需要的内容。

每次最多选 16 个文件，分享文字上限为 32,000 个 UTF-16 码元。附件还受 DS-Bot 的模型与大小限制。未发文字按原生草稿规则保存，未发附件只在当前页面内保留，重启前请保留原文件。切换空间会重启应用，请先切好空间。

## 可选的浏览器右键菜单

1. 使用 [PR #164 的安装说明](../windows-local/START-HERE.md#测试-pr-164-的新功能)。保留解压后的完整目录。在 Chrome 或 Edge 的扩展管理页打开开发者模式，选择「加载已解压的扩展程序」，指向仓库或解压包内的 `integrations/rakazo/share-browser`。如果设备不允许加载本地扩展，使用上面的粘贴入口。
2. 在普通 HTTP 或 HTTPS 页面选中文字，右键选「分享到 Hivebot」。也可以右键页面或链接。新标签页显示可编辑的内容。扩展会从附加的网址中去掉账号、密码、查询参数和片段。所选原文、路径仍可能包含隐私，请检查并删改。刷新预览后需要从原页重新分享。
3. 点击「保存到本地」。文件 `Hivebot.hiveshare` 是明文，请勿放进公共或同步目录。在 Hivebot 分享窗口点「添加文件」选中它。WSLg 文件选择器可尝试 Ctrl+L 输入 `/mnt/c/Users/你的Windows用户名/Downloads/`，如果浏览器另设了下载位置，请改用实际目录。按上面的步骤选择会话。完成后可删除下载文件。
4. 在扩展管理页移除该扩展即可停用菜单。扩展只申请 contextMenus 权限，不需要模型密钥。应用回退见[安装与回滚](../windows-local/START-HERE.md)。回退和移除扩展均不会撤销已经发送的消息。

## 验收和未覆盖项

[Rakazo 原版](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/exact/src/share/share.contract)提供接收、预览、选空间和会话、取消与写入草稿的行为参考。DS-Bot 提供原生对话框、头像、会话、草稿、附件和发送。Hivebot 新增[浏览器扩展](../../../integrations/rakazo/share-browser/)、[选择器](../../../integrations/rakazo/incoming.js)和[草稿交接](../../../integrations/rakazo/incoming.mjs)。导入只接受规定的格式与文字字段，拒绝指定收件人、文件路径和发送指令的额外字段。正文仍是用户输入，发送前请检查。

当前只支持已启动的本地桌面和当前空间。未覆盖系统原生分享目标、冷启动队列、空间间直接投递、移动端及 Edge、Windows 实机。保存再导入仍比原生分享多一步。本项保留「部分」。

## 复现

Ubuntu 24.04.5 x64，Z790 EAGLE AX、i9-14900K。DS-Bot 0.4.15、DSH 0.3.0-rc.5、Pstack、Node 24.24.0。使用临时 HOME、私有 Xvfb、Chrome for Testing 151.0.7922.34、真实 Electron 和 DSH。测试网页和模型 litellm/ui-replay 来自内存或回环服务。未使用真实账号和付费线路。拖放和粘贴用合成 DOM 事件，右键菜单用隔离显示上的真实浏览器。详见[构建及单测](checks.txt)和[运行记录](run.txt)。

从根目录执行。按[桌面回放](../soak/README.md)准备测试构建和 Python 环境，另需 xdotool、Pillow 12.3.0、Playwright 1.62.0 以及可用的 Chromium 沙箱。浏览器测试依赖该版本菜单的排序。CI 运行单测与桌面回放，使用等价的内存文件。

```bash
set -e
p=work/p10-product-polish
app="$HOME/.local/share/hivebot-win/current"
out=$(mktemp -d)
node --test integrations/rakazo/incoming.test.mjs
PLAYWRIGHT_BROWSERS_PATH="$out/pw" python -m playwright install chromium --no-shell
bash "$p/quiet-replay/run.sh" python -uB "$p/share-in/browser.py" "$out/ext" "$out/pw"
bash "$p/quiet-replay/run.sh" python -uB "$p/share-in/desktop.py" "$app" "$out/shots" "$out/ext/Hivebot.hiveshare"
(cd "$p/share-in" && sha256sum -c SHA256SUMS)
```

实跑从浏览器下载的文件进入 Finch，保留原来的文字和 plan.md，移除了 remove.txt。Robin 和 Release Lab 的草稿互不影响。预览和选择目标期间请求数保持 3。手动发送后请求总数为 5，其中有工具定义的请求从 3 到 4，新增这一条包含目标正文和附件名。其余一次无工具请求的用途未作判定。重启后两个未发送的文字草稿仍在，已发送草稿为空。早期断言误把建 Bot 阶段的三次请求算入分享，复跑改为核对增量与内容。
