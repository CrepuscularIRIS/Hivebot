# Windows Native · 17 项开发复验

2026-12-29　基于 main 的 fbceeb84d（#168）。[目标原文](../GOAL.md) · [接收方复测](../WIN11-CHECK.md) · [安装、升级与回退](../START-HERE.md)

**最终构建 c046d4747**　[Windows 现场截图、核对结果和追加测试](c046d4747/README.md)。六个托管检查通过。安装和自检耗时 26 分 59 秒，不含安装前置依赖。版本、SHA 和测量范围分开记录。

**稳定性**　[连续派工](continuous.png) · [群内交付](delivery.png) · [逐轮日志](stability.txt)。9a5fa42e1 上先后运行密集派工和等待首次自动复核两种模式。每次在同一个隔离团队连续执行 20 个任务，各有 20 个独立结果，重启后再查群记忆。另有英文与中文控制回放，以及 3 次独立的私聊拒绝 → 群聊派工 → 审批 → 目标回执 → 撤权。测试脚本代按审批，Xvfb 目标自己更改标题，不能据此认定 Windows 点击成功。

**本轮完成了哪些检查**　[测试摘录和套件摘要](tests.txt)包含 Node 79 项、Python 9 项、临时宿主插件 4 项、隔离记忆 7 项。另见 [Electron 回放](replay.txt)。每个场景使用独立数据。表内“待验”必须在对应环境补证。未用个人配置或真实模型密钥。

| 编号 | 本轮改动和可复查结果 | 仍需核对 |
|---|---|---|
| P0-01 | [仅查看练习](inspect-component.png)单列检查，私聊任务不含点击或群派工。拒绝时零截图、零输入。 | Windows 11 的 B 窗口一次点击和回执匹配 |
| P0-02 | 同名或截断后重名的窗口不可误选，授权前重查 ID、标题、焦点。取消后丢弃迟到视频。 | 真机原生菜单、切换前台和全屏 |
| P0-03 | 反复切换审批只能保留一个预览入口。权限取消和成员切换后旧帧失效。 | 实际驱动接管、交还、撤权 |
| P0-04 | [记录起点](usage.png)后七位成员从零对比，派工后六位有增量。探针不计入群用量，M4 限流可单独重试。 | 五路外部提供商、真实任务和账单 |
| P0-05 | 自动复核只新增当批用户完整原句。虚构内容、跨私聊、删改和截掉否定词的反例均有测试。重启回读项目群。 | 实际长期项目。引用原话仍可能误解转述 |
| P0-06 | 合成音频跑过打断、断麦、切换设置、手动恢复和挂断。等待授权时切入后台不可开录。 | 真实权限弹窗、设备与声学回声 |
| P0-07 | [通话内追问](followup.png)按会话区分问题，已回放回答、拒绝、超时和挂断。应用内来电默认关闭。 | 双向真人通话。无电话网外呼 |
| P1-01 | 指定已有 WSL2 发行版，增加[来宾浏览器](browser.png)导航、刷新、笔记快捷键。 | Windows 11 运行 V、S，发行版及依赖检查 |
| P1-02 | 切换成员后清空旧画面，回放共享目录、过期写入拒绝和私有文件重开。 | 跨 Windows 与 WSL2 的工作区切换 |
| P1-03 | 两个 WebKit 浏览器读取不同随机文件，复制到各自笔记后查实际落盘。快速降权再恢复也使前次审批过期。 | 双来宾在 WSL2 实跑。原生应用仍共享 Windows 登录桌面 |
| P1-04 | 输入评论期间禁止改派或改标题。新建、分派、拖动、冲突拒绝、评论和回群均已回放。 | 真机小屏与输入法 |
| P1-05 | [版本冲突](conflict.png)保留草稿，显式另存私有副本，原件及旧共享关系保持独立。 | 实际双人同时编辑与撤销分享 |
| P1-06 | [单屏三档缩放九点复测](c046d4747/supplement.txt)通过。混合缩放、重复显示器标识和拓扑切换有单测。实测单窗口取消、迟到裁剪和手动发送一张图。 | 物理混合 DPI 多屏、托盘热键 |
| P1-07 | 一条子任务读失败仍保留其他运行和完成项。回放失败归属、跳转和重启。 | 长任务持续负载 |
| P1-08 | 换包、槽位等清除旧激活意图。临时仓库中 1.0.1 [损坏回退](rollback.png)，重试安装 1.0.2，跳过 1.1.0。验证重启和卸载。另实测[公开文本技能](c046d4747/public-preview.png)的导入与撤销。 | 受信外部 DSH 可执行包。可选自动补丁仅限符合条件的停用包 |
| P1-09 | 月历、核对原文、独立纪要、删除和重启。录音中断或撤回同意后不写入迟到转写。 | 真实会议和设备 |
| P1-10 | 通知按实例去重，旧回调不能覆盖下一条。回放静音、键盘定位和减少动效。 | Windows 11 系统通知横幅和免打扰 |

