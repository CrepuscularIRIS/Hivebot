# Grok Bot 外观 · 2026-12-26

「将目前的DS-Bot的底座不要变. 就目前这个, 然后再可视化上, 动态效果, 用Grok Bot的UI去1比1复刻一下」

补充要求「已经没有SuperAGent了」「1比1复刻Grok Bot最新版本的效果. 加上点缀」。

## 本轮对象

桌面快捷方式经本机 dsbot 启动器指向 DS-Bot 0.4.15。当前 profile 的 bundles 为 dsh-base、dsbot-engine、语音输入和 ds-bot。按实际桌面开发独立外观包，保留这套原生团队及已有扩展。主线 debe9fa1 中的 0.4.7 课程包保持原样。

2026-12-26 查询 [Grok Bot Linux x64 稳定通道](https://api2.cursor.sh/updates/api/download/stable/linux-x64/sand) 返回 1.15.1。只读核对该版本的样式参数。旧 [B41 截图](../../b41-human-sim/evidence/two-bots.png) 与 [0.78.1 动效记录](../../grok-0.79.3-re/RE-MOTION-0.78.1.md) 仅作历史对照。

## 验收

- 在 DS-Bot 0.4.15 浅色、深色和窄窗实测。保留原生头像、通知、搜索、群聊、详情、模型和审批入口。
- 对照气泡尺寸、输入框底距、行距、主题色。检查会话切换、私聊与群聊的消息入场，重启后复查。静态参数和自测截图不能替代原版同屏逐帧比对。
- 主题单独可用。扩展动效走桌面审批，支持减少动态效果。切回 DeepSeek 时恢复原生外观。交付包不带基座、模型、密钥或 Grok Bot 代码和素材。
