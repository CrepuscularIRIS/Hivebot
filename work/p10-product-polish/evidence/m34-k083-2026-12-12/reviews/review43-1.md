通过；阻塞 0 条、不阻塞 7 条。四个提交的范围和 PR 正文说的一致（`scripts/` 只动两个测试文件，`app/` 没动）。K-083 的改法认得准：对着 0.4.7 的包（`settings-CgaCI17c.js`）和 m34 的实走读数、七张截图核过——设置窗是 `div[role=dialog].bt-settings`，左栏是 `nav.bt-settings-nav`，当前页的钮带 `aria-current="page"`，页内锚点那条 nav 用的是 `aria-current="location"`、类名不含 settings-nav，三条新表达式都落在这套结构上；三种边界（左栏里两项同名、当前页的钮没有 aria-current、设置窗没开）分别是取文档顺序第一个、回 1、回 1，不会误判成通过。测试：对着 80aeb909 的脚本我自己跑出 6 条红，和 `mut/red.txt` 同名同序（跑了两遍）；m34 的五个变异重跑还是 3、3、2、1 条红；我另做的 9 个变异 7 个红、2 个活（认成功那一条的可见过滤、「取第一个」换成取最后一个的另一种写法），还有 1 个只有静态断言拦——都是 0.4.7 上暂时等价的写法，算测试没钉住，不算判据错。文档和证据：抽了 15 组数（时刻、条数、rc、sha256 前 16 位）回到原件和 git，全对；ACCEPTANCE 的 pytest 行和实际收集到的一致（475；goto_team 13、page_wait 20），两个守卫 21 passed、三个守卫 37 passed；`verify-r43.sh`（e010848e）和 `verify-r34.sh`（a695af73）在我的共享克隆里都 PASS，11 个证据目录 `sha256sum -c` 都是 rc=0，三处改法在 80aeb909 的那一份上重放得到的就是 ae0bedae 的那一份。7 条不阻塞：最该改的一处是判据脚本自己的注释（`gui-footprint-check.sh:88`）和 `patch-k083.py:32` 里还留着 H-258 那句「设置窗三次都停在 Overview 上」，和 m34 自己的读数相反——PR 正文和 H-258 都说「只有提交说明不回改、别处写准了」，漏了这一处；其余是 m34 README 文件表的「第三个提交」「五个文档」、build-44.sh 头注释的「十个目录」、H-257 和 H-258 对同一遍实走的叫法不一致、PR 正文和 PLAN 的三句小出入，以及「认成功」在 Team 里 Bot 的详情页上也成立这一层 README 没写。没核的：没起界面（第 7 步和实走都以入库的读数为准），a695af73 上没跑全量，没入库的第二遍实走和「11:51 建 home」的时刻回查不了，m33 的 gate-test.sh、src-check.sh 没重跑（它们写 /tmp/r43-run）。

下面 m33 指 work/p10-product-polish/evidence/m33-post-merge-76-2026-12-12/，m34 指 work/p10-product-polish/evidence/m34-k083-2026-12-12/，判据脚本指 work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh，goto_team 测试指 scripts/tests/ui_footprint_goto_team_test.py。我的克隆是 /tmp/r42-review/r43a/wt（a695af73）和 /tmp/r42-review/r43a/wt1（e010848e），都是 git clone --shared 出来的；跑出来的输出留在 /tmp/r42-review/r43a/（out/、m34-verify/、m33-verify/、replay/）。审的检出 /tmp/bot-wt/r43-review 审前审后 `git status --porcelain --ignored` 都是 0 行。

## (1) 改法对不对：对

