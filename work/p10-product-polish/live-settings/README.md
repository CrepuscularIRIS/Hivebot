# 在 Hive Desk 指点提问

2026-12-27 · Local 3 集成分支第 25 轮 · D11

## 操作

1. 在私聊中选好自己的模型。点侧栏 **电脑 → 操控权限**，或 **设置 → 工具 → 电脑操控**。在 [Hive Desk 设置](settings.png)将 **指点提问快捷键** 从默认的 **关闭** 改为 **Alt+P** 或 **Alt+J**。这项设置不会开启 Bot 操控，也不会修改系统快捷键。
2. 返回 **电脑 → Hive Desk**。点 **指点提问** 或在此面板按所选组合键。看到[标注提示](point.png)后单击要问的位置。按 **Esc** 可取消标注。使用接管时，**Shift+Esc** 立即结束接管，Bot 仍保持暂停。
3. 在[原聊天草稿](draft.png)核对缩略图、已有文字和问题。截图仅来自独立的 Linux 桌面，保存在初始工作区 Hive Desk 目录。确认不含敏感信息后自行决定是否发送。移除附件不会删除磁盘上的截图。
4. 回到[操控权限](off.png)选 **关闭**。仍可用按钮发起标注。其他应用和文本输入框不接收这项快捷操作。若系统占用了按键，请换另一项或使用按钮。

## 证据与边界

[初版截图](draft-before.png)中问题紧贴原稿末尾，按光标插入还可能替换选区。改成只对标注提问追加新段落。复测先全选原文，再核对[原稿、空行、提问与附件](draft.png)。

- DS-Bot 提供设置分组、选择控件、聊天草稿、附件上传和 Bot 权限。Hivebot 提供独立桌面、指点标注、窗口内快捷键与接管控制。设置保存在当前桌面应用的本地存储中。不会注册系统级组合键、读取 Windows 宿主桌面或启用麦克风。
- [版本清单](drift.txt)对应上游 [PointAskSettings](https://github.com/elie222/rakazo/blob/068c0ea6a893c9a682d3dc212be9bfd7d3ded772/apps/web/src/pages/settings/PointAskSettings.tsx)和[桌面入口](https://github.com/elie222/rakazo/blob/068c0ea6a893c9a682d3dc212be9bfd7d3ded772/apps/desktop/src/main/point-ask/point-ask.ts)。实时语音、全局与托盘入口、操作系统权限和跨应用指点仍待核。系统快捷键有干扰历史，本轮限于 Hive Desk。
- [Linux 实走](run.txt)使用独立 HOME、两个 Xvfb、Electron、原生鼠标驱动、Playwright 键盘及断言。设置、取消、保留旧草稿、单个附件、接管退出、重启和关停已复现。模型由回环测试环境配置，本例没有发送聊天。[按键单测和安装检查](checks.txt)包括输入法组合状态、AltGr、存储不可用、缺失或失效的设置页面。[升级及回退](upgrade.txt)模拟 WSL。真实 Windows 交互、中文输入法和独立签收仍待核。
- 首次脚本按一级菜单寻找 Computer use 超时，实测它在 Tools 分组内。第二次用例未选模型，输入框按预期禁用。最终脚本准备回环模型后从 Computer → Control 进入。安装检查测试的临时目录最初漏复制 computer 页面，已补全，并保留删除和替换页面后必须失败的断言。

## 复现

参照[双桌面测试](../agent-cu/README.md)准备独立组装的 Linux APP、Node 24、Playwright、Xvfb、Fluxbox 和原生点击驱动。OUT 下的 live-settings 目录必须尚不存在。按[版本复查步骤](../comparison/routes/README.md)设置 NODE_PATH 并指定三个干净的上游检出。

```bash
set -e
p=work/p10-product-polish
node --test integrations/rakazo/desk-keys.test.mjs
python3 -IB "$p/organization/installation.py" "$APP"
bash "$p/inbox/replay.sh" "$APP" "$OUT/live-settings" live-settings
RAKAZO_CHECK_REV=068c0ea6a893c9a682d3dc212be9bfd7d3ded772 python3 -B "$p/comparison/routes/dec27-exact.py" "$ED5775F" "$REF7803" "$REF068C" | diff -u "$p/live-settings/drift.txt" -
(cd "$p/live-settings" && sha256sum -c SHA256SUMS)
```

### 5e7cf90a1 实测与首次失败

[三遍计时](timing.txt)与[首次稳定性记录](soak-failed.txt)分开保留。第 14 次交付后渲染进程被终止，原因未定。移出旧构建后，使用同一构建和超时设置[重跑 20 轮](soak.txt)，137.19 秒完成，重启核对 80 次工具调用无重放。[系统计数](pressure.txt)只覆盖重跑期间。

[首次 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52193379387) 的 Linux 作业通过了 20 轮，随后启动指点提问时[隔离桌面不可用](ci-first.txt)。将该步骤移到现有临时探针退出之前，保留原来的权限范围与清理逻辑。[匿名获取记录](public.txt)覆盖 Linux 上的压缩包、快进和新检出。外层任务在输出最后一项后以 143 退出，单独检查两棵工作树均干净，仍需复跑。

[第二次 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52195232387) 可打开窗口，但[未出现首帧](ci-second.txt)。桌面作业没有显式安装 screen.py 所用的系统 Pillow，子进程错误未保留，无法从旧日志断定唯一原因。将 Pillow 与 Tk 依赖对齐安装器，并在独立 Xvfb 验证系统 Python 可读取 960 × 600 图像。原测试和超时保留。[匿名获取复测](public-recheck.txt)两种检出均干净，进程正常退出。

[第三次 CI](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52196164049) 的[独立抓帧](ci-third.txt)通过，随后本机链接测试的首个 Hive Desk 窗口在约六秒的注册期内未就绪。这次还未执行指点提问。保留失败，后续区分显示器可读、来宾进程存活、窗口可见和进程归属检查。
