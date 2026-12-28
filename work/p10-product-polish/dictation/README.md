# 按住说话 · Local 3 集成分支

在 **设置 → 模型 → DeepSeek 服务** 找到 **[按住说话](settings.png)**。默认关闭。开启只改变本机输入手势，不切换服务或授予麦克风权限。语音识别仍要在 DS-Bot 配置，使用自己的账号。录音可能由所选服务处理。

- 选择聊天，按住麦克风，看到录音条后说话，松开追加到草稿。短于 350 毫秒视为[轻触](tap.png)，不转写。按住时上滑 64 像素锁定，松开后可继续说话。用键盘激活也可免手持。点勾结束，按 Esc 或点取消放弃当前录音。
- 如有选中的文字，按住模式将新文字放在末尾。不会自动发送。尚未取得录音权限时松手会取消本次操作。切换会话会使旧请求失效。
- [尚未配置语音模型](unavailable.png)时，按住会提示设置。关闭[开关](off.png)恢复原生点击模式。无需系统级快捷键。
- 原生录音、转写、波形、时长限制和语音设置归 DS-Bot 与 DSH。Hivebot 负责手势、本机开关、迟到结果保护和安装检查。与 [Rakazo 的手势](https://github.com/elie222/rakazo/blob/e1279b9c01873a980600914832028f3fe4a47850/apps/web/src/pages/shell/composer/hold-to-talk.tsx)和[草稿条件](https://github.com/elie222/rakazo/blob/e1279b9c01873a980600914832028f3fe4a47850/apps/exact/src/thread/composer-dictation.contract)核对过。上游在空草稿等条件成立时可直接发送，本版保留手动发送。固定版和核查版四个文件[逐项校验值](upstream.txt)相同。没有复制或分发上游程序。
- [增量核对](drift.txt)仍为 95 个 ID 和 553 个接口名。保留固定表中的 board 后并集 96 项。e1279b9 新列集合字段契约，邮件从工作区契约独立出来。保留两处差异跟进。新建邮件在该版 Exact 要求主题，第 27 轮的 Hivebot 允许空主题，[后续已修正](../mail-review/README.md)。附件打开、复杂地址与跨端一致性仍缺证据。

## 验证和复盘

1. [初次失败](initial.txt)包括无 DOM 测试没有窗口监听器、测试替身将 null 引用当作输入框。前者改为不订阅，后者用未定义的初值标识清理函数。第一次桌面测试选择了屏外标题，驱动拒绝点击。改为滚动到开关。第二次轻触得到了手势提示，修正原先将轻触当成长按的测试。
2. [构建与检查](checks.txt)含 252 项通过、1 项 Windows 原生探针跳过，另一组 605 项通过。另有手势 4 组和窗口注册 5 组。安装校验追踪当前入口引用的两级语音设置模块，保留旧文件无法掩盖活动模块缺失。见[模拟升级和回退](upgrade.txt)。
3. [空 HOME 桌面实走](desktop.txt)使用隔离 Linux、真实前台点击和 Playwright。验证默认关闭、开关同步、轻触提示、长按缺少模型、保留原草稿、重启和关闭。测试拒绝实际设备访问，记录到零次设备请求。尚缺真实输入设备、识别准确度、系统撤权、触屏、Windows 和跨端验收。
4. Hive Desk 曾在[注册窗口时失败](../live-settings/ci-third.txt)。旧实现轮询 60 次，未报告具体阶段。本轮以单调时钟限制在约 15 秒内，保留窗口可见、程序路径和进程归属核查。提前退出报告退出码，其他情况区分显示无响应、窗口未出现和进程归属无法核对。测试模拟第八秒出现有效窗口、无窗口、错误进程、提前退出以及显示超时。历史失败原因仍不明确。

## 复跑

按[隔离桌面环境](../agent-cu/README.md)准备 APP、Node 24、Playwright、Xvfb、Fluxbox 和本机点击驱动。DS 为干净的 DS-Bot 0.4.15 检出，OUT 为新目录。组件测试使用 Chrome 沙箱、esbuild 0.28.2 和 React、React DOM 19.3.1。将 ESBUILD 指向可执行文件，将 NODE_PATH 指向含两个 React 模块的依赖目录。

```bash
set -eu
p=work/p10-product-polish
mkdir -p "$OUT"
node --test integrations/rakazo/hold-dictation.test.mjs
python3 -B integrations/rakazo/workspace_test.py
python3 -IB "$p/organization/installation.py" "$APP"
bash "$p/inbox/replay.sh" "$APP" "$OUT/desktop" dictation
python3 -IB "$p/dictation/gesture.py" "$DS"
bash "$p/demo-local/rehearse.sh" "$APP" "$OUT/demo"
bash "$p/team-mail/observe.sh" "$OUT/pressure.txt" bash "$p/soak/run.sh" "$APP" "$OUT/soak" 20
(cd "$p/dictation" && sha256sum -c SHA256SUMS)
```

## 补充证据

[手势组件实走](gesture.txt)从上游固定源码应用本轮补丁，在离线 Chrome 中挂载 ComposerVoice。使用真实指针和键盘事件，假录音、假识别服务以及简化的输入框。复用了 DS-Bot 的模型目录和转写请求组装。松开后只调用一次识别，保留原稿，锁定后松开不提交，Esc 放弃。分别延迟目录、权限和识别响应，检查提前松手或切换聊天后无过期结果写入。不能据此声明设备可用或真实识别成功。

同一构建的 [三遍演示](timing.txt)为 97、97、93 秒。[回环模型 20 轮](soak.txt)用时 124.52 秒，第十轮替换 Host，5.00 秒后复查历史。重启核对 20 个房间和文档、80 次调用，无重放。[资源采样](pressure.txt)的内核内存终止计数未增加。[台账](ledger.txt)按原始 88 项与补充项分别检查。
