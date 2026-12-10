# m14 · 插件做的事在界面上看得见（2026-12-09，第 28 轮，AC-3 / K-013）

## 一句话结论

**DS-Bot 0.4.7 的侧栏里现在有「SuperAgent 记账」：点开是一个只读面板，显示 24 小时内记下的条数和最近记下的每一句；给 Chief 说一句话，4 秒内面板上的条数多 1、新的一句排在最前面。** 判据 `scripts/plugin-visibility-check.sh` 在真窗口里核对这十条，`RESULT: PASS`、退出码 0；fresh-boot 多了一条 A10（插件声明了桌面入口），每次合并都跑。

这只是 K-013 里「只记账 + 只读面板」那个方向的最小版（选项 A）。它不加工具、不改 Chief 的行为、不往对话里发东西。「要不要再给 Chief 一小组兜底工具」（选项 B / C）仍等你定。

## 为什么之前是 0（原版锚点）

- **DS-Bot 0.4.7 的窗口不是 DSH Web 的前端。** `node_modules/dsbot-engine/cordis.patch.yml` 头注释：「It has no DSH Web front-end rows: the window talks only to ds-bot's channel.」
- **所以插件给 DSH Web 写的面板（`package.json` 的 `dsh.client`、`client/index.tsx` 里对 `ctx.slots` / `ctx.locale` / `ctx.uiWorkspace` 的登记）在 0.4.7 里整块没有被加载过**——不是被藏起来。实测 `GET /api/ui-plugins/manifest` 回 `plugins: []`，页面上没有任何 SuperAgent 字样的入口。
- **0.4.7 的浏览器插件约定是 `package.json` 的 `dsBot.ui`**（`node_modules/dsbot-engine/ui-plugins.js`）：`discoverUiPlugins` 扫「启用的、文件齐的、没出错的 profile bundle」里声明了 `dsBot.ui` 的包；`entry` 是包内 `.js` / `.mjs`，导出 `apply(ctx)`；页面里的运行器（`ui/dist/assets/index-CKMo4uNS.js`）给插件的 ctx 有 `slots`（登记 `sidebar.panellist` 条目和 `main` 面板）、`get('react')`、`theme` 等。上游自己没有带任何这种插件，没有现成样例。

## 改了什么（都是我们的）

| 文件 | 改了什么 |
|---|---|
| `app/superagent/src/dsbot-ui/ledger.ts`（新） | 桌面入口：登记侧栏条目（锤子图标，排最上）和主面板。面板每 4 秒读 `/orchestrator/api/overview` 和 `/orchestrator/api/threads`，显示「24 小时内记下的条数」和「最近记下的」（每行：谁说的：最新一句的预览 + 时刻）。读失败时保留上次读数并显示错误行；卸载时停掉定时器 |
| `app/superagent/package.json` | 加 `dsBot.ui = { name: 'SuperAgent 记账', entry: 'lib/dsbot-ui.js' }`；exports 加 `./dsbot-ui` |
| `app/superagent/tsdown.config.ts` | 加入口 `dsbot-ui` → `lib/dsbot-ui.js`（约 5.7 KB，不依赖任何包） |
| `app/superagent/tests/p10-dsbot-ui.spec.ts`（新，4 条） | 声明在；apply 登记两个槽；读数整理成快照（接口的真实形状：`title` 是线索首句，最新一句在 `latest.preview`）；面板自己取数、卸载时停 |
| `scripts/plugin-visibility-check.sh`（新） | 界面判据（见下） |
| `scripts/fresh-boot.sh` | 加 A10：静态核对 home 里装的插件声明了桌面入口（无界面引擎里没有窗口，只查声明） |
| `scripts/tests/plugin_visibility_test.py`（6 条）、`fresh_boot_a10_test.py`（4 条） | 拒绝路径；A10 的四种失败 |

`dsh.client` 那一面（给 DSH Web 的管理面板，约 4000 行）没有动：DS-Bot 用不上它，但别的工作量还在用它。

## 判据

`bash scripts/plugin-visibility-check.sh <试验目录> <隔离 home>`（home 要已装仓库构建的插件、Chief 已有模型；fresh-boot 跑完的 home-fresh 就是）：

