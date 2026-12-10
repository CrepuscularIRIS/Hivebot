# 第 7 轮：插件在界面上的样子（走查 N04、N05、N10、N11）

对应已知缺陷清单的 K-010、K-011、K-012。基座 DS-Bot 0.4.7（AppImage sha256 9b6162a6…cef0），插件构建 lib/index.js sha256 前 16 位 dbd72fb8e1b70fbf。

## 现象

- N04：插件自带的两个 Agent preset（「dsh-superagent 执行器」「dsh-superagent 主 Session」）出现在 Settings → Agent presets 的 Custom 区（带「Set as new task default」），也出现在每个 Bot 详情的 Agent preset 下拉里。选了它们，Bot 就会失去 DS-Bot 的原生工具（TEAM_TOOLS 等）。
- N05：Bot 详情的预设下拉里文字挤在一起。
- N10：Plugins 页「Installed plugins」那一行是「Superagent — Watch one GitHub repository…」，没有版本号。
- N11：`health-check.sh` 的 `[1/4 引擎] processes=N` 数的是全机的引擎。

## 根因

- K-010：DS-Bot 0.4.7 的预设登记处（`@deepseek-ai/dsh-agent-preset-registry`，`lib/index.js` 的 `list()`）把登记过的每一条都列给界面，只漏掉装不上的（`broken`）；界面（`dsh-client-ui-agent-preset`，`presetOptions()`）只滤掉 `broken`。没有「内部、别列出」的标记。我们的两条预设写在 `app/superagent/cordis.patch.yml` 里，所以必然上架。
- K-011：Plugins 页读的是插件包 `locale/en.json` 的 `meta.title` 与 `meta.description`，那里还是旧文案。版本号：Plugins 页和 Engine diagnostics 的列表对所有插件都只显示名字和描述，不是我们的问题。
- K-012：`ps aux | grep 'resources/app/src/host.mjs' | wc -l`。

## 改动

| 文件 | 改了什么 |
|---|---|
| `app/superagent/src/app/preset-visibility.ts`（新） | `INTERNAL_PRESETS`（两个内部预设的 id）；`hideInternalPresets(registry)` 把登记处的 `list()` 换成滤掉内部预设的版本（取 cordis 代理背后的真实例来改，只动 `list()`，重复调用只包一次，改不了就回 unavailable）；`PresetVisibility` 记录 apply 的结果和一次现读 |
| `app/superagent/src/app/runtime.ts` | 构造时建 `presetVisibility`；`initialize()` 一开始就 apply 并现读一次，再挂 HTTP 路由；改不了时告警 |
| `app/superagent/src/app/http.ts` | `/orchestrator/api/state` 多一栏 `presets: { internal, leaked, listed }`（leaked = 现读登记处时内部预设还会被列出来的那些） |
| `app/superagent/tests/b-preset-visibility.spec.ts`（新，10 条） | 过滤、只包一次、按 id 领用不受影响、改的是代理背后的实例、改不了时不动、非数组原样返回、只藏给定的 id、读数、bundle 里多登记一个预设而没列进来时测试变红 |
| `app/superagent/locale/en.json`、`zh.json`、`package.json` | 名字 SuperAgent，描述改成「给 Bot 团队记账，不替 Chief 派活，不往对话里插话」 |
| `scripts/fresh-boot.sh` | 新增 A8：state 的 `presets.leaked` 必须为空 |
| `scripts/health-check.sh` | `[1/4 引擎] processes=N` 只数监听选中端口的进程（`ss -ltnp`）；没有 `ss` 时退回全机数并标「全机」 |

会话照常按 id 领用内部预设（`resolve` / `select` 没动）：fresh-boot 里插件自己的兜底会话就是用 `dsh-superagent-router` 建的，A2.5 通过说明领用没受影响。

## 证据

