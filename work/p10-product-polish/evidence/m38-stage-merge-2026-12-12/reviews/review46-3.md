通过；阻塞 0 条、不阻塞 4 条（都是处置之后残留的小处，没有影响判断的）。

复查对象：PR #80 第三个提交 8ddf36e5（0a080610..8ddf36e5，24 个文件，+703/−50）。只核 review46-2 的 C1–C10 和「顺带」那一条的处置、有没有改出新错。实验都在我自己的克隆 /tmp/r45-review/clone（--shared，切到 8ddf36e5，做完 status 0 行）里做；只读检出 /tmp/bot-wt/r46-review 审前审后 `git status --short` 都是 0 行，HEAD 8ddf36e5。

## 一、逐条的处置

| 条 | 处置 | 核对（都跑了命令或对着 diff 读了） |
|---|---|---|
| C1 三个目录点名 | 属实 | `STAGE-REPORT-2026-12-12.md:87` 现在写「另 3 个没有清单：base-eval-2026-12-08、product-audit-2026-12-08 两个清点报告和 m1-permissions-2026-12-08」，:6 的更正说明也改了；`work/LOG.md:3208` 同样改了；`patches/docs-r45c.py:151` 有断言 `NOM == ["base-eval-2026-12-08", "m1-permissions-2026-12-08", "product-audit-2026-12-08"]`。和我数的（48 个带清单，没有的三个）一样 |
| C2 算式 | 属实 | `m37/README.md:10`「40 个文件 = m36 32 + m35 2 + 六个文档 6」；`mk37.py` 里 `if False else 0` 那一行删了（grep 0 处），加了 `assert (len(ALLF), NM36, NM35, NDOC) == (40, 32, 2, 6)`；docs-r45c.py:152 断言 README 里有这一句。mk37.py 只比对：rc=0「这一页和重出来的一样（188 行，71 个文件）」 |
| C3 占位 | 属实 | GUARD:25–30 的 `__SCOPE2__` 换成了句子（16→33 页、2 failed 3 passed、6 页 53 处、复查又补裸名字）；全树 `git grep __SCOPE2__` 只剩叙述里的提到（HALLUCINATION-LOG、LOG、docs-r45c.py）；docs-r45c.py:149 断言测试文件里没有它 |
| C4 ACCEPTANCE 表头 | 属实（有一处残留，见不阻塞 1） | :5 改成「多数行的提交号写在证据列里（AC-3、AC-4、AC-5、AC-7、AC-9 这五行没有写提交号，它们各引自己的证据页）」；五行确实没有提交号 |
| C5 PLAN K-086 行 | 属实 | PLAN.md:123 改成「必须写到——落成的守卫只查写没写到，脚本对原件有回退…的页也要写」；KNOWN-ISSUES K-086 行也补了「第三个提交补上只写文件名的写法」 |
| C6 K-055 的数 | 属实（有一处残留，见不阻塞 2） | PLAN.md:166「第 39 轮在 8996cd52 上…61 行、59 个文件；第 45 轮复查…重数是 70 行、67 个文件——它第一份报告里的 64 行、61 个文件数错了，作废」。我按登记的数法（scripts/ 和 p10 各证据目录、只算脚本 .sh/.py/.mjs 和 bot-reap、带 /home/lingxufeng/bot、连 patches/）重跑：8996cd52 → 61/59，ba8a23b7 → 70/67，8ddf36e5 → 71/68 |
| C7 守卫补裸名字 | 属实 | `BARE = (?<![A-Za-z0-9_./-])([A-Za-z0-9_.-]+\.(?:sh|py|mjs))(?![A-Za-z0-9_./-])`，page_scripts() 取 NAMED 和 BARE 的并集，文件要在这一页的 patches/ 或 scripts/ 下。8ddf36e5 上：`5 passed in 0.21s`；`gaps()` 还是 6 页 53 处、和表逐项相同；`pages_with_scripts` 34 页。多出来的一页是 m9-first-run（scripts/user.sh、gh.mjs、t4-auto-update-off.sh、t5-after-download.sh；读到 bot-demo-047、k017，都写到了）；另外 7 页各多拉进 1 到 3 份脚本（m1 的 cdp.mjs、m15 的 settle-home.sh、m24 的两份 mutate、m3 的 bot-idle.mjs、m35 的 docs-r43e/f/g.py、m36 的 docs-r44a/b/c.py、m37 的 docs-r45a/b/c.py），`undisclosed` 都是 `{}`，没有新的缺项。把第三版的测试原样放到 0a080610 的树上跑：`1 failed, 4 passed in 0.21s`，红在 `{'m37-stage-close-2026-12-12': {'bot-demo-047': ['docs-r45b.py']}}`，和入库的 `tdd/scope3-red-on-0a080610.out` 一样（那份是 0.29s）；改法是把 docs-r45b.py 里 H-292 那一行的「它写死 /tmp/bot-demo-047」改成「它把 /tmp 下叫 bot-demo-047 的目录写死」——那是写进幻觉日志的句子，不是读文件，改文字是对的 |
| C8 mkm30.py | 属实 | README:79 四个文件名都改对了（mk37.py:295 改成 `x[1:]`） |
| C9 三条→四条 | 属实 | README:69「和这一页有关的四条」 |
| C10 行号引用 | 属实 | STAGE-REPORT:85 →「m37 README 第 3 节「绿」那一段」（守卫先红后绿的读数在那一段）；:172 和 HANDOFF:133 →「第 3 节「补不了的六页」的表」；HANDOFF:14 →「第 1 节」、:71 →「「复现」一节」；STAGE-REPORT:193 → `RELEASE-NOTES.md:13`、`:20`——两行都提到 PR #29（我看了） |
| 顺带 T28b.md | 属实 | diff 只删三行：:27 `<<<<<<< HEAD`、:42 `=======`、:43 `>>>>>>> feat/T28b`；HEAD 一侧 28–41 行 14 行原样保留，另一侧本来是空的。全树 `git grep` 行首的 `<<<<<<<`/`>>>>>>>` 只剩 work/archive 里一份历史证据（T-01.f3/full-run.txt） |