- 结构。0.4.7 的包在 /tmp/r43-run/k083/trial/squashfs-root/resources/app/ui/dist/assets/settings-CgaCI17c.js（package.json 里 version 是 0.4.7）：设置窗是 `div.bt-settings-layer > div[role=dialog].bt-settings > div.bt-settings-rail > nav.bt-settings-nav`；左栏每一项是 `button.bt-settings-item`，当前页的带 `aria-current="page"`（`"aria-current":t?`page`:void 0`，t 是 `!L&&W.id===e.id`）；内容区头上还有一条 `nav.bt-settings-anchors`（页内锚点），它的钮带的是 `aria-current="location"`。整个 dist 里含 settings-nav 的类名只有 bt-settings-nav 一个。所以 `[role=dialog] nav[class*=settings-nav] button`（判据脚本 :66、:84）和 `…button[aria-current=page]`（:89）都只落在左栏上。
- 对着 m34 的读数。改前（case3/before-run.out）：:7 设置窗停在 Overview 时「第一行正好是 Team」的可见钮有三处——侧栏会话行、左栏那一项（x 121、y 322，祖先 `nav.bt-settings-nav < div.bt-settings-rail < div[role=dialog].bt-settings < div.bt-settings-layer`）、Overview 上的卡片（x 657、y 174）；:8 取最后一个点是 729 232「Team / glm-5.3-flash」；:10、:15、:22 三次都 rc=0；:11、:23 之后 page 是 Team 而内容是详情页。改后（case3/after-run.out）：:10、:15、:22 三次 rc=0，:11、:16、:23 之后都是 Team 页（Main Bots、All Bots · 3）。七张截图我逐张打开看过：before-c1、before-c3 是「Team」这个 Bot 的详情页（左栏 Team 高亮），before-c2 和 after-c1、c2、c3 是真的 Team 页（after-c1 最下面还是 Loading…），footprint/after-03 是 TeamTools 的详情页、下拉开着五个内置选项——和 README.md:88-93 说的一致。
- 三种边界。左栏里有两项同名的钮：取文档顺序第一个（:84-85 的 `all[0]`）；0.4.7 左栏的顺序是各分区、Engine 组、末尾分区，左栏 12 项里只有一个 Team（截图），就算将来 Engine 组里出现一个叫 Team 的，分区那一项也在前。当前页的钮没有 aria-current：认成功一直回 no，三轮后回 1，报「R3 FAIL: 设置窗里没有打开 Team 页」——偏严，不会把错的判成对；0.4.7 上当前页的钮一定带（见上），只有选着某个 Engine 时带的是 Engine 那一颗。设置窗没开：找钮回空、不点，认成功回 no，回 1（after-run.out:17 `closed {"page":"",…}`）。
- 一层没写到的（见第 3 条）：「左栏把 Team 标成当前页」在 Team 里 Bot 的详情页上也成立，新条件单靠自己是必要的、不是充分的；现在判得对靠的是找钮只在左栏。从详情页点左栏那一项会回到 Team 列表页（before-run.out:13-16）。
- 提醒（不算问题）：三条表达式绑住了 0.4.7 的类名 bt-settings-nav；换基座版本时第 7 步会报「设置窗里没有打开 Team 页」，这句话里没提选择器。

## (2) 测试钉没钉住：该红的基本都红，两处写法没钉住（第 2 条）

- 「对着没改的脚本 6 条红」我自己核了两遍：a695af73 的两个测试文件对着 80aeb909 的判据脚本，`6 failed, 26 passed, 1 skipped`，六条和 mut/red.txt 同名同序（test_a_bot_named_team_elsewhere_is_not_picked、test_candidates_come_only_from_the_settings_dialog_left_nav、test_success_means_the_settings_left_nav_marks_team_as_the_current_page、test_success_needs_the_left_nav_to_say_team、test_without_the_settings_window_nothing_is_picked、test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there）。那 1 个 skipped 是 xvfb_reap_test.py:61（我的克隆不在 bot-reap 允许清理的根目录下），和 K-083 无关；作者那里是 27 passed。
- m34 的五个变异我用入库的 mut-k083c.py（拷一份、只改输出目录）重跑：对照全绿，mut-1 到 mut-4 还是 3、3、2、1 条红，红的名字和入库的一样。
- 我另做的 9 个（和第 4 节的五个都不同；驱动 mut-r43a.py、mut-r43a-2.py，每个跑完还原并核对 sha16 aa23289fb6f1cdd2）：

| 变异 | 改了什么 | 结果 |
|---|---|---|
| m0 | 对照不改 | 32 passed, 1 skipped |
| mA | 认成功那一条拿掉可见过滤（`.find(e => e.getClientRects().length > 0)` 改成 `.find(() => true)`） | **活**：32 passed, 1 skipped |
| mB | 找钮那一条 `all[0]` 改成 `all.at(-1)` | **活**：32 passed, 1 skipped |
| mC | 认成功那一条改成比整段文字（不取第一行） | 1 条红：test_success_needs_the_left_nav_to_say_team |
| mD | 找钮那一条改成比整段文字 | 3 条红：test_a_bot_named_team_elsewhere_is_not_picked、test_only_visible_buttons_named_team_are_candidates、test_without_the_settings_window_nothing_is_picked |
| mF | 找钮那一条不限左栏（`[role=dialog] button`），仍取第一个 | 1 条红，只有静态断言：test_candidates_come_only_from_the_settings_dialog_left_nav |
| mI | 三轮都没等到也回 0 | 1 条红：test_it_gives_up_after_three_tries |
| mL | open_settings 等左栏那一条拿掉可见过滤 | 1 条红：test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there |
| mR | goto_team 点那一下整行拿掉 | 4 条红（静态 1、行为 3） |
| mS | 认成功那段每轮只读一次（seq 1 10 改成 seq 1 1） | 4 条红（静态 1、行为 3） |

