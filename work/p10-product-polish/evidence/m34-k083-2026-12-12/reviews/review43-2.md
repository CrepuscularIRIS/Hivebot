通过；阻塞 0 条、不阻塞 6 条。

复查对象是第五个提交 `a8f2b8ca`（PR #77 的头：`gh pr view 77` 报 headRefOid a8f2b8cabb55146ad3d8b098d67b23241b8f09a1、OPEN、未合并）。检出 /tmp/bot-wt/r43-review 我动到了 a8f2b8ca，审前审后 `git status --porcelain --ignored` 都是 0 行；实验都在 /tmp/r42-review/r43b/（克隆 wt 是 a8f2b8ca 的共享克隆；输出在 out/、verify/、replay/）。下面判据脚本指 work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh，goto_team 测试指 scripts/tests/ui_footprint_goto_team_test.py，m34 指 work/p10-product-polish/evidence/m34-k083-2026-12-12/，幻觉日志指 docs/product/AI-HALLUCINATION-LOG.md。

## 核过的

### 一、上一次的 7 条

| 条 | 结论 | 证据 |
|---|---|---|
| (1) 判据脚本的注释和 patch-k083.py 的替换文本 | 改掉了 | 判据脚本 :88-89、m34/patches/patch-k083.py:32-33。`grep -n '设置窗三次都停在 Overview' ` 在这两份里 0 处（剩下的只有 patch-r43a.py:18 的 OLD_C 和 mk34.py、docs-r43c.py 里引述旧话的句子）。去掉注释行后 a695af73 和 a8f2b8ca 的脚本逐行相同（`diff <(git show a695af73:… \| grep -v '^ *#') <(git show a8f2b8ca:… \| grep -v '^ *#')` 无输出）。脚本 sha256 前 16 位 3ca822c691636ca0，m2 的 SHA256SUMS 那一行相同。重放：现在的 patch-k083.py 作用在 80aeb909 的那一份上，`cmp` 和 a8f2b8ca 的逐字节相同，再跑一遍三处都是「已有」；patch-r43a.py 作用在 a695af73 的四个文件上，判据脚本、m2 的 SHA256SUMS、patch-k083.py、goto_team 测试四个文件都和 a8f2b8ca 逐字节相同。 |
| (2) 三条新测试拦不拦得住 mA、mB | 改掉了（拦得住）；入库的 mut-5 改得不对，见不阻塞 1 | 我自己把脚本改坏、在克隆里跑（out/mA.txt、mB.txt、mB2.txt、mF.txt）：mA（认成功那一条只把 `.find(e => e.getClientRects().length > 0)` 换成 `.find(() => true)`）→ `1 failed, 34 passed, 1 skipped`，红的是 test_a_hidden_button_marked_as_the_current_page_does_not_count（测试 :128）；mB（`all[0]` 换成 `all.at(-1)`）→ 1 failed，红的是 test_only_the_first_team_button_in_the_left_nav_is_picked（:134）；再试第三种写法 `all.pop()` → 同一条红；mF（找钮那一条放宽到 `[role=dialog] button`、仍取第一个）→ 只有 test_candidates_come_only_from_the_settings_dialog_left_nav 一条红，两条假页面测试照样过——仍然只有静态断言拦，README.md:71 如实写了（「mF…只有静态断言拦——0.4.7 的页面里左栏排在内容区之前，行为测试分不出」）。那 1 个 skipped 是 xvfb_reap_test.py:61（克隆不在 bot-reap 允许清理的根目录下），和 K-083 无关。入库的 mut-6（`all[0]` 换成 `all.at(-1)`）和我的 mB 是同一个改法。我上一次另做的 mC、mD、mI、mL、mR、mS 在 a8f2b8ca 上还是红（2、5、1、1、4、4 条）。入库的七个变异用入库的 mut-k083c.py（拷一份、只改输出目录）重跑：对照全绿，mut-1 到 mut-6 依次 5、5、3、1、4、1 条红，和 README.md:63-69 相同。 |
| (3) README 第 3 节有没有写准 | 改掉了 | README.md:35：「开着 Team 里某个 Bot 的详情页时，左栏仍把 Team 标成当前页（实走的读数里就有：case3/before-run.out 的 after.c1、before.c2）——这个条件是必要的、不是充分的，判得对靠的是第 1 条只在左栏里找；在详情页上点左栏那一项会回到 Team 列表页」。判据脚本 :89 同样一句；test_on_a_bot_detail_page_the_left_nav_still_says_team（:140）把它写成测试（detail-page 情形下找钮回 215 339、认成功回 team）。 |
| (4) 文件表的提交序号、文档数 | 改掉了 | README.md:119：「build-44.sh（第四个提交的入库脚本（…六个文档从 ae0bedae 重放…）」「docs-r43b.py（第四个提交的文档脚本）」「msg-r43b.txt（第四个提交的提交说明）」「verify-r34.sh（核对第四个提交…六个文档…只适用于 a695af73 那个提交；之后的提交用 verify-r35.sh）」；README.md:128「六个文档先从 ae0bedae 重放 docs-r43b.py、再重放 docs-r43c.py」。`grep -c '第三个提交的' README.md` 是 0；「五个文档」只剩 README.md:98 里引述旧错的那一处。 |
| (5) build-44.sh 的头注释 | 改掉了 | m34/patches/build-44.sh:5「…守卫 → 十一个目录的清单 → 扫暂存行…」（循环 :38 仍是十一个）。 |
| (6) H-257、H-258 的叫法；H-260 到 H-262 | 没改干净（H-257 漏一处，见不阻塞 3）；H-260 到 H-262 事实基本对得上，两处出入（不阻塞 4、5） | H-258（:286）改准了：「第三遍（点掉了引导框、入库的那一遍）…是第二遍（12:00:55–12:02:33，引导框挡着、没点到；见 H-257）的机制」，纠正栏补了脚本注释那一处（H-261）。work/LOG.md:3152 那一段去掉了「第一遍走通的那一次」。H-257（:285）第一栏是「第二遍实走（12:00:55–12:02:33）」，同一行「怎么发现的」一栏还是「写 m34 的 README 要引第一遍的读数时去找文件」。表 262 行、编号不重复；分类 事实记错 59 + 结论下早了 27 + 判据写错 86 + 工具误用 82 + 误操作 8 = 262，和表头一致；版本行枚举里有「只读审查之后三条」。H-261（:289）对得上：引的原话不是逐字（原文是「三次调用都回 0，设置窗三次都停在 Overview 上」），其余准；「m34 重出时核对」属实（mk34.py:71 比重放结果和现在这一份，:99 比去掉注释后的 goto_team 段）。 |
| (7) PLAN 那一行 | 改掉了 | work/p10-product-polish/PLAN.md:120「主工作区快进到 `80aeb909`（PR #76 合并之后，之前的目标是 `f00298eb`…」。PLAN 另两行（K-083 已修、第 43 轮）也加上了只读审查和第五个提交。 |

