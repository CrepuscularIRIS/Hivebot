# 2026-12-30 答辩复核

[演示、截图和规格变更](../../../presentation/defense-2026/README.md)。核对 [main f1b25fc6b](https://github.com/CrepuscularIRIS/Hivebot/commit/f1b25fc6b2b0521f04563f31243802aa6464029c)，共两个工作流、五个作业成功。这是该提交触发的作业范围。没有由此认定其余手测、人工审批或异组签字已经完成。

| GitHub Actions 作业 | 结果与范围 |
|---|---|
| [Windows 驱动](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52682919352/job/163041105611) | 成功。驱动检查与群聊验收分开。 |
| [Windows 原生桌面](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52682919352/job/163041105891) | 成功。Server 2025 x64，DS-Bot 0.4.15，DSH 0.2.2-rc.5，CUA 0.28.0。模型响应、审批选择由脚本提供。Win32 窗口事件和工具调用来自实际执行。 |
| [Ubuntu 适配器](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52682919241/job/163041105569) | 成功。 |
| [Windows 适配器](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52682919241/job/163041105873) | 成功。 |
| [桌面连续回归](https://github.com/CrepuscularIRIS/Hivebot/actions/runs/52682919241/job/163041105911) | 成功。包括 Linux 桌面 20 轮，用例见[工作流](../../../.github/workflows/rakazo-contract.yml)。 |

## 怎样复查

在含有本次材料的仓库根目录运行。GitHub 托管产物有保留期，所选原图和脱敏日志摘录已另存。作业时间为 UTC。

```bash
gh run view 52682919352 --json headSha,jobs
gh run view 52682919241 --json headSha,jobs
gh run view 52682919352 --job 163041105891 --log | grep -E 'PASS (direct Desktop|Pstack Lead|group Desktop|unique post-action|group temporary|only M4|rejected fabricated)'
out=$(mktemp -d)
gh run download 52682919352 -n windows-native -D "$out"
cmp "$out/crew-reply.png" presentation/defense-2026/evidence/crew-reply.png
(cd presentation/defense-2026 && sha256sum -c SHA256SUMS)
```

[Ubuntu 录屏](../../../presentation/defense-2026/evidence/HiveBot-180.mp4)在 Z790 EAGLE AX、i9-14900K、Ubuntu 24.04.5 x64 上连续采集，使用 Native 适配的 Linux 测试构建、DS-Bot 0.4.15、DSH 0.2.2-rc.5、临时 HOME、两个隔离 Xvfb 和本机回环模型替身。不开个人桌面、不用外部密钥。沿用 [PR #171 的验证环境](../embed-research/polish/receipts.txt)。下方脚本复查核心断言，需已备妥测试客户端及依赖。录制时在原用例各步留出阅读时间，实时显示字幕，跳过无关的合成全屏预览，未拼接镜头。普通回放会重新生成编号。

```bash
out=$(mktemp -d)
bash work/p10-product-polish/quiet-replay/run.sh python -X utf8 -IBu \
  integrations/windows-native/crew_smoke.py "$out" "${HIVE_TEST_DESKTOP:?指定隔离测试客户端的 dsbot 绝对路径}" --x11-click
```

[Ubuntu 断言](../../../presentation/defense-2026/evidence/ubuntu.txt)和 [Windows 摘录](../../../presentation/defense-2026/evidence/windows.txt)来自独立运行。两者均为受控模型服务。Windows 11 已有组内跑通反馈，本次没有可用的 Windows 11 会话，未独立复测真模型或重装。按[复查单](../windows-native/WIN11-CHECK.md)继续留用量变化、审批范围和窗口回执。主机序列号、账户、学生个人信息与令牌不进入公开证据。

## 11 月的派工轨迹怎么复算

用带 Node 24 和 Python 3 的仓库副本，在项目根目录运行。只将评分器和存档复制到临时目录，原始轨迹保持不变。没有发起模型请求。第二条检查 12 月对照记录，第三条重跑当前的路由、额度和记忆策略测试。

```bash
python3 work/p10-product-polish/defense-2026/november.py
python3 work/p10-product-polish/defense-2026/replay.py
node --test integrations/rakazo/pstack-policy.test.mjs
```

[11 月计分](november.txt)使用原评分器。P6-20 是 16 题 × 3 遍，正确 19/48。P6-22 分两轮，每轮另有 10 组开发题，验收为 30 组委派题加 6 组普通问答。委派正确由 3/30 增至 28/30，仍有 1 次失败、1 次超时。两轮采集方式有调整，不能隔离单一因素。

[12 月记录核对](replay.txt)按序号检查 Chief 的用户消息与委派工具，区分首测和重跑，并核对旧插件 A6/A7 失败与修复后的原生会话。另查[首轮偏好输入](../../../integrations/windows-native/project_smoke.py#L73)、[连发用例](../windows-native/same-team.py#L45-L86)和[首次取样改动](../../../integrations/windows-native/pstack.py#L72-L84)。两次失败都有 20 份结果，但预置的法语周报与首轮的公制偏好是两条记忆。修复后单独查了本群、私聊与重启恢复。原始协议替身回放见[未修复](../windows-native/pstack/burst-recheck.txt)和[修复后](../windows-native/pstack/burst-fixed.txt)。

### 复查自建版窗口

保留旧 Git 对象的本地仓库可运行以下命令。归档历史和现有 main 有不同的根，普通精简检出可能不含历史对象。

```bash
git show 214016939:.claude/skills/grok-orchestrate/references/roadmap.md
git show 29d491924:app/ui/renderer/main.tsx
git show 29d491924:app/ui/tests/e2e/shell/cold-start.spec.ts
git show 5f21e6802:app/ui/renderer/main.tsx
```

U-00 页面文件的 Git blob 为 b0a5723d7d9ba5a50f289a77d7dbcc61d76a5e69。页面截图仅重渲染原始组件。[U-15](../../archive/p4-ui/VERIFY-U-15.md) 的人工摘要与归档失败输出在采样数量上有差异，演示中的数值引用[原始失败输出](../../archive/p4-ui/evidence/U-15/mutation-pace0-red.txt)的 bFinal 断言，未将两次验证混为一条。
