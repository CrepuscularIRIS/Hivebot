# 用量 · 成员与模型线路联合筛选

2026-12-27 · 集成分支，尚未发版。基线与 [PLAN](../PLAN.md) 的 Local 3 相同。

## 如何使用

在「设置 → 用量」选择成员或群聊，再选择模型线路。也可以反过来选。切换日期后筛选条件保留。「今天」按本机日界统计，「全部时间」从本地记录最早的一天算起。「清除筛选」保留当前日期。没有交集时显示空结果。

DS-Bot 的 [usage.js](https://github.com/Fei-Craft/DS-Bot/blob/e818174f1d48b06150989ee21239c2ed5bf05e66/ds-bot/src/host/usage.js) 记录调用者、服务商和模型。Hivebot 复用它的账本、范围汇总、选择器和图表，按 [Rakazo UsageSettingsPanel](https://github.com/elie222/rakazo/blob/ed5775f18219387c9f31d97cae4e241a1c96ea2e/apps/web/src/pages/settings/UsageSettingsPanel.tsx) 增加交叉筛选。使用稳定的成员与模型键，账本刷新后不沿用旧数组下标。筛选对象消失时显示空结果，避免把全部用量算给该成员。已删成员保留历史记录。

**用量口径**　模型行中的线路来自请求记录。`team-m4` 和 `opencode-go` 是两个提供方配置。模型商标不能说明由谁计费。这里看不到服务商内部路由、扣费或每把密钥的实际余额。没有为同名模型新增回退，也没有启用额外服务。本轮不证明云端账单、多空间聚合、跨设备同步与订阅上限一致。

## 可重放证据

实测环境为 Ubuntu 24.04.5 x64、Z790 EAGLE AX、Xvfb。临时 HOME 中用 DS-Bot 的 sqliteLedger 写入 5 组模拟记录，共 11 次调用、1150 Token。Playwright 操作编译后的 Electron 页面并核对图表统计。未使用任何付费服务，以下记录与真实团队无关。

| 选择 | 调用次数 | Token | 证据 |
|---|---:|---:|---|
| 近 7 天 | 9 | 900 | [总览](overview.png) |
| Expert，近 7 天 | 5 | 500 | [回放输出](checks.txt) |
| Expert + team-m4，近 7 天 | 2 | 200 | [直连](direct.png) |
| Expert + opencode-go，同名模型同一时间段 | 3 | 300 | [另一条线路](alternate.png) |
| 同一筛选切到今天 | 0 | 0 | [空结果及重置](checks.txt) |
| 清空筛选，全部时间 | 11 | 1150 | [全部输出](checks.txt) |

构建使用本地 DS-Bot 0.4.15、固定上游提交与 npm 缓存。空 HOME 和重启通过，构建测试 728 项通过、1 个 Windows 专用用例跳过。3 项筛选单测通过。Windows 真机待测。完整记录与图片可用 [SHA256SUMS](SHA256SUMS) 校验。

在仓库根目录使用 Node 24、Python Playwright、Xvfb 和已构建的集成分支。`app` 指向该分支的应用目录。现有 Local 3 如要测试此分支，先退出并在独立的 WSL 测试账户中按安装教程使用 `update` 强制重建，版本号在正式发布前统一调整。

```bash
app="$HOME/.local/share/hivebot-win/current"
node --test integrations/rakazo/usage-routes.test.mjs
python3 -B work/p10-product-polish/usage-routes/desktop.py "$app" "$(mktemp -d)"
python3 work/p10-product-polish/comparison/verify.py
```