### 二、这个提交带进的数，对着文件和 git 核

- 13 → 16 条：`pytest --collect-only -q scripts/tests` 里 ui_footprint_goto_team_test.py 16、page_wait_test.py 20；在检出里跑这两个文件 `36 passed in 17.18s`（克隆里 35 passed, 1 skipped，见上）。
- 6 → 9 条红：我把 80aeb909 的那一份换进克隆、跑这两个文件，`9 failed, 26 passed, 1 skipped in 16.42s`，九条和入库的 mut/red.txt 同名同序（九条里多出的三条就是新补的）。red.txt 自己写的是「工作区里的那两个测试文件；跑的时候 HEAD 是 a695af73」13:24:56，`9 failed, 27 passed in 16.42s`。
- 五个 → 七个变异：mut/mut-0 到 mut-6 都在，入库的时刻是 13:25:30 到 13:27:12，数和 README.md:63-69 逐行相同。
- 475 → 478 条：收集到 478。
- sha256 前 16 位 3ca822c691636ca0：`git show a8f2b8ca:判据脚本 | sha256sum` 是它；m2 的 SHA256SUMS、README.md:32、mut 各文件「改好的那一份」都是它。goto_team 那一段现在是 8b447e3489c339b0（README.md:32 相同）。
- 结论文件：m34/reviews/review43-1.md 107 行、sha256 前 16 位 2d8be5839fa431f8，和我写的 /tmp/r39-run/keep/review43-1.md 逐字节相同（`cmp`），修改时刻 13:19:58；任务书 1b615f974d6c5772、12:52:20，和 /tmp/r43-run/review43-1-prompt.md 相同。README.md:96 写的两个数和两个时刻都对。
- verify-r35.sh：在我的干净克隆里跑 `bash work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/verify-r35.sh /tmp/r42-review/r43b/wt /tmp/r42-review/r43b/verify` → `docs-r43b --strict-first：rc=0；已写 6 个文件；已改 10、新加 6、已有 0`、`docs-r43c --strict-first：rc=0；已写 6 个文件；已改 17、新加 2、已有 0`、`docs-r43c 再干跑：rc=0；干跑 6 个文件；已改 0、新加 0、已有 19`、六个文档和提交里的逐字节相同、m34 重出一样（133 行，51 个文件）、检出还原干净、`VERIFY RESULT: PASS`；克隆前后 `git status --porcelain` 都是 0 行。
- 在检出里（不带缓存、不写字节码）：两个守卫 `21 passed in 1.71s`，三个文档守卫 `37 passed in 2.26s`，m1-clean-install、m2-ui-footprint、m26 到 m34 十一个目录 `sha256sum -c --quiet SHA256SUMS` 都是 rc=0。README 133 行、目录里 51 个文件、SHA256SUMS 50 行。
- PR 正文（`gh pr view 77 --json body`，只看了和 7 条有关的句子和提交表）：「作者的更正」补了「判据脚本里那句注释和改法记录里的同一句当时没有改，只读审查指出，a8f2b8ca 改准（H-261）」；提交表第 4 行改成「实走一遍的输出和六张截图；…和改后的一张截图」；第 5 行是新加的。

