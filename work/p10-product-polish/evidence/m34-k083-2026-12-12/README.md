# m34 · K-083：验收清单第 7 步的 goto_team 在成员 Bot 正好叫「Team」时点错页

这一页是第 43 轮（PR #77）K-083 的证据。被测的是入库的验收清单第 7 步（m2 的 `scripts/gui-footprint-check.sh`）里的 goto_team。读数都是脚本（`patches/mk34.py`）从输出文件和 git 里读出来的；每一节写明在哪里、由谁跑的。提交的顺序：`faa6dbdf`（第二个提交：前两处钉住测试，计数文件改放临时目录）、`ae0bedae`（第三个提交：第三处的改法和测试）；这一页和文档是第四个提交。

## 1. 缺陷是什么（在 0.4.7 的真界面上实走到）

隔离 home 是 11:51 用 fresh-boot 建的（`home-fresh-boot.txt`：`RESULT: PASS on DS-Bot 0.4.7（repo e010848e；试验目录 /tmp/r43-run/k083/trial）`），成员 Chief、TeamTools。实走脚本 `scripts/k083-case3.sh` 起界面，用和主路径走查同一双手（mp-hands 的 newbot）在界面上又建了一个名字正好叫「Team」的成员——这个名字不拦。然后把它从 m2 的脚本里原样切出来的 goto_team（不改一个字）在三种状态下各调用一次：c1 设置窗第一次打开（停在 Overview 上）；c2 已经停在 Team 页；c3 关掉再打开（0.4.7 重新打开还是停在 Overview 上）。同一个 home、同一台机器，改前（检出 `/tmp/bot-wt/r42p`，`e010848e` 的脚本）一遍、12:15:01–12:15:27；改后（工作区 /tmp/bot-wt/r42：检出停在 `faa6dbdf`、带着还没提交的改法；跑出来的 goto_team 那一段 `48c881cd20af0da4`，和后来 `ae0bedae` 里的相同，上面核对过）一遍、12:15:52–12:16:18。

| 调用 | 调用之前停在 | 改前：rc，调用之后停在 | 改后：rc，调用之后停在 |
|---|---|---|---|
| c1 | Overview | 0，「Team」这个 Bot 的详情页（这一条读数读在切换的中途，只画出了标题；下一条读数才看全） | 0，Team 页 |
| c2 | Team | 0，Team 页 | 0，Team 页 |
| c3 | Overview | 0，「Team」这个 Bot 的详情页 | 0，Team 页 |

原件：`case3/before-run.out`、`case3/after-run.out`（脚本自己的输出：每一步的候选、最后一个的中心点、调用前后的页面状态）。

改前的 goto_team 到整个页面上找「第一行正好是 Team」的可见的钮、取最后一个。设置窗停在 Overview 上时这样的钮有三处（改前那一遍的 cands.c1）：侧栏里叫 Team 的成员的会话行、设置窗左栏的 Team 那一项（x 121、y 322）、Overview 页上它的卡片（x 657、y 174，文字「Team / glm-5.3-flash」）。取最后一个取到的是那张卡片，点过去开的是「Team」这个 Bot 的详情页；详情页的标题也是 Team，成功的条件（整页里可见的标题正好有一个是 Team）成立，回 0。c1 调用之后那一条读数（after.c1）读在页面切换的中途，内容区只画出了标题「Team」；紧跟着的下一条读数（before.c2）才是看全的详情页（Profile、Engine、Agent preset……），截图也是。c2 那一下是对的：那时同名钮只剩侧栏的会话行和左栏那一项，最后一个正好是左栏那一项。

实走脚本自己头两版有毛病，读数不以它们为准：第一遍（11:58）起界面时环境里带着 ELECTRON_RUN_AS_NODE，AppRun 报 bad option、没起图形界面；第二遍（12:00:55–12:02:33）起来了，但设置窗第一次打开时盖着一个引导框（Search settings 1 / 5），脚本没点 Skip，goto_team 点不到任何东西，停在 Overview 上也回 0——Overview 页上「Team」那一节的小标题就让条件成立。那一遍的输出和截图在第三遍重跑时被同一个输出目录先 rm -rf 删掉了，没有入库（H-257）；所以让改前回 0 的其实有两条路，入库的读数记的是第二条：点到了卡片、进了详情页。

