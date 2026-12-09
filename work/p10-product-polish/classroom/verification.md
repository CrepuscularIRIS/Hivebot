# 简报取证记录 · 2026-12-09

本次核查取主线 b9d13f2a（PR #28）和当时同机未合入的第 13–14 轮材料。无界面长跑与桌面故障试验由既有记录提供；本次重新运行的是脚本测试。以下命令从仓库根执行。

| 复核对象 | 方法与结果 |
|---|---|
| 原型归档 | `git rev-parse 'refs/tags/archive/grokbot-replica-final^{}'` → `59ee9c867a6e6cb91cf91ad944ffc5f82cfcbc53`；`git cat-file -p refs/tags/archive/grokbot-replica-final` 可读归档说明。 |
| Linux 与硬件 | 读取 /etc/os-release 和 DMI 的 sys_vendor、product_name，本次采样为 Ubuntu 24.04.5 LTS x64 / Gigabyte Technology Co., Ltd. Z790 EAGLE AX。历史试验按各日志的基线引用。本轮没有 Windows 实测机读数。 |
| 基座与 ACP | 缓存 AppImage 实算 SHA-256 为 `9b6162a6e42b150586f9bb9537b7c0f0032bf5f5a753b024ce98cbf4f343cef0`。0.4.7 解包内 resources/app/node_modules/ds-bot/src/host/local-agents/engines.js 第 14 行列出 acp、codex、claude；该文件摘要 `59cc31d0a169fb3afe84909689ddb58178d3094ee3fc69daf13dfdb7e5712802`。主线插件包声明 DSH bundle，见[注册清单](../../../app/superagent/package.json)。 |
| 已合并脚本 | 将 b9d13f2a 的 scripts 目录用 git archive 导入临时目录，独立运行同两条命令，82 passed，pass=10 fail=0。 |
| 当前工作区脚本 | `python -m pytest -q -p no:cacheprovider scripts/tests` → 88 passed；`bash scripts/tests/model_check_test.sh` → pass=10 fail=0。前者含未合入的回归诊断用例，后者使用假网关。 |
| 第 13–14 轮工作区空 home | 当时的 m3-a4-flake-2026-12-08/runs/hunt.log 有 12 次 rc=0，A3、A4-worker、A4-chief 全过。此前低频 A4 异常在这批未复现，仍保留 K-019。 |
| 第 14 轮桌面崩溃复跑 | 当地时间 00:22:39–00:24:35 的日志（SHA-256 `c94ce60b0273352fa01db9f7a9f67e6b83e80574706ef442d8ba15b9b119a5fa`）首行基座 0.4.7。C1 worker 开工，C2 崩溃后看到失败页，C3 在 60 秒内未看到暂停委派，清场后 exit=1。这只能确定该断言超时；是否自动完成或丢失任务，须查该轮文件与会话。随后的 00:32:09–00:33:21 复跑在 C0 因 worker 初始状态未空闲而退出，尚未执行故障注入。两次记录都不足以推断任务丢失。 |
| PR 与流程 | 本地 first-parent 可追溯到 [#28](https://github.com/CrepuscularIRIS/Hivebot/pull/28)。抽查 [#21](https://github.com/CrepuscularIRIS/Hivebot/pull/21) 的 GitHub 正式 reviews 列表为空，[#22](https://github.com/CrepuscularIRIS/Hivebot/pull/22) 有合并后回测；课堂外组复查及人工裁决仍须另附记录。 |

可复核的主线样本为[健康读数](../evidence/m1-version-gate-2026-12-08/health-check-g7.txt)、[带基线的空 home 原始日志](../evidence/m1-version-gate-2026-12-08/fresh-boot-post-merge-047.txt)、[worker 在途截图](../evidence/m2-idle-look-2026-12-08/shots/02-worker-page.png)和[20 轮逐文件归属](../evidence/m3-soak-20-2026-12-08/soak-20-post-merge.txt)。展示时标原始批次；这些材料可供外组挑选复跑项目。
