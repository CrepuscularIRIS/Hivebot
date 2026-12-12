通过——阻塞 0 条、不阻塞 3 条。上次 5 条的处置都到位了：来源清单的核对换成拿目录对清单，我自己做的四种变异都拦住；H-242 改成第六个提交；gate-test.sh 照原样再跑不再碰入库的那一份，六条路的结果和入库的相同；PR 正文那两条补了、空行去了；LOG、gate-test.sh 第 2 行、H-249 到 H-253、分类计数都对。verify-r42.sh 在 a9c0ee39 的干净克隆上 PASS（十二步）。不阻塞的 3 条都是说法或边角：新写的「在哪个检出里跑的当时没有记下来」不准（驱动脚本里记着）；gate-test.sh 两处小毛病；入库的 src-check.txt 过不过期没有断言。

约定：M32 = work/p10-product-polish/evidence/m32-post-merge-75-2026-12-12；我的克隆是 /tmp/r42-review/copy5（git clone --shared，a9c0ee39，跑前跑后都干净）；我的输出都在 /tmp/r42-review/rb-out3/ 下。没有跑全量和验收清单。

## 阻塞

无。

## 不阻塞

1. **PR 正文、work/LOG.md、H-252 新写的「在哪个检出里跑的当时没有记下来」不准：那两遍的驱动脚本里记着。** d4dee199 那遍是 run-b1b.sh 第 10 到 12 行：git worktree add -q --detach /tmp/bot-wt/r42p "$B1" → cd /tmp/bot-wt/r42p && echo "dirty=$(git status --porcelain | wc -l)" → bash …/verify-r41.sh . /tmp/r42-run/verify-m31-b1。0f8bbc7d 那遍是 run-b2.sh 第 7 到 8 行：在同一个 /tmp/bot-wt/r42p 里 git fetch、git checkout --detach origin/p10-r42-log、打 dirty 计数 → bash …/verify-r42.sh . /tmp/r42-run/verify-b2。没留下的只是驱动自己的 stdout（dirty 计数、verify rc）；两个脚本和它们引的输出目录一样都在 /tmp/r42-run（不在库里）。照实写应该是「在游离检出 /tmp/bot-wt/r42p 里跑的（驱动脚本第几行）；当时打印的 dirty 计数没留文件」。
   - sed -n '8,12p' /tmp/r42-run/run-b1b.sh；sed -n '5,8p' /tmp/r42-run/run-b2.sh（上面两段就是它们的输出）
   - grep -a 'dirty=' /tmp/r42-run/verify-m31-b1.out /tmp/r42-run/verify-b2.out → 没有输出（那两个文件只有核对脚本自己的输出）
   - 出处：PR 正文第 27、32 行；work/LOG.md「处置（第八个提交）」第 (4) 条「在哪个检出里跑的当时没有记下来——照实写」；H-252 的后果一栏「写明输出文件在哪、检出没有记下来」
   - 同两条里其余的说法是对的：输出目录在 verify-m31-b1/、verify-b2/，时刻 08:01:54（最早的一个文件 docs-r41a-strict.out；提交 08:01:48）、08:10:13（提交 08:10:05）。

2. **gate-test.sh 两处小毛病（不影响这一次的结果）。**
   - 第 39 行等的是 run.log 里的 go，可那一段把核对脚本的输出都重定向到 verify-precommit.out，go 在那里：grep -c '^go$' run-new-sigterm.log → 0，verify-precommit.out → 1。所以六条信号路每条都空等满 10 秒才发信号（我跑了一遍 63 秒）；信号发出时桩还在 sleep 60 里，结果不受影响。
   - 「只清自己这一次建出来的」是按「比跑之前多出来的」算的（第 44 到 45 行 comm -13 before after）。别的会话的 verify-tmp.* 恰好在这 63 秒里新出来一个，会被算成自己的、被第 52 行删掉。起跑前就在的不会动。

