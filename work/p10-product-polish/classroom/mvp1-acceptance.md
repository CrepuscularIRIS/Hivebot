# 第 12 周 MVP1 交叉验收记录 · Hivebot Local 3

复制本文件填写。由另一组验收。未看到截图或日志的项目保留「待核」。新手安装必须另计时，课堂演示不能抵扣。

## 1. S1 环境自检 · 0–3 分钟

演示组 ____　验收组 ____　记录人 ____　提问人 ____　日期 ____　分支及完整提交 ____　安装源 SHA-256 ____　设备、系统与 WSL 版本 ____　实际模型与服务商或模拟模式 ____。

对照[基线](../PLAN.md)，执行 `git rev-parse HEAD`、`python integrations/windows/package.py --check`、`python -B work/p10-product-polish/windows-local/checkout_eol.py`。安装后运行 Doctor.cmd。仅抄录脱敏结果。

## 2. S2 演示和 S3 反例 · 3–12 分钟

按照[计时脚本](../demo-local/mvp1-demo-script.md)观察建群、交付、审批和重启。追加一次取消分享或拒绝审批。可选反例按[模型试连](../model-probe/README.md)核对截断响应、错误提示与单次重试。实际运行与截图讲解分别记录。授权仅限临时测试环境。预置团队和演示数据来源 ____　故障或回退操作 ____。

## 3. S4 逐项核对 · 12–20 分钟

| AC | 验收动作与来源 | 自查材料 | 验收方实见的证据、结果 |
|---|---|---|---|
| 01 | Hivebot 安装器，干净 Linux、Windows 各 30 分钟内独立安装 | [安装指南](../windows-local/START-HERE.md) | Linux ____　Windows ____ |
| 02 | DS-Bot 的 Chief、TEAM_TOOLS 和聊天界面，建 Bot、群派工、结果恰好一次 | [回放](../soak/README.md) | ____ |
| 03 | Poteto 提供 Pstack，Hivebot 接入模型分工、记忆和用量。核对五模型实单与一次拒绝 | [用量](../usage-routes/README.md) | ____ |
| 04 | DS-Bot 审批，Hivebot 隔离桌面，DSH 操作。重启无永久授权、无串群 | [桌面交付](../demo-local/desk-3.txt) | ____ |
| 05 | Host 异常与 20 轮状态，四类故障、更新失败重试、回滚卸载 | [故障](../faults/README.md) | ____ |
| 06 | Hivebot 的分享扩展，DS-Bot 的草稿。取消无发送，导入不覆盖原文 | [分享](../share-in/run.txt) | ____ |
| 07 | 连续演示、文档一致性、许可、PR 完整闭环 | [三遍记录](../demo-local/timing.txt) | ____ |

## 4. S5 PR 闭环 · 20–25 分钟

[PR #164](https://github.com/CrepuscularIRIS/Hivebot/pull/164)　审查对应提交 ____　Agent 评审意见链接 ____　人工裁决人及依据 ____　整改提交 ____　CI 运行及结论 ____　复查意见链接 ____。缺环项目登记到[补丁表](mvp1-patch-list.md)。

## 5. S6 复盘 · 25–28 分钟

最重要的[规格坏点](spec-badpoints.md)或[误判](ai-hallucination-log.md) ____　影响 ____　复现步骤 ____　补丁优先级和负责人 ____　联系原验收方复查日期 ____。

## 6. S7 结论和署名 · 28–30 分钟

仅由验收方填写。结论（通过／整改／阻塞）____　适用版本和范围 ____　理由及证据 ____　遗留条件 ____　验收组 ____　签名 ____　日期 ____。
