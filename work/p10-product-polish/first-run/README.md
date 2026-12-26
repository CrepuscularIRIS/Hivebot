# Hivebot · 首次打开与演示

2026-12-26 · [Linux 验证基线](../rc5/README.md) · [迁移计划](../comparison/PLAN.md) · [版本摘要](runtime.txt)

## Linux 本机预览

本机已另装下列副本，不改变默认启动器。其他 Ubuntu x64 机器按[安装教程](../engine03/README.md)使用本次代码、自备 DS-Bot 0.4.15 安装包，输出目录改为 hivebot-preview。先退出其他 Hivebot 0.3 版本。本机入口使用 `/.local/share/hivebot-local-03，连接器使用 `/.local/share/hivebot-rakazo-03。

```bash
app="$HOME/.local/opt/hivebot-preview"
"$app/hivebot/integrations/rakazo/local-start.sh"
```

- 首次进入，点 Chief 开场卡的 **Explore Hive Desk**。有可用模型时走正常选择流程，随时可从 Computer → Hive Desk 或 Ctrl+K 搜索进入。
- 初始仅查看。点 **Take control** 后按 Ctrl+N 建任务，输入任务名，Tab 填日期，回车保存。Shift+Esc 释放操控。详见[按键与注意事项](../keyboard/README.md)。
- 要让 Bot 工作，返回开场卡选择登录或 **Open settings to set up a custom model**，点 **Add a provider**。接收者使用自己的模型与凭据。可在本机手动操作并不代表模型就绪。无需为试用开启 Bot 的电脑操控权限。
- 回退时保存编辑，退出本版，运行 hivebot-keyboard 目录下的相同启动器。模型选择与会话文件没有格式变化。回退版从侧栏或搜索打开桌面。

## 对照与证据

[上游引导](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/onboarding/Onboarding.tsx)涉及问卷、模型和首个成员。这里复用 DS-Bot 的 Chief、登录与模型配置页，Hivebot 增加本机手动体验入口。入口与命令搜索复用同一视图，保留原生按钮、图标、动效和侧栏。没有写入引导完成标记。

| 场景 | 实测 |
|---|---|
| E01 · Linux 真实桌面 | [旧首屏](../comparison/evidence/hive-launch.png) → [当前开场卡](first.png) → [只读桌面](opened.png) → [点击新建](locked.png)未出现编辑器 → [Esc 返回](back.png) → [原生配置](settings.png)。[CU 前台动作](actions.txt)由 DS-Bot 内嵌 CuaDriver 0.28.0 执行，无模型或密钥。 |
| 边界 | [Playwright](check.txt)在空 HOME 验证初始与退出后模型均为空、成员 ID 不变、自动操控保持关闭。[重启后 680×730](small.png)开启减少动效，回车打开，退出后仍可[添加模型](small-providers.png)。[连接器模式](connector.png)没有本机入口。 |
| 回归 | [构建与健康](build.txt) · [命令面板 CU](palette.txt) · [键盘 CU](keys.txt)。首次窄窗误以侧栏是否显示判断配置页，窄窗默认收起侧栏。现验证 Add a provider 按钮。 |

E01 已验证可发现的入口，尚未计时新人安装。onboarding 保留部分完成。上游问卷、真模型接入、首个成员完整引导、实际服务、跨平台表现仍需逐项复验。

## 重放

按[键盘回放](../keyboard/README.md)准备 Xvfb、英文 Tesseract、Python Playwright 和依赖，在仓库根运行。下方用真实隔离桌面与独立窗口断言分别核验。窗口断言的内屏为纯测试显示器。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
bash "$p/first-run/cu.sh" "$app" "$out/first"
bash "$p/rc5/cu.sh" "$app" "$out/search"
bash "$p/keyboard/cu.sh" "$app" "$out/keys"
xvfb-run -a -s '-screen 0 960x600x24 -nolisten tcp' bash -c '
  touch "$(dirname "$XAUTHORITY")/appearance"
  export INNER=$DISPLAY INNER_AUTH=$XAUTHORITY
  exec xvfb-run -a -s "-screen 0 1320x860x24 -nolisten tcp" python -uB "$@"
' -- "$p/first-run/check.py" "$app" "$out/check"
(cd "$p/first-run" && sha256sum -c SHA256SUMS)
```
