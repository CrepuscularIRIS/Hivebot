# Computer Use 连续操作保护

Local 3 · 2026-12-27 · 第 16 轮。沿用 DS-Bot 0.4.15、DSH 0.3.0-rc.5 和 Rakazo ed5775f。对照 [Rakazo bdad62e 的聚焦、点击和滚动保护](https://github.com/elie222/rakazo/blob/bdad62efd3a1289a6d20329fdf68bf9f0c49ec85/packages/adapters/src/computers/screens/computer-tools.ts)及[上游测试](../organization/focus.txt)。未替换基座。

## 看见“已拦截”后怎么办

在机器人的电脑操作记录里展开对应步骤。若连续三次同样的操作前后窗口画面都没变化，再次尝试会显示 **已拦截 / Stopped**。核对目标窗口、弹窗、选中控件和当前画面，换一个有效动作。可以按[聊天接管教程](../agent-cu/README.md)进入实时桌面查看。手动接管、拒绝、交还和停止沿用 DS-Bot 原流程。无需提高权限。

DS-Bot 提供操作记录、审批、接管和进程生命周期。DSH 提供已授权的截图引用与驱动。Hivebot 在原生检查之后、驱动执行之前拦截重复动作，给模型和操作记录返回原因。检查使用本地 DSH 图片的内容摘要，不额外申请截图、不保存输入文本、不从磁盘读取截图。普通文本输入和等待不参与动作匹配。

## 实验与边界

| 条件 | 结果 |
|---|---|
| [修复前截图](before.png) · [同一脚本](before.txt) | dd0f1b6a3 在 960 × 600 的测试看板空白处成功点击 4 次。脚本比对 5 帧，内容全部相同。 |
| [点击](click.png) · [驱动返回](click.txt) | 连续 3 次同位置点击成功，第 4 次在驱动前停止。改点新建任务后，输入、回车和保存仍完成，仅生成 1 个文件。 |
| [聚焦](focus.png) · [驱动返回](focus.txt) | 对同一 X11 窗口重复 bring_to_front，第 4 次被拦截。两种操作都验证拒绝不回图、预览不代批、接管中拒绝操作、交还后可读和重启重新审批。 |
| [构建和单测](checks.txt) | Linux 空 HOME 构建与重启，252 通过、1 个 Windows 专属探针跳过，另一组 605 通过。另有 7 项保护测试覆盖窗口、会话、变帧、过期、读图失败、并发返回、按键、滚动与聚焦。 |

模型为回环脚本，测试桌面为隔离 Xvfb 和真实 GTK 窗口。使用自动化审批。仅点击和聚焦在本轮走真实 Linux 驱动。原生 Windows、macOS、外部模型与人工交叉验收仍待核。

Rakazo 可在一次动作请求中取得新画面。当前 DSH 分开执行动作和读图，必须能确认同一 Bot、会话、应用与窗口上单次成功动作前后的画面。缺帧、没有读图、混合连续操作或不支持的图片标识不能推断停滞。即使画面没变，后台工作也可能有进展。此功能不能防止重复计费、网络重试或重复提交。进程内最多保留 128 个目标，匹配间隔限 60 秒，重启后清空。策略不适用于用户手动输入。

## 复验与回退

按[准备步骤](../agent-cu/README.md)取得自己下载的基座并构建本分支。APP 为本轮安装目录，OLD 为另建目录中的 dd0f1b6a3。只用脚本创建的临时 HOME 和两层虚拟屏。按顺序执行，输出目录不可复用。

```bash
set -eu
p=work/p10-product-polish
out=$(mktemp -d)
node --test integrations/rakazo/visual-loop.test.mjs
for mode in before-click click bring_to_front; do
  app=$APP
  if [ "$mode" = before-click ]; then app=$OLD; fi
  mkdir "$out/$mode"
  bash "$p/quiet-replay/run.sh" python -uB "$p/visual-loop/replay.py" "$app" "$out/$mode" "$mode"
done
(cd "$p/visual-loop" && sha256sum -c SHA256SUMS)
```

回退前停止电脑操作、接管并关闭测试实例，按[安装与回退](../windows-local/START-HERE.md)恢复上一构建。旧版不具备此保护。测试日志仅保留驱动操作与断言，省略临时系统告警。