## (3) 文档和证据对不对得上：对得上（第 4、5 条是文件表里的数）

抽了 15 组回到原件和 git：

| 说法（在哪） | 原件 | 结果 |
|---|---|---|
| 判据脚本 sha16 230a7a409c5e78f4 → aa23289fb6f1cdd2（m34 README.md:32） | `git show <提交>:判据脚本 \| sha256sum`：80aeb909、e010848e、faa6dbdf 是 230a7a409c5e78f4，ae0bedae、a695af73 是 aa23289fb6f1cdd2；m2 的 SHA256SUMS 那一行和实际文件相同 | 对 |
| goto_team 那一段 e7984edde82934b6 → 48c881cd20af0da4（README.md:32；两份 run.out 的第 2 行） | e010848e 是 e7984edde82934b6，ae0bedae、a695af73 是 48c881cd20af0da4 | 对 |
| 实走 12:15:01–12:15:27、12:15:52–12:16:18（README.md:7） | before-run.out:1、:24；after-run.out:1、:24 | 对 |
| 第 7 步 rc=1 12:17:53、rc=0 12:18:33（README.md:25-26） | footprint/before-run.out:10、after-run.out:11 | 对 |
| 先红 6 failed, 27 passed in 16.64s 和六个名字（README.md:42-51） | mut/red.txt；我自己两遍都是这六条 | 对 |
| 五个变异 33/16.73、3+30/17.11、3+30/16.07、2+31/16.15、1+32/16.68，mut-4-first 33/16.19（README.md:59-65） | mut/mut-0 到 mut-4、mut-4-first.txt | 对 |
| 全量 1 failed, 474 passed, 11 subtests passed in 233.88s、rc=1、12:26:32–12:30:27、负载 13.68 和 19.50（README.md:69） | pytest-full.txt | 对 |
| early 四个数（README.md:73） | early/mut-0 到 mut-3.txt | 对 |
| m33 全量 470 passed, 11 subtests passed in 216.39s、rc=0、11:16:53 起跑、负载 6.37、11:20:33 收（m33 README.md:28-39） | pytest.txt 头尾、driver.out | 对 |
| model_check pass=15 fail=0、守卫 37 passed in 2.20s（m33 README.md:33-34） | model-check.txt、doc-guards.txt | 对 |
| 20 单元 11:21:04–11:32:19、SOAK RESULT: PASS、11:32:17 汇总那一行、crash 2、graceful-stop 1、normal 17、六项都是 0、11:28:29 被拒、11:28:40 成（m33 README.md:41-43） | soak/driver.out、soak/soak.out:40-41、56、69、79-80（81 行） | 对 |
| 合并提交 80aeb909：父 f00298eb、a9c0ee39，树相同，scripts/、app/ 没改，11:15:40、gh 的 11:15:41（m33 README.md:11-14） | git log、git rev-parse 两个树、git diff --stat（0 行）、pr-merge.json | 对 |
| gate-test「11:33:55 跑的」「整遍用时 2.1s」；src-check 里 mk33.py 的 sha16 ce5317dd37028fa5（m33 README.md:64、78、83） | gate-test.txt、src-check.txt、sha256sum mk33.py | 对 |
| 复查文件 sha16 353bfa514e396b1f、a2a6806d5d50fe63，64 行（m33 README.md:55） | sha256sum、wc -l | 对 |
| m34 重出 120 行 42 个文件、m33 重出 108 行 27 个文件（PR 正文、verify 输出） | 我重放两个核对脚本的输出 | 对 |