## 没核的

- 没起界面：第 7 步和实走都只看入库的读数（这个提交没动判据脚本的代码，这一点我是按去掉注释后的 diff 核的）。
- 没跑全量：478 条的整遍没跑（PR 正文也写明等合并提交上的回测）。
- 入库脚本 build-45.sh 没跑（它要在 a695af73 的施工工作区上跑、会重写 m34 和六个文档）；m33 的 gate-test.sh、src-check.sh 没重跑（它们写 /tmp/r43-run）。
- verify-r35.sh 只在我的克隆里跑，没在 /tmp/bot-wt/r43-review 里跑（按「实验不留在检出里」）。
- README.md:7 新写的「11:51:39–11:53:52」：起点 11:51:39 是 mk34.py:158 里手写的，运行目录里我只对到 fresh-boot.txt 的修改时间 11:53:52，回查不了（README 自己写了「驱动的起止时刻没有入库」）。
- H-260 说的「先红那一遍没有留文件」、ae0bedae 当时看到的「5 条红」：没有原件，只能对文档之间是否一致。
- PR 正文没有逐句核全篇。

## 阻塞

无。

## 不阻塞（6 条）

### 1. 入库的 mut-5 不是我当时的 mA，它的「4 条红」不是 mA 的结果（不阻塞）
- 文件和行号：work/p10-product-polish/evidence/m34-k083-2026-12-12/scripts/mut-k083c.py:14（VIS）、:22；m34/mut/mut-5.txt；README.md:59、:68；work/LOG.md:3156。
- 证据：VIS 是 `).find(e => e.getClientRects().length > 0); if (!cur) return "no";`，整段换成 `.find(() => true)`——数组的右括号、分号和空值判断一起没了。改出来的认成功那一条是 `…button[aria-current=page]").find(() => true) return ((cur.innerText…`，交给 node 是 `SyntaxError: Unexpected token 'return'`（out/mut5-check.out；没改的和真正的 mA 都是合法的，回 "no"）。所以它 4 条红里有 3 条和可见过滤无关（test_on_a_bot_detail_page_the_left_nav_still_says_team、test_success_needs_the_left_nav_to_say_team、test_without_the_settings_window_nothing_is_picked）。真正的 mA 只红 1 条（见核过的 (2)）。README.md:59「mut-5、mut-6 是只读审查自己做的九个变异里活着的那两个（mA、mB）」、README.md:68 那一行「认成功那一条拿掉可见过滤 | 4 failed, 32 passed | 4 条」、work/LOG.md:3156「认成功拿掉可见过滤 4 条」都把它当成 mA。结论（mA 现在被新测试拦住）成立，是我自己改坏脚本跑出来的。
- 建议：VIS 只换 `.find(e => e.getClientRects().length > 0)` 这一处，重跑 mut-5（应是 1 failed），表和三处文字跟着改。