| 文件 | 内容 | 结论 |
|---|---|---|
| `gui-footprint-check.txt` | 真图形界面（Xvfb，CDP 真鼠标事件）里读页面文字并断言：预设页、Plugins 页、Bot 详情的预设下拉 | 新构建：R1、R2、R3 全 OK，RESULT: PASS |
| `gui-footprint-check-old-plugin.txt` | 同一个脚本，home 里装的是合并前的插件（提交 546febf9 的构建） | R1 FAIL（两个预设都在、5 张卡片）、R2 FAIL（旧描述）、R3 FAIL（下拉 7 项，含两个内部预设） |
| `shots/01-agent-presets.png`、`02-plugins.png`、`03-bot-preset-dropdown.png` | 新构建的三张截图 | 已亲眼核对 |
| `shots-old-plugin/` 同名三张 | 旧构建 | 已亲眼核对（下拉里能看到两个中文预设） |
| `fresh-boot-038.txt` | 仓库构建上的全流程回归 | exit 0，72 秒，A8 OK（登记处列的是 standard、ptc、minimal、cordis） |
| `fresh-boot-old-plugin-mutant.txt` | 同一脚本、旧插件构建（`git archive 546febf9 app/superagent` 重新构建） | A8 FAIL: state has no presets readout，exit 1 |
| `health-check-engine-count.txt` | 机器上同时有 3 个引擎（两个是试验起的）时跑新旧两版 health-check | 新：processes=1；旧：processes=3 |
| `typecheck-vitest-build.txt`、`pytest.txt` | typecheck 0、vitest 21 个文件 129 条、build 0；pytest 52 passed | |
| `fresh-boot-a4-worker-fail-038.txt` | 2026-12-08 16:11 的一次回归：marker 在，A4-worker 判 FAIL（偶发，见下） | 没查清，KNOWN-ISSUES K-019 |

## 复现

```sh
# 界面判据（前提：这个 home 上没有在跑的 DS-Bot；home 里装的是仓库当前构建）
bash work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh \
  /tmp/bot-demo-047 /tmp/bot-demo-047/home-fresh /tmp/bot-demo-047/ui-footprint-shots
# 引擎数（第 2 个参数是旧版 health-check.sh：git show 546febf9:scripts/health-check.sh > …）
bash work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/health-check-two-engines.sh /tmp/bot-demo-047 /tmp/bot-demo-047/health-check-old.sh
```

`/tmp/bot-demo-047` 里要有 0.4.7 的 `squashfs-root`。界面脚本每轮启动后会先等更新框点掉（上游出了新版本时每次启动都弹）。

## 合并后回测（main=ea7aed3f，PR #15 的合并提交）

- Windows 增强包重新构建：exit 0（58 秒），zip sha256 见 `zip.sha256.post-merge`（包里的插件是构建时打进去的，插件源码一变就要重打）。
- `verify-overlay-linux.sh`：pass=81 fail=0（118 秒，`verify-overlay-linux-post-merge.txt`）。它要先 `PWSH=<Linux 版 pwsh 路径>`，没设会直接退出 2——我第一次就忘了。
- `fresh-boot.sh`：exit 0，58 秒，A2.5「bound 514ms after Chief appeared」，A8 OK，A3 / A4 / A6 / A7 全过（`fresh-boot-post-merge-038.txt`）。
- pytest `scripts/tests`：52 passed；`headless-engine_test.sh` pass=11 fail=0。

## 顺带发现

- **上游 2026-12-08 发布了 0.4.8**（19:19Z）。之后 0.4.7 每次启动几秒后都弹「DS Bot 0.4.8 is out」（焦点在 Download），点 Not now 只关这一次。此前写的「换到 0.4.7 后没有更新框」只在那天之前成立。
- **DS-Bot 的数据目录记的是绝对路径**：`~/.config/DS Bot/locations.json` 存 `dataDir` 与 `workspace`。只改 `HOME` 起图形界面时，`cp -a` 复制出来的 home 会照这份记录写回原来那个 home。隔离试验要用 `DS_BOT_HOME=<home>/.ds-bot`（上游给开发和测试用的一次性运行开关）。我第一遍对照实验就是这样白跑的（读数和新构建一模一样才发现）。
- 设置窗口里点左栏的 Plugins，整个设置窗口会关掉；底栏的插头能进 Plugins。界面脚本因此走插头。
- 预设下拉里 Minimal mode 的说明文字和上一项挤在一起，去掉我们的预设后依然如此（上游的排版）。
- 图形界面里看到：引擎在 worker 干活途中被重启后，Chief 会话里出现「Paused delegation from Chief to Worker — Paused for your decision」卡片，侧栏 Chief 标成 Paused（AC-5 崩溃恢复要实测的路径，已排进 PLAN）。
- 安装器的守卫在真实情况下起过作用：一个 home 上引擎还在就重跑 provision，报「DS-Bot 正在这个 home 上运行（引擎 pid …）」并退出。