其它要核的：
- H-295 到 H-299：五条的「格」和事实对得上——H-295 阶段报告两处 + LOG 一处 + docs-r45c 断言；H-296 死代码删了、mk37.py 和 docs-r45c.py 各有断言；H-297 占位、mkm30、三条都改了；H-298 ACCEPTANCE:5 和 PLAN:123 改了；H-299 PLAN:166 的数和三份文件的按节引用改了。表头：事实记错 72（69 + H-295、H-298、H-299）、工具误用 99（97 + H-296、H-297），我数了 299 行，分类 72/27/93/99/8 和表头相同；版本行加了「复查 review46-2 之后五条」。
- m37 的 3c 节：review46-2.md「86 行，sha256 前 16 位 929c7e07449a7199」——入库的那份和我的 /tmp/r45-review/review46-2.md 逐字节相同；「属实八条，B1、B8、B9 第 2 条部分属实」和我的报告一致；34 页、表没变、红在 m37、改后 5 passed in 0.19s（tdd/scope3-green.out）都对。
- m37 文件表「69 个文件，另有本页和 SHA256SUMS」：目录里 71 个文件，`sha256sum -c --quiet` rc=0；verify-r45.sh 里 48 个带清单的目录 0 个不过。
- verify-r45.sh 我在克隆里跑了一遍：docs-r45b 严跑「已写 6 个文件；已改 24、新加 3、已有 0」、干跑「已有 27」；docs-r45c 严跑「已写 9 个文件；已改 22、新加 2、已有 0」、干跑「已有 24」；六个文档、阶段报告、交接、T28b 回执和提交里的逐字节相同；m37 重出一样（188 行，71 个文件）；守卫 5 passed；k086-regen.sh PASS；48 个清单都过；检出还原干净；VERIFY RESULT: PASS。
- 改动范围：`git diff --name-only 0a080610 8ddf36e5 -- scripts app` 只有那一条测试；其余是六个文档、LEARNINGS 没动、阶段报告、交接、T28b 回执、m37。
- 凭证：对新增行扫了 sk-/ghp_/Bearer/AKIA/私钥/password/api key/配对/二维码/带令牌的地址（://user:pass@、?token=），0 命中（启发式扫描）。

## 二、改出新错的 / 残留的（不阻塞 4 条）