3. **入库的 src-check.txt 过没过期，没有断言。** mk32.py 第 318 行只查 src-check.txt 的第 2 到 4 行；build-42.sh 第 47 行拿 mk32.py 的 sha256 前 16 位去对 src-check.txt，对上了多打一行 echo，对不上也不停。mk32.py 以后改了而 src-check.txt 没有重新冻结的话，README 第 6 节旁边带的还是旧那一份量出来的结果。现在两者一致（都是 6fa39491d2c093ae）。
   - grep -nE 'assert .*(SC|GR|GL\[)' M32/patches/mk32.py → 第 313、316、318 行，没有一行看第 1 行里的 sha16
   - sed -n '47p' M32/patches/build-42.sh → … && echo "入库的 src-check.txt 量的就是入库的这一份 mk32.py"

## 核过的

1. **来源清单的核对（第 1 条）。**
   - 新写法：mk32.py 第 347 到 351 行，want 从来源清单来，have 是 os.listdir(D + "patches")；目录里有、清单里没有 → 断言（干跑、--write 都查）；干跑时清单里有、目录里没有 → 断言。第七个提交那道自己比自己的断言删了。
   - 照原样跑入库的 src-check.sh：bash M32/patches/src-check.sh /tmp/r42-review/copy5 → rc=0；没改过的干跑 rc=0（186 行，66 个文件）；改坏的（拿掉 docs-r42b.py 那一行）rc=1，AssertionError: ('m32 的 patches/ 目录里有、来源清单里没有的文件…', ['docs-r42b.py'…；结论：拦住了。只写了 /tmp/r42-run/src-check-run/，/tmp/r42-run/src-check/out.txt 没动。
   - 我自己的四种变异（copy5 的一次性 worktree，已删）：
     - 拿掉另一行（msg-r42a.txt、msg-r42a0.txt 所在的那一行）→ rc=1，断言信息 ['msg-r42a.txt', 'msg-r42a0.txt']
     - 同一个改坏的副本带 --write → rc=1，README 没被重写
     - patches/ 里多放一个 zz-extra.txt → rc=1，['zz-extra.txt']
     - 把 patches/msg-r42e.txt 挪走再干跑 → rc=1，('来源清单里有、m32 的 patches/ 目录里没有的文件', ['msg-r42e.txt'])
   - 入库脚本每跑一遍都重做：build-42.sh 第 45 行跑 src-check.sh，不过就 exit 1。作者的 /tmp/r42-run/build-42.out（10:59:44）第 14 行「src-check：拦住了（…」。

2. **H-242、H-249（第 2 条）。** H-242 现在写「第六个提交（2c286ca7）改 mk32.py 的来源清单时把这三行替换掉了」；H-249 记的就是这件事（「复查者：看三个提交里来源清单的那一行」），和我上次查到的一样。

3. **gate-test.sh（第 3 条）。**
   - 照原样跑（一行没改）：bash M32/patches/gate-test.sh /tmp/r42-review/copy5 2c286ca7 → rc=0，63 秒，最后一行「和入库的那一份（gate-test/gate-test.txt）规范化后相同」；我自己再比一遍 old / new 十二行，和入库的相同。
   - 十二行的结果：改前五条不过的路都「worktree 留下（1 → 2）；目录 1」；改后 early-exit、missing、SIGTERM、SIGINT 四条都「回到 1；目录 0」，只有 SIGKILL「留下（1 → 2）」；rc 是 1、1、143、130、137；暂存的树十二次前后都相同。SIGINT 那一路是发出去就停了（rc=130），没有等满 60 秒。
   - 跑前跑后 /tmp/r42-run/gate-test/ 里 gate-test.txt 的 sha256 前 16 位都是 3b5629eb36400292、gate-test-rerun.txt 都是 753e7fa702e1317e（和库里的一样），目录里项数 20 没变；/tmp/bot-wt 下 verify-tmp.*、gate-tmp.* 都是 0 个。它只写了 /tmp/r42-run/gate-test-run/。
   - 第 2 行现在是「跑到一半被 SIGTERM、SIGINT（Ctrl-C）、SIGKILL（三种信号都按进程组杀）」。
   - README 第 6 节的表就是入库的 gate-test.txt，读法那一段和表对得上；gate-test-rerun.txt（10:51:58 跑的）最后一行是「规范化后相同」。

4. **PR 正文（第 4 条）。** gh pr view 76 --repo CrepuscularIRIS/Hivebot --json body -q .body → 11712 字节 67 行，头 a9c0ee39，updatedAt 2026-12-12T16:02:49Z。
   - d4dee199（第 27 行）、0f8bbc7d（第 32 行）两条现在写了：这一遍的输出在哪个目录、什么时候写的、提交之后几秒；守卫和 sha256sum -c 是入库脚本在施工工作区里跑的。时刻和提交时刻我对过（见「不阻塞」第 1 条）；「没有记下来」那句不准（同上）。空行去掉了（第 26 到 34 行之间只有标题下面那个空行）。
   - a9c0ee39 那一条（第 34 行）：gate-test 规范化后相同、src-check 拦住了、verify 十二步 186 行 66 个文件、八个目录 rc=0——前三样和八个目录我在自己的克隆上重跑一样；「37 passed 在施工工作区、11:00 前后」是作者的 guard.txt（10:59:40）；提交前那一遍是作者的 build-42.out 第 117 行「提交前核对：PASS」、verify-precommit.out 十二步。
   - 只读审查一节：recheck42-2 通过、0 条阻塞、5 条不阻塞；__R4__ 留着。

5. **小处四条（第 5 条）。**
   - work/LOG.md「处置（第七个提交）」(5) 改成「加 trap EXIT（除了 SIGKILL——…H-251）」；「处置（第八个提交）」的 (1) 到 (5) 和 H-253 都和事实对得上（H-253 那件事我没有重演，只对了提交历史：aaaacc1e 之后只有 a9c0ee39 一个提交）。「第二次复查」一段写我的结论原件修改时间是 10:41:40，stat 一样。
   - H-250 到 H-252 说的事实和我上次的第 3、5、4 条一样；H-251 里「沙盒里 kill -9，rc=137，worktree 条数 1 → 2」是我上次的原话。H-246 补了「SIGKILL 除外，H-251」。
   - 幻觉日志：主表 253 行，编号没有重复；事实记错 54、判据写错 83、工具误用 81、结论下早了 27、误操作 8，加起来 253；第 1 节计数表一样；版本行加了「第七个提交的复查之后六条」。
   - PLAN 第 129 行：「第二次复查（review-r42b，在 aaaacc1e 上）通过，阻塞 0 条、不阻塞 5 条，第八个提交处置；第八个提交的复查结果记在 PR #76 正文里」。

6. **入库的核对脚本。** 在 copy5 上：bash M32/patches/verify-r42.sh /tmp/r42-review/copy5 /tmp/r42-review/rb-out3/d1 → 十二步都是 rc=0，「五个文档和提交里的逐字节相同」，「mk32 重出：rc=0；这一页和重出来的一样（186 行，66 个文件）」，「检出还原干净」，VERIFY RESULT: PASS，rc=0。三个文档守卫 37 passed in 2.18s；m1、m26 到 m32 八个目录 sha256sum -c 都是 rc=0。

7. **入库的复查结论。** m32 的 reviews/recheck42-2.md、recheck42-2-prompt.md 和 /tmp/r39-run/keep/ 下的、和原件（/tmp/r42-review/recheck-2.md、/tmp/r42-run/recheck42-2-prompt.md）逐字节相同。

没核的：
- 作者提交之后那一遍 verify 和「在那个干净检出上重跑 gate-test.sh、src-check.sh」没留输出（/tmp/r42-run 里没找着）；我自己在克隆上重跑的三样结果一样。
- H-253 的第一版（后台 shell 忽略 SIGINT、跑满 60 秒）没有重演，只看了现在的写法和这一遍 SIGINT 那一路的结果。
- f299eb47 那一遍 verify 还是重跑不了（运行目录变了）；全量和验收清单没有重跑。
