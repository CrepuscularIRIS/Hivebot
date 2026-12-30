# 在聊天中显示 X 帖子链接

本轮仅改变桌面 Markdown 的显示。让 Bot 把帖子链接独占一段，前后留空行。点击卡片前往原地址，或单独复制链接。行内引用、代码、图片链接和普通网址保留 DS Bot 的行为。

[中文](zh.png) · [浅色](light.png) · [深色](dark.png) · [390 像素](narrow.png) · [Local 4 外链确认](confirm.png) · [测试记录](checks.txt)

卡片只显示原始链接路径中的账号、域名、帖子 ID 和消息自带的链接文字。账号没有经过验证，链接文字可能由模型生成。它不读取帖子、头像、引用关系或互动数，也不发送评论。测试示例里的标题和地址仅用于检查布局。

- DS Bot 负责 Markdown 清洗、外链处理、剪贴板接口和图标。Hivebot 识别独立的 HTTPS 帖子链接，在已清洗的段落中渲染卡片。Local 4 保留站点确认设置。没有添加脚本、嵌入页面或账号权限。
- 本轮对照的是用户提供的 Grok Bot 截图，内部实现未知。将来如需原帖和互动，可分别评估 [X 官方嵌入](https://docs.x.com/x-for-websites/embedded-posts/overview)、[跳转到 X 回复](https://docs.x.com/x-for-websites/web-intents/overview)和[用户授权后应用内发布](https://docs.x.com/x-api/posts/create-post)。均未接入。
- 2026-12-29，沿用 [Ubuntu 基线](../PLAN.md)。Local 4 使用 DSH 0.3.0-rc.5，Native 共用界面使用 0.2.2-rc.5。两个临时 Linux 宿主均使用 DS Bot 0.4.15、隔离 HOME、双 Xvfb 和回环响应。初次测试未启动独立桌面，未启用 Local 4 的外链确认。按正确入口重测，取消与重启通过。网络跳转及剪贴板写入由测试拦截，未访问 X，未验证 Windows 11。
- 回退到 754e260fa 的对应源码包并重新构建即可。消息仍以原文保存，未变更数据库。

## 复验

在项目根目录运行。按 [Ubuntu 复验说明](../ubuntu-first/README.md)准备对应版本的临时应用和依赖。

```bash
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/post-link.test.mjs
bash "$p/quiet-replay/run.sh" python -IBu "$p/post-links/replay.py" "$out/native" "$NATIVE_EXE"
bash "$p/quiet-replay/run.sh" python -IBu "$p/post-links/replay.py" "$LOCAL_APP" "$out/local" local
bash "$p/quiet-replay/run.sh" python -IBu "$p/post-links/replay.py" "$LOCAL_APP" "$out/zh" local zh
python -IB integrations/windows/package.py --check
python -IB integrations/windows-native/package.py --check
```