## 2. 界面上真跑验收清单第 7 步（同一个 home，成员名传 TeamTools）

| 脚本 | R1 | R2 | R3 | RESULT | 收（驱动追加在输出末尾的那一行） |
|---|---|---|---|---|---|
| 改前（`e010848e`） | `R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片 3 张；默认那张显示的是「New task default」）` | `R2 OK: 插件行是 SuperAgent 与现在的描述` | `R3 FAIL: 设置窗的 Team 页上找不到名字是「TeamTools」的成员 Bot——先核对前提：这个 home 里没有这样的成员 Bot 就是前提不成立（见用法行）；有的话，就是 Team 页没把它列出来，那是界面的问题` | `RESULT: FAIL` | `footprint(before) rc=1 12:17:53` |
| 改后（同一个工作区，带着还没提交的改法） | `R1 OK: 预设页的文字里没有插件的预设（带「Set as new task default」的卡片 3 张；默认那张显示的是「New task default」）` | `R2 OK: 插件行是 SuperAgent 与现在的描述` | `R3 OK: Bot 的预设下拉里没有插件的预设` | `RESULT: PASS` | `footprint(after) rc=0 12:18:33` |

原件：`footprint/before-run.out`、`footprint/after-run.out`（两遍的输出里都没有记被测的是哪个提交：改前那一遍的检出是 `/tmp/bot-wt/r42p`（`e010848e`），改后那一遍是上面说的那个工作区）。改前报的是「界面的问题」，其实是 goto_team 点错了页；改后 R3 的下拉选项是 `DS Bot default (Standard)`、`Standard mode`、`PTC mode`、`Minimal mode`、`Creator mode`。两遍的起跑时刻没有单独记，只有收的时刻。改前 R3 没走到截图那一步；改后的三张截图只入库了第三张（`footprint/after-03-bot-preset-dropdown.png`）。

## 3. 改法（三处）和可重放

都在 m2 的 `scripts/gui-footprint-check.sh` 里（sha256 前 16 位 `230a7a409c5e78f4` → `aa23289fb6f1cdd2`；goto_team 那一段 `e7984edde82934b6` → `48c881cd20af0da4`）：

1. goto_team 找钮：只到设置窗自己的左栏里找（`[role=dialog] nav[class*=settings-nav] button`），取第一个。
2. goto_team 认成功：看左栏把哪一页标成当前页（`button[aria-current=page]`），是 Team 才算。0.4.7 实测：停在 Overview 上标的是 Overview，点了 Team 之后标的是 Team。
3. open_settings 里等设置窗左栏出现的那一条：也只在左栏里找。

三处改法的记录是 `patches/patch-k083.py`。`patches/mk34.py` 每跑一遍都核对一遍：在 `80aeb909` 的那一份上跑它，得到的就是 `ae0bedae` 的那一份；m2 的 SHA256SUMS 里那一行记的也是改后那一份的 sha256。

## 4. 测试：先红后绿，变异

改好的两个测试文件（`ae0bedae`）对着没改的脚本（`80aeb909` 的那一份）跑：`6 failed, 27 passed in 16.64s`，红的是——

```
test_a_bot_named_team_elsewhere_is_not_picked
test_candidates_come_only_from_the_settings_dialog_left_nav
test_success_means_the_settings_left_nav_marks_team_as_the_current_page
test_success_needs_the_left_nav_to_say_team
test_without_the_settings_window_nothing_is_picked
test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there
```

原件 `mut/red.txt`（`scripts/red-again.py`）。当时先改测试、对着没改的脚本看到的是 5 条红，那一遍没有单独留输出文件；这一份是事后重做的，多红的一条是 page_wait_test.py 里的——它第一版按「这一行里有没有 settings-nav 这几个字」认行，对没改的脚本整段跳过。

改好之后的五个变异（`scripts/mut-k083c.py`，把脚本改坏、各跑一遍两个测试文件、跑完还原并核对 sha256）：