**N1（C4 的残留）ACCEPTANCE.md:5「表里多数行的提交号写在证据列里」还是说满了。** 总表 10 行里，提交号写在证据列的只有 AC-1、AC-6、AC-8、AC-10 四行；AC-2 的提交号（a6e2ed46）在「怎么验（命令）」一列；AC-3、AC-4、AC-5、AC-7、AC-9 没有。4 行不是「多数」。另外 AC-9 的证据列引的是六份文档和表头的守卫，不是证据页，「它们各引自己的证据页」对 AC-9 不准。建议：「四行（AC-1、AC-6、AC-8、AC-10）的提交号写在证据列里，AC-2 的写在命令一列；AC-3、AC-4、AC-5、AC-7、AC-9 没有写提交号，各引自己的证据或文档」。

**N2（C6 的残留）PLAN.md:166 的 70 行、67 个文件没有写是哪个提交上的数。** 那是 ba8a23b7 上的（我重跑确认）；这一行所在的 8ddf36e5 上按同一数法是 71 行、68 个文件（第三个提交自己的 m37/patches 又多了一份带路径的脚本）。K-055 这一行的登记习惯是带提交号（「第 39 轮在 8996cd52 上」），建议补「在 ba8a23b7 上」。

**N3 RELEASE-NOTES.md:4「m37 的 README 里两处错」少算一处。** 3c 节和 LOG:3210 列的是三处：算式（C2）、mkm30.py 的拼错（C8）、「三条」改「四条」（C9）。

**N4 m37 README 3c 节「docs-r45b.py 因此改了一处文字」说少了。** 0a080610..8ddf36e5 里 docs-r45b.py 改了四处：断言 33→34 页并要求 `BARE = re.compile` 在、Q3 里「16 页变成 NPAGES 页」后面加的那句、H-292 那一行的 bot-demo-047 改写、RELEASE-NOTES 那句「都有人管」改「都有守卫管」。为守卫改的只有 H-292 那一处，但文件表 :116 写的是「改了一处文字」。建议改成「改了 H-292 那一行的文字，另外跟着 34 页和更新说明的说法改了三处」。

## 三、核过的 / 没核的 / 顺带看到的

**核过的（都跑了命令）**
- 只读检出审前审后 status 0 行、HEAD 8ddf36e5；克隆切到 0a080610 盖一份测试文件跑红的那一遍后切回 8ddf36e5，status 0 行。
- 守卫 5 passed；34 页；gaps() 6 页 53 处 = 表；用新旧两版守卫的 page_scripts() 对比，找出 BARE 多拉进的那一页和 7 页的 13 份脚本，undisclosed 都是空；0a080610 + 第三版测试 1 failed, 4 passed，红在 m37 的 docs-r45b.py。
- mk37.py 只比对 rc=0；verify-r45.sh 全程 PASS（见上）；m37 71 个文件、sha256sum -c rc=0；review46-2.md 的 sha16、86 行、逐字节相同。
- K-055 三个提交按登记数法重数（61/59、70/67、71/68）。
- 幻觉日志 299 行按类数；STAGE-REPORT、HANDOFF、LOG、ACCEPTANCE、PLAN、KNOWN-ISSUES、RELEASE-NOTES、T28b、GUARD、mk37.py、docs-r45b.py 的 diff 逐行读了；docs-r45c.py 的三处断言看了；RELEASE-NOTES :13、:20 看了。
- scripts/、app/ 的改动名单；新增行的凭证扫描。

**没核的**
- 全量 pytest、model_check、验收清单、演示、20 单元；作者自己在 8ddf36e5 上的整遍没看、没重跑。
- docs-r45c.py 本身只读了断言和 diff 里的几行，没通读 249 行；它的重放是经 verify-r45.sh 跑的，没有单独看它每一步改了什么。
- H-295「自己前面刚数过 47 个带清单的 = 46 个 m 开头的加 product-audit-047」、H-296「那一行是给另一段循环借变量名时临时写的」、H-297「事实段里同一个错改了」这三句是作者的自述，没有文件可对。
- 凭证扫描是启发式的正则，不等于人工通读。

**顺带看到的（不算）**
- BARE 仍然漏掉 `./mk37.py` 这种写法（前面是 `/`，两版正则都不认），也不看子目录下的脚本；现在 34 页的「复现」里没有这种写法。
- work/LOG.md:3210 写复查「48 个带清单的目录 rc=0」——那是第一回合（review46-1）核的，第二回合我没有重跑；这一回经 verify-r45.sh 核了（48 个，0 个不过）。
