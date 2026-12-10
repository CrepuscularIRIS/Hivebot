# Hivebot

桌面 AI bot 工作台——基于 **DS-Bot（独立 AppImage）+ DSH SuperAgent 双插件**的
多 bot 编排产品。内部代号 pbots。

> 2026-11-20 集成转向：砍掉自建 Grok Bot 复刻 UI 树，改为在开源 DS-Bot 基底上
> 以零 fork 双插件形态接入 DSH SuperAgent（用户已拍板，路径 A）。历史复刻体系
> 归档于 tag `archive/grokbot-replica-final`。

```
┌────────────────────────── Hivebot（当前形态）──────────────────────────┐
│  DS-Bot AppImage   独立桌面 app（Electron 壳 + pinned DSH 0.2.2 引擎） │
│  dsh-superagent    监工插件：盯住 Chief 主 bot 会话，只做 watch 记账       │
│  ds-bot            原生插件：TEAM_TOOLS 30 个多 bot 编排工具          │
│  scripts/          provision.sh 一键安装 / uninstall.sh 撤销 / 验收回归   │
└────────────────────────────────────────────────────────────────────────┘
```

## 一键开始（Linux 桌面）

```bash
git clone https://github.com/CrepuscularIRIS/Hivebot && cd Hivebot
APPIMAGE="$HOME/DS-Bot-0.4.7-linux-x86_64.AppImage"   # 换成你的 AppImage 路径，下载地址与 sha256 见教程
bash scripts/dsbot-provision/auto-update.sh off   # ⓪ 关掉 DS-Bot 的自动更新（否则它第一次退出时会把 AppImage 换成没验证过的版本，第 ③ 步的文件就没了）
"$APPIMAGE"          # ① 首启一次（弹出 Help improve DS Bot 就点 Continue），窗口出来后完全退出。没出窗口、终端报 libfuse.so.2 就是系统缺 FUSE：照教程排障表第一行解包，之后改用解包目录里的 AppRun 启动（再跑这一行还是同样的错）
# ② key 交给 DS-Bot 的办法见 scripts/dsbot-provision/README.md 第 2 步——最省事是在 DS-Bot 的 Settings → Models → LiteLLM (local) 里粘进去（第 ④ 步启动后做）
scripts/dsbot-provision/provision.sh "$HOME" --appimage "$APPIMAGE"   # ③ 安装
"$APPIMAGE"          # ④ 启动，给 Chief 选「glm-5.3-flash · LiteLLM (local)」
DSBOT_HOME="$HOME" scripts/health-check.sh    # ⑤ 期望末行 RESULT: SuperAgent 就绪（绑定一致性未核对）
scripts/model-check.sh                       # ⑥ 没回话时用它分清：网关停 / key 不对 / 没有这个模型
# 装完、验证完，再照教程第 5b 步走一遍主路径（建成员 → 建群 → @Chief 派活 → 拿到结果）
```

需要 DS-Bot 0.4.7 AppImage（0.3.8 也实证过）、一个 OpenAI 兼容网关及其 key、能访问 npm registry；不用另装 Node / pnpm。
逐步教程与排障：`scripts/dsbot-provision/README.md`。Windows：`scripts/win-package/README.md`（增强包按 DS-Bot 0.4.7 制作：`setup.bat` 一键，`uninstall.ps1` 撤销；Windows 真机实测还没做，目前只在 Linux 上等价验证）。更新说明：`RELEASE-NOTES.md`。

## 架构（路径 A：零 fork 双插件）

- **主 bot（Chief）**：ds-bot 原生 Main Bot。SuperAgent 经 `watchLocalMaster`
  盯住 Chief 会话（masterId 自动发现 + 换段即时重绑 + 崩溃自愈）做 watch 记账——
  不替换、不改名（keepTitle），也不换 Chief 的系统提示、不收它的工具、不往它的对话里投卡片（2026-12-08 起）。
- **多 bot 编排**：ds-bot TEAM_TOOLS（create_bot/message_bot/post_to_group 等 30 个）
  为主执行层；模型自然选择（R13 实证）；SuperAgent 只做 watch 记账（开工单、
  派 worker 的那套只在独立部署时启用）。
- **kickoff 人格**：建 bot 即主动开场（roster kickoff→waitForModel→applyModel 路径），
  UI 选模型后释放——「打开进入会先回复我」原生满足。
- **崩溃自愈**：proper-lockfile stale 语义 + mtime 强制过期（强杀后立即重启可恢复）。

## 组件

| 路径 | 作用 |
|---|---|
| `app/superagent/` | DSH SuperAgent 插件（orchestrator 引擎：trigger/eval/ticket/executor） |
| `scripts/dsbot-provision/` | 安装器（patch 模板 + provision.sh / uninstall.sh） |
| `scripts/fresh-boot.sh` | 验收回归（A1-A4 结构化断言） |
| `scripts/health-check.sh` | 四段健康读数（引擎/web/Chief/orchestrator） |
| `scripts/model-check.sh` | 模型链路自检：一条命令分清网关停、key 不对、网关上没有这个模型 |
| `app/ui` `app/sdk` `app/launcher` | 历史自建体系（归档态，见 tag archive/grokbot-replica-final） |

## 已验证能力（2026-11-20，证据见 work/integration-rebuild/STATUS-2026-11-20.md）

接入与自动发现（R1/R5）· kickoff 人格（R8/R11）· 多 bot 编排真任务（R6/R9/R13/R16）·
崩溃恢复（R17 纠错轮）· provision 干净安装（纠错轮）· fresh-boot 结构化验收（纠错轮）

2026-11-24：桌面形态端到端（AppImage 首启 → provision → 选模型 → Chief 开场 → 编排面 200）、
安装/撤销往返、运行中引擎守卫、fresh-boot 全过——证据见 work/retest-4b922fde/evidence/provision-runtime/。

2026-12-08：基座换到 DS-Bot 0.4.7（安装器与插件原样可用，旧 home 不重跑安装器、原地升级通过）；
插件不再把 Chief 会话放宽成完全访问；修复重跑安装器不更新已装插件——证据见 work/p10-product-polish/evidence/。

## License

见 `LICENSE` 与 `LICENSE-SCOPE.md`（0.18 移植树等法律排除边界）。