## 没做的

- A4-worker 偶发 FAIL 的原因没查清：之后用带现场保留的副本（A4-worker 不是 PASS 就把会话记录打包）连跑 10 次全部 PASS，没有抓到现场。**更正（第 13 轮）：`flake-loop.txt` 是空文件，「连跑 10 次」只有 work/LOG.md 里的一句记录，没有原始输出支撑。** 到第 7 轮为止当天带 A4 的回归一共 14 次，失败 1 次（KNOWN-ISSUES 的 K-019 写「约 12 次」是写那条时的估计）。第 13 轮给回归加了现场保留和逐会话诊断，并在 0.4.7 上重做了 12 次连跑，见 `../m3-a4-flake-2026-12-08/README.md`。
- 设置窗口里点 Plugins 会关窗口这条只有 CDP 点击的复现，人工点没试。
- 「Custom」分区在没有任何自定义预设时仍显示标题，是不是上游本来就这样没有核对（没有装任何插件的 0.4.7 上没看）。

## 更正（2026-12-08 第 11 轮）：本目录里三次 fresh-boot 跑在 DS-Bot 0.3.8 上，不是 0.4.7

`fresh-boot-038.txt`（原文件名 `fresh-boot-047.txt`）、`fresh-boot-post-merge-038.txt`、`fresh-boot-a4-worker-fail-038.txt` 这三份输出，跑的都是 **DS-Bot 0.3.8** 的引擎。原因：这三次用的是默认试验目录 `/tmp/dsbot-trial`，那里的 `squashfs-root` 在 12 月 8 日 10:45 被实机走查重建成 0.3.8；而当时的 fresh-boot 输出里没有一行写明版本，证据就按惯例标成了 0.4.7。第 11 轮给安装器加版本门槛后，回归的第一行打出了「DS-Bot 0.3.8」，这才发现。

辨认依据：输出里 `A7.1 first boot: … prompt_chars=17464 tools=53` 是 0.3.8 的 Chief（0.4.7 是 19801 / 51），`provisioned: /tmp/dsbot-trial/…` 是那个试验目录。

这一轮改动本身在 0.4.7 上的证据不受影响：界面三处核对（`gui-footprint-check.txt`，图形界面用的是 0.4.7 的 AppRun）、旧插件对照那次 fresh-boot（`fresh-boot-old-plugin-mutant.txt`，试验目录 /tmp/bot-demo-047，0.4.7）、插件单测和变异。受影响的只是「合并后 fresh-boot 回测」这一条：它在 0.4.7 上等于没跑。0.4.7 上完整的 fresh-boot 在第 10 轮（soak-20.sh 内含，main=037bcece）和第 11 轮（main=e6fb0872）各通过一次。

A4-worker 偶发失败（K-019）的那一次和后面 10 次循环重跑，也都是在 0.3.8 的回归里观察到的。

以后不会再这样：`fresh-boot.sh` 现在遇到不是基线版本的试验目录直接判失败（第一行和最后一行都写明版本），见 `scripts/fresh-boot.sh` 头注释。

## 2026-12-09 更正（第 29 轮）

- `scripts/gui-footprint-check.sh` 的第 3 项改了定位方式。原来按文字精确点名为 Bot 的按钮；这个 Bot 在侧栏有同名会话行时（它干过活），点到的是会话行，第 3 项会判不过。现在只在设置窗的 Team 页里找那一行，并等到标题真是 Team 再找。
- `scripts/gui-up.sh`（这份是短版）等窗口改成只认团队窗口页（K-053）。
- 复跑记录和反例（装回第 7 轮修复之前的插件构建，三项都判不过）在 `work/p10-product-polish/evidence/m15-wait-window-2026-12-09/`。