| 步 | 看什么 |
|---|---|
| V0 | 团队窗口的 state 读得到 |
| V1a / V1b | 界面插件清单里有 SuperAgent；运行器把它跑起来了（active、没有错误） |
| V2a / V2b | 侧栏有「SuperAgent 记账」条目；点开有面板：标题、自我说明、「最近记下的」 |
| V3d / V3 / V3e | 给 Chief 说一句、它回了；面板上的条数多 1；新的一句在列表最前面 |
| V4a / V4b | 观感：卡片圆角 12px、正文 14px、面板撑满主区；每行右边有时刻 |

前提不成立时拒绝、不假通过：home 里的插件没有桌面入口 → `REFUSED`（退出码 2）。

## 读数（DS-Bot 0.4.7，Ubuntu 24.04.5，Xvfb，无界面驱动）

| 项 | 读数 | 出处 |
|---|---|---|
| 界面判据（fresh-boot 刚建好的 home） | 10 项通过，`RESULT: PASS`，退出码 0（19:44:0x–19:44:53）；条数 2 → 3 | `runs/visibility-pass-fresh-home.txt` |
| 界面判据（重装过多次的 home） | `RESULT: PASS`；条数 8 → 9 | `runs/visibility-pass-run7.txt` |
| 反例：装 main 的旧插件（没有 `dsBot.ui`） | `RESULT: REFUSED`（退出码 2），没有起界面 | `runs/negative-old-plugin-refused.txt` |
| 全新安装第一眼（不带 key、不选模型） | 侧栏最上面就有条目；面板能开，显示 0 和「还没有记下任何对话。」 | `runs/first-install-no-model.txt`、`shots/04`、`shots/05` |
| fresh-boot（带 A10） | `A10 OK`，`RESULT: PASS`，退出码 0 | `runs/fresh-boot-a10.txt` |
| 单测 | vitest 138 passed（新 4 条）；`pytest scripts/tests` 202 passed（新 10 条） | |

## 中间出过的错（都在判据和面板里，已改）

- 面板第一版把线索的**首句**（`title`）当成内容显示——列表里永远只有第一句。判据 V3e「新的一句排在最前面」抓到了它。改成读 `latest.preview`。
- 判据第一版把 JSON 的第一个字符砍掉（`sed 's/^[^{]*//'` 用错）、数字从 div 挪到 span 后读不到、时刻按 24 小时制写死（实测系统是 en-US，面板显示 `07:29 PM`）。第四、第五遍因此 FAIL。
- 判据里的页面表达式先离线对着假面板跑过正反例，才上真窗口。

## 没做的

- 没有独立审查（K-014）。
- 只在 0.4.7 上跑过；0.4.9 上界面变了，没有实走。
- K-013 的选项 B（给 Chief 一小组兜底工具）没做，等你定。
- 面板只有只读的两块；工单、决策这些页没有搬过来。

## 文件

| 文件 | 内容 |
|---|---|
| `runs/visibility-pass-fresh-home.txt` | 界面判据通过（fresh-boot 刚建好的 home） |
| `runs/visibility-pass-run7.txt` | 界面判据通过（重装过多次的 home，条数 8 → 9） |
| `runs/negative-old-plugin-refused.txt` | 反例：旧插件 → REFUSED |
| `runs/first-install-no-model.txt` | 全新安装、不带 key：条目在、面板能开 |
| `runs/fresh-boot-a10.txt` | fresh-boot 里 A10 与结论行（筛出来的行） |
| `shots/01-panel-after-fresh-boot.png`、`02-panel-count-up.png` | 面板：条数 2 与 3（给 Chief 说了一句之后） |
| `shots/03-first-install-behind-privacy-dialog.png` | 全新安装第一眼的原始样子：隐私框还没点掉（面板已在后面） |
| `shots/04-first-install-main.png` | 全新安装、没选模型的主界面：侧栏最上面是「SuperAgent 记账」 |
| `shots/05-first-install-panel.png` | 没选模型时点开的面板：0、「还没有记下任何对话。」 |

五张截图都是 1319×859，逐张打开看过，画面里没有 key。

## 复现

```sh
DSBOT_TRIAL=<试验目录> bash scripts/fresh-boot.sh            # 末尾有 A10 OK
HIVEBOT_REPO=<仓库> DSH_LITELLM_API_KEY=… \
  bash scripts/plugin-visibility-check.sh <试验目录> <试验目录>/home-fresh
```

来源：插件、面板、判据、安装器是我们的；窗口、侧栏、Chief、团队工作区是 DS-Bot 的；`dsBot.ui` 这个约定是 DS-Bot 的（`node_modules/dsbot-engine/ui-plugins.js`）。