| 变异 | 结果 | 红的 |
|---|---|---|
| `mut/mut-0.txt`：对照：不改 | `33 passed in 16.73s` | 无 |
| `mut/mut-1.txt`：找钮的那一条退回整个页面上找 | `3 failed, 30 passed in 17.11s` | 3 条：`test_a_bot_named_team_elsewhere_is_not_picked`、`test_candidates_come_only_from_the_settings_dialog_left_nav`、`test_without_the_settings_window_nothing_is_picked` |
| `mut/mut-2.txt`：成功的条件退回「整页里可见的标题正好有一个是 Team」 | `3 failed, 30 passed in 16.07s` | 3 条：`test_success_means_the_settings_left_nav_marks_team_as_the_current_page`、`test_success_needs_the_left_nav_to_say_team`、`test_without_the_settings_window_nothing_is_picked` |
| `mut/mut-3.txt`：成功的条件不认 aria-current：左栏里有一项叫 Team 就算 | `2 failed, 31 passed in 16.15s` | 2 条：`test_success_means_the_settings_left_nav_marks_team_as_the_current_page`、`test_success_needs_the_left_nav_to_say_team` |
| `mut/mut-4.txt`：open_settings 里等左栏的那一条退回整个页面上找 | `1 failed, 32 passed in 16.68s` | 1 条：`test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there` |

mut-4 第一遍没有红（`mut/mut-4-first.txt`：`33 passed in 16.19s`）：page_wait_test.py 的那两种情形按选择器里的字认行，选择器一被改掉就整段跳过；改成按「等的是哪个钮」认行之后才红（留下这一遍的驱动是 `scripts/mut4-first.py`）。五遍的汇总是 `mut/mut-run.txt`。

## 5. 全量 pytest（`ae0bedae` 的干净检出上）

全量：`1 failed, 474 passed, 11 subtests passed in 233.88s (0:03:53)`，退出码 1（`pytest-full.txt`；12:26:32 起跑，12:30:27 收；检出是 /tmp/bot-wt/r42p，跑之前 git status --porcelain 为空；文件里只有头一行和 pytest 输出的最后 6 行，完整的输出没有存）。挂的是核对 ACCEPTANCE 那一行的守卫（`test_the_pytest_line_in_acceptance_matches_what_is_collected`）：测试多了 5 条，pytest 那一行还写着总数 470、`ui_footprint_goto_team_test.py` 8 条，实际是 475、13 条——按设计拦住了，第四个提交把那一行改掉。那一行在 `faa6dbdf` 上就已经对不上了（那个提交是从别的分支 cherry-pick 过来的，当时没有跑全量）。起跑时负载 13.68、收时 19.50，比平时的 216–219 秒慢；起跑之前没有先看负载。

## 6. 第 1、2 处钉住时的证据（`faa6dbdf`；09:39 前后）

那时测试 11 条。`early/mut.sh`、`early/mut1.sh`、`early/mut1.py` 把脚本改坏三种样子，各跑一遍 goto_team 的测试：对照 `11 passed in 0.16s`；拿掉找钮的可见过滤 `1 failed, 10 passed in 0.17s`；标题的选择器改成只看 h1 `1 failed, 10 passed in 0.16s`；标题拿掉可见过滤 `1 failed, 10 passed in 0.18s`（原件 `early/mut-0.txt`、`early/mut-1.txt`、`early/mut-2.txt`、`early/mut-3.txt`）。第三个提交之后脚本不再按标题找，后两个变异对着的是当时的脚本。计数文件改放临时目录之后的探针（`early/probe-leftover.out`，驱动 `early/probe-leftover.sh`）：

```
跑之前 /tmp 下 ui-footprint-goto-team-*：0
11 passed in 0.14s
跑之后 /tmp 下 ui-footprint-goto-team-*：0
TMPDIR 指到一个临时目录再跑一遍：
11 passed in 0.16s
那个 TMPDIR 里剩下的条目：0；/tmp 下 ui-footprint-goto-team-*：0
模拟被打断（子进程 0.2 秒后被杀）：
TimeoutExpired（按预期被杀）
被杀之后 GTT_CNT 还在： True
Python 临时目录的做法：with 块退出时 shutil.rmtree 整个目录；上面这个探针目录由我手动删： 已删 True
```

