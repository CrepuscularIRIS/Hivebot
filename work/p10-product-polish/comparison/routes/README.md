# Rakazo 路由差异复核

固定版 ed5775f 的功能表列 88 项，原始脚本报告 20 条路由差异。新版 6e903f5 增加两个工作台入口，差异变为 22 条。以下为源码证据，不能用于证明 Hivebot 界面通过，也不等于 22 个独立功能缺失。

| 编号 | 源码核对结果 | 后续验收 |
|---|---|---|
| D01 | Web 的 /app/board 跳转到集合。移动端布局声明了 board，但无相应 board.tsx 或 board/index.tsx。 | 复核群任务和集合两条路径，移动端不能靠布局声明判定通过。 |
| D02–06 | 集成、MCP、技能、模板、导入在 URL 联合类型及弹窗渲染分支中都存在。上游提取 ShellOverlay 的正则在第一个类型字段的分号处就停止，只取到 settings。 | 脚本误报。分别测操作结果、权限、失败和恢复，保留原始差异。 |
| D07–10 | 邮件、日历入口受空间应用开关控制。集合列表和详情是单独路由。 | 分别核对开关、无权、关联和更新。 |
| D11–13 | 实时设置依赖桌面桥的 pointAskSettings。侧聊和助手各有独立的右侧面板。 | 侧聊、助手、实时交互分开验收。 |
| D14–16 | 移动端反馈、组织活动和组织集成有独立页面。组织活动可筛选、分页、导出，集成按组织权限和可用性判断。 | 需独立服务测试账号和移动端验证。 |
| D17–20 | 移动端日历、集合、邮件和会话分组各有入口。 | 验证跨设备数据一致性及权限。 |
| D21–22 | 6e903f5 新增 Web 和移动工作台。 | Hivebot 只读版在 Linux 用回环服务验证卡片和回复链。原站操作和移动端待核。 |

在两个干净的 Rakazo 检出目录上分别固定到 routes.txt 内完整提交，安装 Node 24 和 Python 3。在此目录执行 `python3 audit-routes.py /path/to/ed5775f /path/to/6e903f5`，输出与 routes.txt 比较。脚本会运行两份上游 scripts/feature-map/parity.mjs，请先核对源码。

## 2026-12-27 再核

[fcdef28](https://github.com/elie222/rakazo/commit/fcdef2835cbf3aa2481590c3e8e07edf5df28f21) 与 6e903f5 的功能表、分享契约、移动分享入口和 553 个操作名一致。操作名相同不能保证参数、授权与计费行为一致。准备与 contracts.cjs 相同的 TypeScript 环境，执行 `bash check-dec27.sh /path/to/6e903f5 /path/to/fcdef28` 对照[实测](dec27.txt)。

需要另验三个退出场景。上游 [GPU 保护](https://github.com/elie222/rakazo/blob/fcdef2835cbf3aa2481590c3e8e07edf5df28f21/apps/desktop/src/main/system/gpu-fallback.ts)在 15 秒内连续三次异常时记录软件渲染选择，随应用或系统版本更新失效。另有退出期间二次启动、Windows 更新器安装时机的调整。Hivebot 的安装由 WSL 脚本管理，桌面测试指定了禁用 GPU。已有 Host 崩溃恢复不能替代以上三项验证。本次未改运行版本。

[第 9 轮补验](../../desktop-recovery/README.md)记录 Linux 受管启动、更新互斥与 GPU 故障，保留 Windows 实机项。

## 第 22 轮增量清单

[上游 a6cd9c9](https://github.com/elie222/rakazo/tree/a6cd9c99000dc097a7061678d1a0812106ad5c4b) 更新了功能表。与 7803ac6 相比，原 88 项去掉 board、新列 8 项，共 95 项。Hivebot 继续验证 [board](../../tickets/README.md)，两版并集为 **96 个 ID**。以下 8 项与路由差异有重叠。判定参照[原表](../FEATURES.md)，局部证据不能代替完整验收。

| 新 ID | 路由记录 | 状态 | 证据或下一次验收 |
|---|---|---|---|
| calendar | D08、17 | 部分 | [月历、议程与增删改](../../collection-calendar/README.md)，待测跨端同步和权限 |
| collections | D01、09、10、18 | 部分 | [本机列表与详情](../../collections/README.md)，待测多端并发与撤权 |
| dashboard | D21、22 | 部分 | [工作台](../../team-board/README.md)，待测原站操作与移动端 |
| helper-panel | D13 | 部分 | [助手侧栏](../../helper-panel/README.md)，待复核最新卡片与多端恢复 |
| live-settings | D11 | 部分 | [指点提问、面板快捷键、接管退出与重启](../../live-settings/README.md)，系统级与托盘入口、权限和实时语音待核 |
| mail | D07、19 | 待核 | [上游九项接口、数据库隔离与审批对照](../../team-mail/README.md)。Hivebot 仍需核对实验开关、邮箱授权、收件、标签、草稿和发送确认 |
| send-feedback | D14 | 部分 | [服务、账号和空间核对、编辑、确认、落库与防重复](../../team-feedback/README.md)。上游仅收类型与正文，限流保留只读副本。移动端与真实托管服务待验 |
| side-chat | D12 | 部分 | [原消息入口、独立草稿、迟到响应、关闭和重启](../../side-chat/README.md)，跨端和源消息清除联动待验 |

上游自查的 drift 从 22 变为 0，只说明新版映射与它检查的路由一致。D02–06 仍按集成、MCP、技能、模板、导入逐一复核。D15、16 在 organization 下，D20 在 chat-organize 下。bot-template-sharing 的 Exact 声明也已更新。三项均需保留原证据并复测变更。RPC 名称仍为 553，比固定版多 dashboard.list、threads.replies、models.testCompatibleModel，逐项见[接口表](../TRIAGE.md)。同名接口的字段和副作用需要另外核对。

复现时预置 Node 24 和含 TypeScript 的 NODE_PATH，在本目录运行以下命令。三个参数依次为对应提交的独立干净目录。脚本只应对可信的上游检出运行。

```bash
python3 -B dec27-exact.py "$ED5775F" "$REF7803" "$REFA6CD" | diff -u ../../deep-links/drift.txt -
```

[实测清单、定位文件和链接契约哈希](../../deep-links/drift.txt)