- ACCEPTANCE 的 pytest 行：`python3 -m pytest --collect-only -q scripts/tests` 收集到 475，goto_team 13、page_wait 20，和那一行写的（475 条全过、`ui_footprint_goto_team_test.py` 13 条、`page_wait_test.py` 20 条、「整遍跑过的十次」正好十个提交）一致；核对这一行的守卫在 a695af73 上是绿的。按你给的两条命令跑：`python3 -m pytest -q scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py` 是 21 passed（在克隆里 1.53s；在检出里加了 -p no:cacheprovider 和 PYTHONDONTWRITEBYTECODE=1，21 passed in 1.99s）；三个文档守卫 37 passed。
- 回查不了的：home-fresh-boot.txt 里没有时刻，「11:51 用 fresh-boot 建的」只能对到作者运行目录里 fresh-boot.txt 的修改时间 11:53:52；复查文件的修改时刻 git 不留；第二遍实走没入库；入库脚本里闸和来源清单那两道核对（gate-test.sh、src-check.sh）我没重跑，它们会写 /tmp/r43-run。

## (4) 幻觉日志 H-257 到 H-259：说法基本准，几处出入（第 1、6 条）

- H-257（:285）：和 m34 README.md:19、work/LOG.md 的说法一致；被删的那一遍本身回查不了。「怎么发现的」一栏里叫它「第一遍的读数」，和本行第一栏的「第二遍实走」不是一个叫法。
- H-258（:286）：引的提交说明和 `git log -1 ae0bedae` 对得上（是转述，不是逐字——原文的「」括的是条件本身）。「三次调用都回 0，两次停在详情页上」和入库读数一致。不准的是「后果与纠正」：说只有提交说明不回改，其实判据脚本的注释和 patch-k083.py 里还留着同一句（第 1 条）。
- H-259（:287）：准。版本行已是「中午」，枚举里有「第 43 轮 K-083 实走到之后、写证据页时三条」。表头计数 57+27+85+82+8=259，259 行、编号不重复。
- 该记而没记的：见第 6 条。

## (5) PR 正文有没有说过头：没有说过头的，三句小出入（第 7 条）

影响面、提交表、「核对」里的数（九个、十一个目录，两步加四项——我重放 verify-r34.sh 的输出正好是两行步骤加四行）、「作者的更正」、「没做的」都和原件对得上。

## 不阻塞（7 条）

### 1. 判据脚本自己的注释和改法记录里还留着 H-258 那句错话（不阻塞）
- 文件和行号：work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh:88；work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/patch-k083.py:32；对照 docs/product/AI-HALLUCINATION-LOG.md:286（H-258）、m34 README.md:11-17、19。
- 证据：`grep -n '设置窗三次都停在 Overview 上'` 在 a695af73 里有两处，都是「（实走到：成员叫 Team 时三次调用都回 0，设置窗三次都停在 Overview 上）」。入库的读数正相反：case3/before-run.out:11 `after.c1 {"page":"Team",…"heads":["Team"],"memberRows":["Delegated to"]…}`、:14 `before.c2 {…"heads":["Team","Profile","Engine","Agent preset","Working folder",…],"memberRows":["Delegated to","1 entry","Duplicate","Delete Bot"]…}`、:16 `after.c2 {…"heads":["Team","Main Bots","All Bots · 3","Group chats · 0"]…}`、:23 `after.c3 {…"Profile","Engine","Agent preset",…}`——改前三次的落点是详情页、Team 页、详情页；停在 Overview 上回 0 的是没入库的第二遍。H-258 写「提交说明已推送，不回改；m34 的 README 和 work/LOG.md 按两条路写准」，PR 正文写「a695af73 的文档和 m34 的 README 写准，提交说明不回改」，都漏了这一处；这份注释是跟着 PR 进主线的验收判据脚本。
- 建议：把这句改准（脚本 :88 和 patch-k083.py:32 的替换文本同改），m2 的 SHA256SUMS 那一行、mk34.py 里的两个 sha16 和 README 第 1、3 节跟着重出，H-258 的「后果与纠正」补半句。并进这一笔的后续提交，或留到下次动这份脚本时一并改——现在改会牵动 m2、m34 两页的清单和读数，由你定。