### 2. patch-r43a.py 重跑不是「都是已有」（不阻塞）
- 文件和行号：work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/patch-r43a.py:13（「已有」的判断）、:42-45、:46-66；README.md:119。
- 证据：这两处的新文本原样带着旧文本（新的以旧的开头），重跑时旧文本还在（作为新文本的一部分），:13 的 `new in s and old not in s` 不成立，于是再替换一遍。我在重放目录里从 a695af73 的文件跑第一遍，四个文件和 a8f2b8ca 逐字节相同；第二遍 `:42`、`:46` 两处仍打「已改」，假页面里 detail-page 分支变成 2 个、三条新测试各 2 份定义；第三遍各 3 份。重跑之后 goto_team 测试照样 `16 passed`，看不出来。和它自己的说明（:3「每处旧文本要求正好出现 1 次；再跑一次都是『已有』」）和 README.md:119 的说法不符。入库脚本不重跑它（build-45.sh、mk34.py 都不调），不影响入库。
- 建议：「已有」改成看新文本在、且旧文本只作为新文本的一部分出现（例如 `s.count(new) == 1 and s.count(old) == 1`），或者让锚点带上前一行、使新文本不原样包含旧文本。

### 3. H-257 的叫法没统一干净（不阻塞）
- 文件和行号：docs/product/AI-HALLUCINATION-LOG.md:285；对照 README.md:98、work/LOG.md:3156、PR 正文「7 条都改掉」。
- 证据：:285 第一栏是「第二遍实走（12:00:55–12:02:33）」，同一行「怎么发现的」一栏还是「写 m34 的 README 要引第一遍的读数时去找文件，找不到」（`grep -n '要引第一遍的读数' ` 只剩这一处）。README.md:98「(6)…改准」、work/LOG.md:3156「H-257 统一叫『第二遍』」「7 条都改掉」因此多说了半句。顺带：版本行（:5）仍是「本表覆盖到 2026-12-12 中午」，H-260 到 H-262 是 13:20 到 13:47 记的，和 H-259 记的是同一种没跟上。
- 建议：「第一遍的读数」改成「第二遍的读数」；版本行的时段词看一眼。

### 4. H-262 的纠正栏说过头，归因也差一点（不阻塞）
- 文件和行号：docs/product/AI-HALLUCINATION-LOG.md:290；work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/mk34.py:46-49。
- 证据：:290 写「第五个提交改准；序数和数量写在从文件和 git 里读数的脚本里，不手写」。mk34.py:46-49 的 DESC 里「第四个提交的入库脚本」「第五个提交的入库脚本」「第四个提交的文档脚本」「六个文档…」仍是手写的字面量，只有提交短号是 `T(FOUR)` 这样读出来的。同一行写 PLAN 那一行「（第 42 轮写的）」：那一行是第 42 轮建的，但「PR #75 合并之后」配着 80aeb909 是 e010848e（第 43 轮第一笔）换提交号时留下的（`git log -S'快进到 `80aeb909`（PR #75 合并之后' -- work/p10-product-polish/PLAN.md` 只命中 e010848e 和 a8f2b8ca）。
- 建议：纠正栏改成「提交短号是读出来的，序数和文档数还是手写的」或把这几个数也改成读出来的；「第 42 轮写的」改成「第 43 轮第一笔换提交号时留下的」。

