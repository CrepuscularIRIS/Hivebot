# 从一条消息打开侧边对话

Local 3 · 第 23 轮 · 2026-12-27 · [安装入口](../windows-local/START-HERE.md) · [上游新增功能](../comparison/routes/README.md)

在 Bot 私聊中先完成一次正常问答。把鼠标停在 Bot 回复上，点 **更多操作 → [新建侧边对话](menu.png)**。自己的消息也可以用旁边的对话图标。右侧出现独立输入框后再提问。返回主聊天时，从[原消息旁的入口](reply.png)可以再次打开它。入口会显示问题摘要，演示请使用非敏感数据。

**关闭面板会保留对话。** 侧边对话标签上的 × 会删除该条侧边对话及对应入口。删除后没有撤销按钮。第三方服务调用由用户配置的提供方计费，点击创建本身不会自动提问。请留意当前选择的 Bot 和模型。

## 实现边界

- DS-Bot 负责原生侧栏、独立草稿、侧边历史、模型调用及工具拒绝。Hivebot 在原生消息菜单增加入口，在 Host 校验所属 Bot、会话分段、事件序号与角色，用唯一请求标识合并重复创建。关联记录不复制原文。点击切换聊天后，前一个请求即使迟到也不能抢走面板。
- 消息定位只决定入口位置。提问使用该 Bot 当前的聊天快照以及同一侧边对话里此前的问答，可能包含原消息之后的内容。组聊不提供私聊入口。与[上游 Web](https://github.com/elie222/rakazo/blob/13f1b53a8489243accc96b2ad638c20457b0b483/apps/web/src/pages/shell/side-chat/use-side-chats.tsx)和[最新核查版 Exact](https://github.com/elie222/rakazo/blob/13f1b53a8489243accc96b2ad638c20457b0b483/apps/exact/src/thread/side-chat.contract)相比，完整线程、附件、源消息删除联动、远端同步与更早分段仍待验。删除源消息前如需清除侧边记录，先按标签 × 删除相应侧边对话。
- 适用本机可写、未隐藏、未归档的私聊。原有 /side 和原生标签继续保留。回退前退出应用并使用上一版本，旧版可能不显示入口，原生侧边文件仍留在本地。没有更改 Pstack、五模型路由或授权。
- [第 22 轮版本](../deep-links/drift.txt)与[本轮增量核对](drift.txt)都是 95 项、553 个 RPC 名称。新核查版增加 Exact 侧边对话和手机配对声明。固定表仍是 88 项，两版并集 96 项。按[三个接口](routes.tsv)记录对应行为，尚未完成跨端验收。

## 测试与复核

[实走输出](run.txt)来自空 HOME、Linux x64、隔离 Electron、回环模型。已测主聊天和侧边对话的[草稿](restored.png)、[重启恢复](restart.png)、[迟到响应](late.png)、[多个入口](prompt.png)、单个标签删除和群聊隔离。连续两次模拟工具请求，出现[拒绝提示](refusal.png)，模型没有收到工具结果。DS-Bot 的 aside 请求仍带工具定义，侧边处理不会派发模型返回的工具调用。另有[故障模拟与并发校验](checks.txt)和[安装回退模拟](upgrade.txt)。没有向真实模型、远端服务或 Windows 真机发出此次测试请求。

按[本机链接测试的环境准备](../deep-links/README.md)，仓库根目录执行。APP 指向本轮独立构建目录。复查功能清单时按[增量表说明](../comparison/routes/README.md)配置 NODE_PATH 并传入三个已核对的上游源码目录。

```bash
set -e
p=work/p10-product-polish
node "$p/side-chat/verify.mjs" "$APP"
python3 -IBu "$p/side-chat/desktop.py" "$APP" "$OUT/side-chat"
RAKAZO_CHECK_REV=13f1b53a8489243accc96b2ad638c20457b0b483 python3 -B "$p/comparison/routes/dec27-exact.py" "$ED5775F" "$REF7803" "$REF13F1" | diff -u "$p/side-chat/drift.txt" -
(cd "$p/side-chat" && sha256sum -c SHA256SUMS)
```

[三遍演示](timing.txt)分别为 105、101、101 秒。[20 轮](soak.txt)耗时 135.59 秒。两者均为通用主路径回环回归。另核对[匿名下载、快进和干净检出](public.txt)。Git 使用 Linux 上的 Windows 换行设置，完整交互仍需 Windows 真机。