### 2. 两处写法没有测试钉住（不阻塞）
- 文件和行号：scripts/tests/ui_footprint_goto_team_test.py:37-78（FAKE_DOM）、:128-134、:149-165；判据脚本 :84-85、:89。
- 证据：上面表里的 mA、mB 活了；mF 只有静态断言红。mA：认成功那一条的可见过滤（`.find(e => e.getClientRects().length > 0)`）拿掉没有测试变红，FAKE_DOM 里没有「藏着没画出来的 aria-current=page 的 Team 钮」这种情形。mB：「取第一个」只靠 :134 的 `assertNotIn("all[all.length - 1]")` 这一个写法钉着，FAKE_DOM 的左栏里（:52-53）只有一颗 Team，取第一个和取最后一个分不出。mF：假页面里左栏那一项排在卡片前面，「不限左栏、取第一个」也照样取到它，两条假页面测试（:149、:155）照样过。今天在 0.4.7 上三种写法都等价：关掉设置窗之后读数里 page 是空串（after-run.out:17），左栏只有一颗 Team。
- 建议：FAKE_DOM 加两种情形并各配一条断言——左栏里藏着一颗没画出来的 aria-current=page 的 Team 钮时认成功回 no；Team 那一项后面再放一颗第一行也是 Team 的钮时找钮还回 215 339。

### 3. 「认成功」在 Team 里 Bot 的详情页上也成立，README 和测试说明没写这一层（不阻塞）
- 文件和行号：m34 README.md:7、:12、:35；scripts/tests/ui_footprint_goto_team_test.py:113-119、:161-165；判据脚本 :87-89 的注释。
- 证据：before-run.out:11、:14 里 page 是 Team 而内容是「Team」这个 Bot 的详情页；footprint/after-03-bot-preset-dropdown.png 是 TeamTools 的详情页，左栏 Team 仍高亮；包里左栏的 aria-current 看的是 `!L && W.id === e.id`，开详情页不改 W.id。所以新条件是必要的、不是充分的——README.md:35 只写了「停在 Overview 上标的是 Overview，点了 Team 之后标的是 Team」。README.md:12 表里改前 c2「调用之前停在：Team」是左栏标记的读数，实际停在详情页（正文 :17 说了；:7「c2 已经停在 Team 页」是改后那一遍才成立的状态）。脚本流程里到不了这个状态（0.4.7 重开停在 Overview；真在详情页时点左栏那一项会回 Team 页，before-run.out:13-16）。
- 建议：README 第 3 节第 2 条加一句；FAKE_DOM 加一个「详情页」情形，钉住找钮在详情页上也只回左栏那一项、认成功回 team，把这个已知局限写成测试。

### 4. m34 README 文件表把提交序号和文档数写错（不阻塞）
- 文件和行号：m34 README.md:106（「第三个提交的入库脚本」「第三个提交的文档脚本」「第三个提交的提交说明」「五个文档从 ae0bedae 重放」「五个文档要和提交里的逐字节相同」）、:115（「这一轮的五个文档从 ae0bedae 重放」）；来源 work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/mk34.py:38、:39、:244。
- 证据：build-44.sh:2 写的是「第 43 轮第四个提交」，README.md:3 写的是「这一页和文档是第四个提交」；build-44.sh:5、:26 和 verify-r34.sh:2、:9、:20-22 都是六个文档（work/LOG.md、PLAN.md、ACCEPTANCE.md、RELEASE-NOTES.md、AI-HALLUCINATION-LOG.md、KNOWN-ISSUES.md），我重放的输出是「已写 6 个文件」「六个文档和提交里的逐字节相同」。和上一轮 review42-1 第 1 条同一种错。
- 建议：mk34.py 三处常量改准（第四个、六个），重出 README。

### 5. build-44.sh 头注释的目录数（不阻塞）
- 文件和行号：work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/build-44.sh:5。
- 证据：:5 写「十个目录的清单」，:38 的循环是十一个（m1-clean-install、m2-ui-footprint、m26 到 m34）；PR 正文和提交说明写的都是「十一个目录」。
- 建议：改成十一个（要动入库的文件，随下次重出 m34 时改，或不动、记一笔）。

### 6. 幻觉日志里 H-257、H-258 的几处出入（不阻塞）
- 文件和行号：docs/product/AI-HALLUCINATION-LOG.md:285、:286。
- 证据：(a) 同一遍实走三个叫法：H-257 第一栏「第二遍实走（12:00:55–12:02:33，第一遍走通的那一次）」，H-257「怎么发现的」一栏「要引第一遍的读数时」，H-258「实际情况」一栏「是第一遍（引导框挡着、没点到）的机制」；m34 README.md:19 叫它「第二遍」（第一遍是 11:58 没起图形界面的那一遍）。(b) ae0bedae 的提交说明写「对着没改的脚本 5 条红」，提交进去的测试对着没改的脚本是 6 条红；PR 正文「作者的更正」和 README.md:53 都更正了，幻觉日志没有这一条——同一条提交说明的另一处记成了 H-258。(c) 没记、以前也没有先例、记不记由你定：ae0bedae 上全量起跑前没看负载（work/LOG.md 第 43 轮里自己记了）；mut-4 第一遍没红（page_wait_test.py 第一版判得松，README.md:65 记了）；实走脚本头两版的毛病（带着 ELECTRON_RUN_AS_NODE、没点 Skip）只在 README.md:19 带了一句。
- 建议：(a) 统一成「第二遍」；(b) 在 H-258 里补半句或另记一条；(c) 你定。

