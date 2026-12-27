# M1 · 从 DS-Bot 原生搜索打开本机工具

2026-12-26 · [迁移表](../comparison/FEATURES.md) · [上轮引擎恢复](../recovery/README.md) · [本机副本摘要](runtime.txt) · [构建与健康](build.txt) · [适配器单测](unit.txt)

## 如何试用

此 Linux 机器可直接运行下方测试副本。请先退出其他 0.3 版窗口。同一个用户的本机入口复用 hivebot-local-03 数据目录，原有的 0.2 演示安装不变。无需模型密钥即可试用搜索与本机工具。其他机器按[构建教程](../engine03/README.md)从本分支构建，输出目录命名为 hivebot-commands。DS-Bot 安装包由使用者自备。

```bash
app="$HOME/.local/opt/hivebot-commands"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

点击左上角放大镜或按 Ctrl+K。搜索 Hive Desk 或「看板」，按回车先进入只读桌面。需要操作时再点 Take control。搜索 computer 后用下箭头选 Computer control 可查看权限。搜索 shell 回车会打开 DS-Bot 本机终端，和 Hive Desk 内的隔离终端是两个环境。搜索成员名时按 Ctrl+1 至 Ctrl+9 可选择过滤后的前九位成员。

| 核查点 | 结果与证据 |
|---|---|
| E02 找不到本机桌面 | [初版失败](first-failure.png) → [原生搜索结果](match.png) → [回车进入](opened.png) → [只读点击 New task](locked.png)。没有弹出新建框。 |
| 原生设置 | [方向键选中](choose.png) → [权限页](control.png)。开关保持关闭。 |
| 英文别名 | [shell](alias.png) → [终端页](terminal.png)。没有运行命令。 |
| 快捷键与输入 | [过滤后的数字提示](number.png) → [进入 Scout](scout.png)。通过中文「看板」进入只读模式，Esc 返回后草稿保持。文件、终端、操控、日程、技能、插件各验证一次关键词命中。 |
| 重启与小窗 | 680×730、减少动效、Sand 深色下用 Ctrl+K 呼出[搜索](narrow.png)。上下选择后回车打开[内屏容器](narrow-desk.png)。独立的窗口测试未启动 GTK，内屏为空。 |

[CU 操作记录](actions.txt)使用 @trycua/cua-driver 0.28.0 控制真实 Linux 桌面，空 HOME、无模型、双 Xvfb、外层 1320×860，内层 960×600。[窗口自动化](check.txt)另用临时资料和 litellm/ui-replay 创建两位成员。内屏为测试显示器，仅验证窗口与按键。基线同[总计划](../PLAN.md)，仍为 DS-Bot 0.4.15、DSH 0.3.0-rc.4、Node 24.24.0，包含 Pstack。

## 迁移范围和纠错

按 Rakazo 固定提交的[搜索与序号键](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/command-palette.tsx)和[动作注册](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/shell/use-palette-actions.ts)对照。DS-Bot 已有搜索、建 Bot、建群、分组、快捷键页、设置、浏览器、动效与键帽。本轮为本机入口增加 7 个动作、中英文关键词和成员数字键。命令可用性由本机桥和原生接口决定，不向远端配置开放本机控制。常用动作归属见[源码](../../../integrations/rakazo/commands.mjs)。

初版误以为通用 overlays.js 就是桌面入口。构建和单测均通过，实际搜索仍无结果。查到 Electron 用 app/ui/src/overlays-lazy.js，改接此入口、等原生面板退出后再打开桌面。首次自动化的空 Xvfb 缺少启动器创建的 appearance 文件，窗口测试后续在独立测试目录补齐。窄窗口默认收起侧栏，改用原生 Ctrl+K 打开。

**command-menu 保留部分完成。** 还需逐个对照最近 5 个页面与标题搜索、成员描述和预览文本、私有空间、连接应用、模板与导入、全部设置项、外观选择、远端入口和 Windows 快捷键。E03/E04 的接管中 Esc 和 Tab 属于另一个场景。

## 复跑与回退

在仓库根执行，依赖见[本机版说明](../local/README.md)和[恢复测试](../recovery/README.md)。第一条脚本还需 tesseract-ocr 与英文语言包。安装副本验证时，固定等待 360 ms 偶尔导致[输入过早](early-input.png)，驱动返回成功但未出现搜索词。改为识别窗口文字再输入，逐步核对屏幕，选中行和只读效果仍需核图。第二条用 Playwright 对窗口状态作断言。

```bash
PA=work/p10-product-polish/palette
tmp=$(mktemp -d)
bash "$PA/cu.sh" "$app" "$tmp/cu"
xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp' bash -c '
  touch "$(dirname "$XAUTHORITY")/appearance"
  export INNER=$DISPLAY INNER_AUTH=$XAUTHORITY
  exec xvfb-run -a -s "-screen 0 1320x860x24 -nolisten tcp" python -uB "$@"
' -- "$PA/check.py" "$app" "$tmp/check"
node --test integrations/rakazo/*.test.mjs
(cd "$PA" && sha256sum -c SHA256SUMS)
```

回退时退出新版本，使用 e4568e63 单独构建的目录，或切回本机 hivebot-dsh03。后者也会回退宿主自动恢复。未替换默认启动项，不需要清空资料。