### #169 交叉复查与第二轮

- [首轮 Ubuntu 失败](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52559964250/job/162624283280)在 skill-directory/verify.mjs 第 92 行复现。旧测试没有成员状态，补入空成员表。生产逻辑缺失成员状态时拒绝变更。插件目录先回滚再发布可能改变顶层插入顺序，修正版本比较后再核对内存和磁盘。见[本地复跑](recheck.txt)。
- 在已有临时或长期授权的成员上，DS Bot 可以直接返回截图，用户没有机会拒绝。练习页会提示清除授权，保留已有决定。验证 Desktop 禁用、撤销后恢复，Observer 权限不变。
- [测试摘录](tests.txt)和 ZIP 摘要对应第二轮构建。[第一轮 Electron 回放](replay.txt)与[稳定性记录](stability.txt)对应 9a5fa42e1 及其集成过程。最终 Windows 结果单独查 PR 的 Actions。

### 从反例到复验

- 桌面入口和窗口预览原先同用成员 ID，集成时出现 8 个预览按钮。给桌面入口加独立键，并在授权切换后断言窗口数量。单窗口裁剪测试的等待表达式也被 CSP 拒绝，改成函数回调，保留安全策略。
- 自动记忆的初稿能把“不要允许自动发布”截成“允许自动发布”，也可能覆写无关条目。交叉复查后限制完整句子和可用动作。Lead 显式工具和人工面板保持独立。
- 旧版插件在更新过程中若状态改变，可能继续使用先前的启用决定。现在重新检查版本与停用状态，失败后必须读回旧版本才能报告已恢复。

### 复现

使用 [原生基线和临时宿主步骤](../GOAL.md#成员电脑)，Ubuntu 24.04.5 x64、Node 24、Electron 44.7.0，DS Bot 0.4.15、原配 DSH 0.2.2-rc.5。复用缓存依赖，在临时目录重新应用 renderer.apply 与 pstack.stage 并构建界面。模型协议在回环地址上运行，音频由测试生成。中文练习图来自同版隔离组件，其他图来自临时 Electron 或来宾。下列命令从仓库根目录运行，DS_SRC 指有 app/node_modules 的同版上游源码，APP 指临时宿主可执行文件，OUT 指新建的测试目录。先按 quiet-replay 说明准备 Xvfb 和 Fluxbox。

```bash
G=integrations/windows-native
W=work/p10-product-polish/windows-native
python3 -X utf8 -IB "$G/native_test.py"
node --test "$G"/*.test.cjs "$G"/{call-state,desk-pool,minutes,native-view,plugin-patch,point,route-check,subagent-state}.test.mjs integrations/rakazo/{notice-policy,pstack-policy}.test.mjs
HIVE_TEST_APP="$(dirname "$APP")/resources/app" node --test --test-force-exit "$G/plugin-host.test.mjs"
python3 -IB "$W/parallel/review.py" "$DS_SRC"
python3 -IB "$G/package.py" --check
python3 -IB integrations/windows/package.py --check
python3 -IB -m zipfile -e downloads/Hivebot-Windows-Native.zip "$OUT/kit"
guests="$OUT/kit/$G"
cp "$OUT/kit/integrations/rakazo/screen.py" "$guests/"
node "$guests/desk-probe.mjs"
node "$G/desk-browser-smoke.mjs" "$guests" "$OUT/browsers"
replay() {
  local scenario="$1"
  shift
  bash work/p10-product-polish/quiet-replay/run.sh python -IB "$G/$scenario.py" "$OUT/$scenario" "$APP" "$@"
}
replay smoke --window-fixture
replay control_smoke --live-preview
bash work/p10-product-polish/quiet-replay/run.sh python -IB "$W/same-team.py" "$OUT/burst" "$APP" --burst
bash work/p10-product-polish/quiet-replay/run.sh python -IB "$W/same-team.py" "$OUT/normal" "$APP"
for name in board pages subagent notice market project patch team point point_window crew voice desk workspace; do
  replay "${name}_smoke" || break
done
```

[Windows 托管流程](../../../../.github/workflows/windows-native.yml)从 ZIP 构建并运行隔离驱动和宿主测试。[双平台流程](../../../../.github/workflows/rakazo-contract.yml)另测来宾。请以 PR 对应提交的 Actions 结果为准。Windows Server、合成流和回环响应各自有适用范围。