### 7. PR 正文和 PLAN 的三句小出入（不阻塞）
- 文件和行号：/tmp/r43-run/pr-body-77.md「作者的更正」第 1 条、「提交」表第 4 行；work/p10-product-polish/PLAN.md:120。
- 证据：(a)「a695af73 的文档和 m34 的 README 写准，提交说明不回改」漏了第 1 条说的脚本注释。(b)「证据页 m34（同一个 home 上改前、改后各实走一遍的输出和七张截图；…」——七张里六张是实走的，第七张 footprint/after-03-bot-preset-dropdown.png 是第 7 步的（README.md:88-93 分得对）。(c) PLAN.md:120「主工作区快进到 80aeb909（PR #75 合并之后，之前的目标是 f00298eb…」——80aeb909 是 PR #76 的合并提交，括号里的话是从上一版（f00298eb、PR #75）留下来的。
- 建议：(a)(b) 正文里补半句；(c) 括号里的「PR #75」改成「PR #76」，或把「之前的目标是 f00298eb」说成「PR #75 合并之后的目标」。

## 实际做的核验

都在 /tmp/r42-review/r43a/ 下做，检出 /tmp/bot-wt/r43-review 里只读（在那里面只跑了不带缓存、不写字节码的 pytest，和只读的 git、sha256sum、grep）。(1) 读 PR 正文、`git log --stat 80aeb909..a695af73`、四个提交的说明、m33 和 m34 的 README、判据脚本全文、两个测试文件和六个文档的 diff。(2) 0.4.7 的包：在 /tmp/r43-run/k083/trial 的 settings-CgaCI17c.js 里 grep bt-settings-nav、aria-current、role=dialog、bt-settings-anchors、data-leaving。(3) m34：case3 两份 run.out、七张截图逐张打开、footprint 两份输出、mut/ 和 early/ 各文件、pytest-full.txt、home-fresh-boot.txt、k083-case3.sh、mut-k083c.py、red-again.py、patch-k083.py、mk34.py、docs-r43b.py、build-44.sh、verify-r34.sh。(4) 在克隆 wt（a695af73）里：`python3 -B mut-r43a.py`、`mut-r43a-2.py`（先红两遍、我的 9 个变异），入库的 mut-k083c.py 拷出去改了输出目录重跑五个变异，`python3 -m pytest -q scripts/tests/product_docs_tables_test.py scripts/tests/evidence_checksums_test.py`（21 passed），`pytest --collect-only -q scripts/tests`（475）。(5) 在克隆里重放：`patch-k083.py` 作用在 80aeb909 的那一份上，cmp 和 ae0bedae 的逐字节相同，再跑一遍三处都是「已有」；`verify-r34.sh`（wt，a695af73）PASS，`verify-r43.sh`（wt1，e010848e）PASS。(6) 在检出里：`PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -q -p no:cacheprovider` 跑那两个守卫（21 passed in 1.99s）和三个文档守卫（37 passed in 2.38s）、`pytest --collect-only`；11 个证据目录 `sha256sum -c --quiet SHA256SUMS` 都是 rc=0；`git show` 各提交的判据脚本算 sha256；m33 的 pytest.txt、model-check.txt、doc-guards.txt、driver.out、soak/、gate-test.txt、src-check.txt、pr-merge.json 对 README；`git log`、`git rev-parse`、`git diff --stat` 核合并提交。(7) 幻觉日志：行数、编号、分类计数、H-254 到 H-259 的各栏。(8) 收尾：检出 `git status --porcelain --ignored` 0 行；两个克隆各 `git status --porcelain` 0 行，克隆里的判据脚本 sha16 是各自提交的那一份（wt 是 aa23289fb6f1cdd2，wt1 是 230a7a409c5e78f4）。没做：没起 DS-Bot 界面、没用 key、没跑全量、没重跑 gate-test.sh 和 src-check.sh。