## 截图（入库七张，作者逐张打开看过；都是 1319×859）

- `case3/before-c1.png`、`case3/before-c3.png`：改前 c1、c3 调用之后。设置窗左栏 Team（角标 3）高亮；内容区是「Team」这个 Bot 的详情页——返回箭头、紫色头像、Name = Team、Engine（Built-in engine，模型 glm-5.3-flash）、Agent preset（DS Bot default (Standard)）、Working folder（Team workspace）。
- `case3/before-c2.png`：改前 c2 调用之后，设置窗停在真的 Team 页：Main Bots 是 Chief、TeamTools、Team 三个 chip，All Bots · 3 列着 Chief（Chief of Staff，Main Bot）、TeamTools（Task runner）、Team；Group chats · 0、Scheduled tasks · 0。
- `case3/after-c1.png`、`case3/after-c2.png`、`case3/after-c3.png`：改后三次调用之后，都是 Team 页；after-c1 那张最下面一块还是 Loading…，后两张画完了。
- `footprint/after-03-bot-preset-dropdown.png`：改后第 7 步的第三项——TeamTools 的详情页，Agent preset 下拉打开着五个内置选项。

## 文件表

| 文件 | 是什么 |
|---|---|
| home-fresh-boot.txt | 建隔离 home 的 fresh-boot 输出（11:51–11:53，--keep） |
| case3/ | 实走的输出和截图：before- 是改前那一遍，after- 是改后那一遍；run.out 是脚本自己的输出（每一步的候选、中心点、调用前后的页面状态） |
| footprint/ | 界面上真跑第 7 步的输出（before- 改前，after- 改后）和改后的第三张截图 |
| mut/ | 第 4 节：red.txt、mut-0 到 mut-4、mut-4-first、mut-run |
| early/ | 第 6 节：`faa6dbdf` 时的变异输出、计数文件的探针输出和做它们的脚本 |
| pytest-full.txt | 第 5 节的全量输出 |
| scripts/ | k083-case3.sh（实走：起界面、建叫 Team 的成员、三种状态下调用原样的 goto_team）；mut-k083c.py、mut4-first.py、red-again.py（变异和先红的驱动；都只写自己的输出、跑完还原脚本并核对 sha256） |
| patches/ | build-44.sh（第三个提交的入库脚本（m34 重出、改法可重放的核对、五个文档从 ae0bedae 重放、暂存、守卫、清单；提交之前先核对那一段原样取自 m33 入库的 build-43.sh，只换了页名和核对脚本名））；docs-r43b.py（第三个提交的文档脚本）；mk34.py（入库和写这一页）；msg-r43b.txt（第三个提交的提交说明）；patch-k083.py（判据脚本三处改法的记录（每处旧文本要求正好出现一次，再跑一次都是「已有」；在 80aeb909 的那一份上跑一遍，得到的就是 ae0bedae 的那一份））；verify-r34.sh（核对文档脚本：从 ae0bedae 按入库的顺序重放，五个文档要和提交里的逐字节相同） |

## 复现

在这个提交的干净检出里（要 /tmp/r43-run 在）：

```
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/evidence_checksums_test.py      # 每个证据目录的 SHA256SUMS 都是准的
python3 -B -m pytest -q -p no:cacheprovider scripts/tests/ui_footprint_goto_team_test.py scripts/tests/page_wait_test.py   # 33 passed
bash work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/verify-r34.sh . /tmp/m34-verify   # 这一轮的五个文档从 ae0bedae 重放
bash work/p10-product-polish/evidence/m34-k083-2026-12-12/scripts/k083-case3.sh <试验目录> <隔离 home> <输出目录>   # 第 1 节的实走再跑一遍（要 key；成员叫 Team 的那一遍照实记）
```

m34 里的文件重出：`python3 work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/mk34.py .`（不带 --write 只比对）。