### 5. README 把重跑的 mut-4-first.txt 当成「第一遍」（不阻塞）
- 文件和行号：README.md:71；m34/mut/mut-4-first.txt；对照 README.md:57 和幻觉日志 :288（H-260）。
- 证据：README.md:71「mut-4 第一遍没有红（mut/mut-4-first.txt：36 passed in 16.53s）」。入库的这份是 13:25:13 在第五个提交之后重跑的（「两个文件都已还原：脚本 3ca822c691636ca0」，36 条），第一遍的原件（33 passed in 16.19s）只在 a695af73 里。同一节（README.md:57）对 red.txt 说明了「那一份在 a695af73 的 m34/mut/red.txt 里（这一个文件名重跑就换，旧的一份只在 git 里）」，对这一份没有。H-260 拿它当「对照和坏脚本都是 33 条全过」的出处，文件里现在是 36。
- 建议：README.md:71 补半句「（入库的这份是第五个提交之后重跑的，第一遍的原件在 a695af73 里）」，H-260 的出处改成 a695af73 的那一份。

### 6. mk34.py 里一行注释没跟上（不阻塞）
- 文件和行号：work/p10-product-polish/evidence/m34-k083-2026-12-12/patches/mk34.py:66；对照 README.md:39。
- 证据：:66 还是「在 80aeb909 的那一份上跑 patch-k083.py，得到的就是 ae0bedae 的那一份」，:72 比的是重放结果和现在这一份（CUR）；README.md:39 已改成「得到的就是现在这一份」。
- 建议：注释改成和 :72 一致。

## 实际做的核验

都在 /tmp/r42-review/r43b/ 下做，检出 /tmp/bot-wt/r43-review 里只读。(1) 读提交说明、`git show --stat`，判据脚本、m2 的 SHA256SUMS、patch-k083.py、goto_team 测试、幻觉日志、work/LOG.md、PLAN、KNOWN-ISSUES、RELEASE-NOTES 的 diff，ACCEPTANCE 用 --word-diff 看改动处，m34 README 的 diff 和第 3、4、7 节，patch-r43a.py、verify-r35.sh、build-45.sh 的头注释、mk34.py 的重放和断言。(2) 在克隆 wt（a8f2b8ca）里：`python3 -B mut-r43b.py`（先红 9 条、对照、mA、mB、mB2、mC、mD、mF）、`mut-r43b-2.py`（mI、mL、mR、mS），入库的 mut-k083c.py 拷出去改了输出目录重跑七个变异，每个跑完核对脚本 sha16 3ca822c691636ca0；`verify-r35.sh`；两个测试文件、三个文档守卫、`pytest --collect-only`。(3) 重放：replay/ 里 patch-k083.py 作用在 80aeb909 的那一份上（`cmp` a8f2b8ca）；patch-r43a.py 从 a695af73 的四个文件跑三遍（第一遍 `cmp` 四个文件，后两遍数重复的分支和定义，再跑一遍 goto_team 测试）。(4) mut-5：照入库驱动的替换改出认成功那一条，和没改的、真正的 mA 一起交给 node 求值（mut5-check.py，输出 out/mut5-check.out）。(5) 在检出里：`PYTHONDONTWRITEBYTECODE=1 python3 -B -m pytest -q -p no:cacheprovider` 跑两个守卫、两个测试文件、三个文档守卫和 collect-only；十一个目录 `sha256sum -c`；`git show` 各提交的判据脚本算 sha256；`sha256sum`、`cmp` 核 reviews/ 两个文件和我的原件、任务书；幻觉日志的行数、编号、分类计数、H-257 到 H-262 各栏；`git log -S` 查 PLAN 那一行；`gh pr view 77`（只读）看头提交和正文。(6) 收尾：检出 `git status --porcelain --ignored` 0 行、HEAD a8f2b8ca；克隆 `git status --porcelain` 0 行、判据脚本 sha16 3ca822c691636ca0。
