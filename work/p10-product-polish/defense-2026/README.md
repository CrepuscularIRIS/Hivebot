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
