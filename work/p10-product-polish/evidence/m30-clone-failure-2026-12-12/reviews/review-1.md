被审的提交 `9cb10cef`（父提交 `c9c39f0e`，PR #73 的合并提交）；检出 `/tmp/bot-wt/r40-review1` 游离在 `9cb10cef`，工作区干净（审前、审后 `git status --porcelain` 都是 0 行）。结论只对这个提交有效。

# PR #74（第 40 轮）只读审查 · 第 1 份

## 结论：**不通过**

阻塞合并 4 条，记录不阻塞 6 条。

**改法本身是对的。** `ac1-walk.sh:43`、`demo-run.sh:113` 那一行 `[ "$rc" = 0 ] || { [ "$CLONE_KIND" = <地址> ] && clone_stderr_safe <文件>; } || clone_failed_note … > <文件>` 在三种情形下各走一支，和注释说的一样：

- clone 成功：第一支为真，后面都不跑，文件不动。
- clone 失败、地址可以写、报错安全：中间那支为真，git 的报错留着。
- clone 失败、地址不进输出；或者报错不安全、读不到报错文件：中间那支为假，换成一句。

两份脚本和它们 source 的 `ac1-lib.sh`、`verdict.sh`、`wait-window.sh`、`engine-pids.sh` 都只有 `set -u`，没有 `set -e`、没有 ERR trap（grep 过）。就算有 `set -e`，`||` 链里也只有最后一条会触发，那一条只是往文件里写一句。用真 git 2.43.0 对着两份脚本里原样的那两行跑（第三节有表）：K-085 说的那一种（301、302 到带令牌的地址之后失败）令牌不进输出；仓库不存在、口令不对的报错照收；成功路径没动。

**阻塞的 4 条都是文档、脚本里和事实对不上的话**（3 条在改动的行里，1 条是改动的行没带上同一份文件里的旧行），各是一两句话的事。

下面 m30 指 `work/p10-product-polish/evidence/m30-clone-failure-2026-12-12/`。探针在 `/tmp/r40-review1/probe/`，拷贝在 `/tmp/r40-review1/copy/r40`（`git clone --shared`，9cb10cef，跑完 `git status --porcelain` 0 行）。没动被审的检出，没动作者的 `/tmp/r39-run`（只读），没有留下进程；探针里的令牌都是假的（`FAKE.userinfo.token.R40REVIEW`、`FAKE.path.token.R40REVIEW`）。

## 一、阻塞合并（4 条）

1. **「新加的 9 条对着没改的代码全红」和 red-20.txt 对不上。** `work/LOG.md:3064`「新加的 9 条对着没改的代码全红（red-20.txt：库函数不存在、两份脚本不问）」；m30 `README.md:5`「新加的 9 条对着没改的代码 9 failed, 33 passed…」、`README.md:58`「red-20.txt（K-085 的 9 条对着没改的代码）」；提交说明「先红后绿」那一条「新加的 9 条对着没改的代码 9 failed」。
   - 证据：入库的 `tdd/red-20.txt` 自己列着 9 个失败（5 个 FAILED、4 个 SUBFAILED）。其中 `CloneKindLib::test_the_three_scripts_take_the_name_from_the_library_and_keep_no_copy_of_their_own` 是原来 29 条里改过的那一条（`:218` 多了一句要认 `clone_stderr_safe`），不是新加的。
   - 新加的 9 条里红的是 6 条：`CloneFailureOutput` 的 redirected、username_or_fragment 两条，`test_an_ordinary_failure_is_still_kept` 的两个 subtest，`test_the_walk_and_the_demo_ask…` 的两个 subtest，`WalkRedirectLeak`、`DemoRedirectLeak` 的 `token_stays_out`——按失败数计 8。
   - 另外 3 条对着没改的代码是绿的：`test_it_fails_closed_when_the_report_cannot_be_read`、`WalkRedirectLeak` 和 `DemoRedirectLeak` 的 `test_when_the_report_carries_no_secret_it_is_still_kept`。
   - 在拷贝里把四个代码文件退回 `c9c39f0e` 重跑（`probe/red-repro.txt`）：失败的 9 个名字和入库的 red-20.txt 相同，`9 failed, 33 passed, 3 subtests passed in 2.40s`。「9」是整个文件的失败数，碰巧等于新加的条数。
   - 改法：照实写——新加的 9 条里 6 条红（按失败数计 8），改过的那 1 条旧测试也红；另 3 条钉的是原来的行为，对着没改的代码本来就是绿的。提交说明改不了就在 PR 正文里更正。

2. **ACCEPTANCE 说 `clone_source_test.py` 多的 9 条「在三个文档守卫里跑过（37 passed）」，它们不在那 37 条里。** `docs/product/ACCEPTANCE.md:104`：「第 40 轮又多 1 条（PLAN 和更新说明真的被查，K-084），和 `clone_source_test.py` 多的 9 条一起在三个文档守卫里跑过（37 passed，…`tdd/guard-21.txt`）」。
   - 证据：三个文档守卫是 `product_docs_tables_test.py`、`evidence_checksums_test.py`、`newcomer_docs_test.py`，这个提交里收集到 16 + 5 + 16 = 37 条，拷贝里跑 `37 passed in 2.45s`。`clone_source_test.py` 38 条是另一个文件，那 9 条是在 `tdd/green-20.txt` 那一遍里跑的（38 passed, 7 subtests）。m30 自己写的是「clone 失败那 9 条、文档守卫的 37 条」（`README.md:67`）。
   - 同一句末尾「这些之后在 `ed3b560e` 上跟着全量整遍跑过」说的是第 39 轮多的 2 条；第 40 轮多的 10 条插在它前面，读起来像它们也整遍跑过——还没有。
   - 改法：那 1 条引 guard-21.txt（37 passed），9 条引 green-20.txt（38 passed, 7 subtests）；全量那半句只挂第 39 轮的 2 条。

3. **PLAN 里 K-084 现在一行开着、一行勾了。** `work/p10-product-polish/PLAN.md:123`（新加）「- [x] K-084（…第 40 轮钉住，PR #74）」；同一份文件的 `:115`（这一个提交没动）还是「- [ ] K-084（第 38 轮第六次复核之后记，没修）：…以后要钉：在那条范围测试里给这两个路径塞一张坏表，断言 problems() 报出来」。
   - 证据：`grep -nE '^- \[.\] K-08[345]' work/p10-product-polish/PLAN.md` → 114、115、121、122、123；`git diff c9c39f0e 9cb10cef -- work/p10-product-polish/PLAN.md` 里没有 `:115` 那一行，`docs-r40a.py` 里也没有碰它（「第六次复核之后记」0 处）。K-085 没有单独的旧行，K-083 的两行（`:114`、`:121`）都没勾，都不矛盾。
   - 改法：`:115` 勾上或者删掉，`docs-r40a.py`（下一笔的脚本）里加一句自查：同一个 K 号不许一行开着、一行勾着。

4. **`ac1-lib.sh` 的报错话没跟上新的判断。** `work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-lib.sh:47`：判断加了 `declare -F clone_stderr_safe`，报错还是「或者里面没有 clone_kind / clone_failed_note 函数」。
   - 证据：把 `HIVEBOT_REPO` 指到只带 `c9c39f0e` 那份 `clone-source.sh`（有 `clone_kind`、`clone_failed_note` 两个函数）的目录，source 这一份 `ac1-lib.sh`：以 2 退出，打的是「ac1-lib.sh：取不到 scripts/lib/clone-source.sh，或者里面没有 clone_kind / clone_failed_note 函数…」（`probe/libprobe3.sh`）。这时两个函数都在，缺的是第三个。指到这次的库就过了这道判断（走到 `:53` 才因为探针没给 APPIMAGE 停下，三个函数都 `declare -F` 得到）。
   - 改法：报错里补上 `clone_stderr_safe`。m30 `README.md:21`、更新说明写的「三个函数都要认」对的是判断，没错。

## 二、记录不阻塞（6 条）

1. **规则只看地址的样子：令牌不是地址的一部分时收不住（造出来的情形）。** `scripts/lib/clone-source.sh:40` 的正则只认 `://…@`、`://…?`、`://…#`。造法：原地址不带令牌，服务器 302 到路径段里带假令牌的地址，目标回 403、正文写「invalid token <令牌>」。git 的报错是 `remote: invalid token FAKE.path.token.R40REVIEW` 加 `fatal: unable to access 'http://127.0.0.1:<口>/redir-pecho.git/': The requested URL returned error: 403`，没有 `@ ? #`，`clone_stderr_safe` 说安全。走查把这两行留在 `steps/00-clone.txt`；演示的 `bad` 那一行（`demo-run.sh:116`，取文件末两行）把它打进日志。证据：`probe/git-out/redir-path-echo/`。要服务器自己在正文里回显令牌才会出；KNOWN-ISSUES 的 K-085 留档（`:104`）和 `clone-source.sh:23` 只写了路径段那一种，没写这一种。建议在 K-085 留档里补一句，或者另记一条。

2. **误伤：报错里只要有一处 `://…@`、`?`、`#`，整段就换成一句，哪怕没有令牌。**
   - 原地址不带令牌，302 到不带令牌的别的地址、底地址换不过去：git 打「fatal: unable to update url base from redirection: asked for: http://…/info/refs?service=git-upload-pack / redirect: http://…/other-place」，一个令牌都没有，可「asked for」那一行里的 `?service=` 就够判成不安全（`redir-base-plain`）。所以 git 的「unable to update url base from redirection」这一类报错现在一律不收。
   - 302 到用户名口令在地址里的地址、底地址换不过去：git 自己已经把用户名口令去掉了（「redirect: http://…/adv-userinfo」），照样被换掉（`redir-userinfo-base`）。
   - 仓库不存在、服务器的正文里带一个带 `#` 的帮助地址（`remote: see http://127.0.0.1/help#a=1`）：「not found」那一句也没了（`err-with-help-url`）。
   - 证据：`probe/git-out/<情形>/`。只影响 clone 失败时那一句排错的话，地址本身（`CLONE_KIND`）照写，所以不阻塞。

3. **「路径段里带令牌的地址看不出来，没有防护」这句话对；补三处实测（git 2.43.0）。**
   - 失败的两种（目标 404、目标 500）：git 的报错写的是原地址（`fatal: repository 'http://…/redir-p404.git/' not found`），重定向后的地址没出现在报错里，不漏（`redir-path-404`、`redir-path-500`）。
   - 失败在底地址换不过去那一种：重定向后的地址确实出现在报错里（「redirect: http://…/t/FAKE.path.token.R40REVIEW/advert」），正则本身认不出这个令牌，是同一份报错另一行的 `?service=` 让整段被换掉——不漏靠的是另一行，不是认出了令牌（`redir-path-base`）。
   - 成功那一种：git 打「warning: redirecting to http://…/t/FAKE.path.token.R40REVIEW/repo.git/」，这一行留在 `steps/00-clone.txt` 里（落盘），走查和演示都不把它打进日志，演示打的是「clone 好了（…提交 …）」（`redir-path-ok`）。这和 `clone_kind` 一贯的口径一致（地址原样写，路径段里的令牌本来就挡不住），不算这一笔的回归；记下来是因为以前没人实测过成功时 git 会把重定向后的地址打出来。

4. **K-084「钉住真正查表的那一条用的就是这一份范围」只查源代码里有没有这个字样。** `scripts/tests/product_docs_tables_test.py:176` 是 `assertIn("problems_in_scope()", inspect.getsource(…))`。作者的两个变异（只查 docs/product；`problems()` 对这两个文件不读表）在拷贝里重跑都红，这条没问题。可真正查表的那一条留着这个字样、不拿它的结果去判，守卫不响：把 `:152` 改成 `found = problems_in_scope()[:0]`，两条都过；给它加 `@unittest.skip`，守卫照样过（`probe/mut-extra.sh`：基线 2 passed；变异 3：2 passed；变异 4：1 passed, 1 skipped）。要钉得更死，可以在守卫里塞了坏表之后直接调那一条、断言它抛 AssertionError。

5. **「不再只是推的」说得偏大一点。** m30 `README.md:25`「所以『服务器重定向到带令牌的地址』在测试里是真的 git 报错，不再只是推的」。测试用的 `k079/http-redirect/stderr.txt` 是近亲那一种：K-079 那次原地址自己就带着查询串里的令牌，「asked for」那一行也带令牌；K-085 说的那一种（原地址不带令牌）作者没有用真 git 造过，测试是把这份报错配在一个不带令牌的地址上喂进去的。测试文件自己的说明是准的（`clone_source_test.py:553`）。我补造了：原地址不带令牌，301 和 302 到查询串里带令牌的地址，git 的报错是同样两行、令牌只在「redirect:」那一行（`redir-query-301`、`redir-query-302`），两份脚本都把它换掉。结论不变；README 那一句改成「报错文本是真的 git 报错；原地址不带令牌的那一种没有另外造」更准。

6. **`clone_stderr_safe` 在 grep 自己出错时返回 0。** `clone-source.sh:39–40`：`[ -r ] || return 1` 管住了文件不存在（实测 UNSAFE）；可 `-r` 为真、grep 自己出错时（比如传进来的是目录：`grep: …: Is a directory`，退出码 2），`!` 把它翻成 0，说安全（实测 SAFE；`probe/libprobe.sh`）。现在走不到：传进来的永远是刚由重定向写出来的普通文件。要收口就写成 `grep -qE …; [ $? -eq 1 ]`。

## 三、核过没问题的

- **范围**：31 个文件——`scripts/` 4 个（`lib/clone-source.sh`、`demo/demo-run.sh`、`tests/clone_source_test.py`、`tests/product_docs_tables_test.py`），文档 6 个（`docs/product` 3 个、`docs-public/RELEASE-NOTES.md`、`work/LOG.md`、`work/p10-product-polish/PLAN.md`），证据 21 个（m1 3、m29 3、m30 15）。`app/`、根 README、教程、`accept.sh` 在这个提交里改动 0 个文件。
- **真 git 的表**（`probe/probe-git.py`，输出在 `probe/git-out/<情形>/`：`stderr.txt` 是直接 `git clone` 的原样报错；`lines-walk.txt`、`lines-demo.txt` 是两份脚本里原样的那几行跑完之后，文件里和日志里的话；`lines-used.txt` 是跑的时候从两份脚本里取出来的行）。服务器只听 127.0.0.1，每条 git 都在隔离的 HOME 里跑。

| 情形（原地址都不带令牌，除非写明） | rc | `clone_stderr_safe` | 那一行 | git 的报错里有没有令牌 |
|---|---|---|---|---|
| 成功 | 0 | — | 不动 | 无 |
| 仓库不存在（404） | 128 | 安全 | 照收 | 无 |
| 口令不对（地址里不带用户名口令，服务器要认证） | 128 | 安全 | 照收（`could not read Username …`） | 无 |
| 口令不对，用户名口令在地址里 | 128 | — | 换成一句（`clone_kind` 那一支，和以前一样） | 无，git 自己去掉 |
| 302 到查询串里带令牌的地址，之后失败 | 128 | 不安全 | 换成一句 | 有 |
| 301，同上 | 128 | 不安全 | 换成一句 | 有 |
| 302 到用户名口令在地址里的地址；目标 404、500，或口令不对 | 128 | 安全 | 照收 | 无（git 去掉了用户名口令，报错写的是原地址） |
| 302 到路径段里带令牌的地址；目标 404、500 | 128 | 安全 | 照收 | 无（报错写的是原地址） |
| 同上，200 但底地址换不过去 | 128 | 不安全 | 换成一句 | 有 |
| 同上，目标 403、正文回显令牌 | 128 | 安全 | 照收 | 有（不阻塞 1） |
| 同上，成功 | 0 | — | 不动 | 有（`warning: redirecting to …`，不阻塞 3） |
| 仓库不存在，正文里带一个带 `#` 的帮助地址 | 128 | 不安全 | 换成一句 | 无（不阻塞 2） |
| 302 到不带令牌的地址，底地址换不过去 | 128 | 不安全 | 换成一句 | 无（不阻塞 2） |
| 302 到用户名口令在地址里的地址，底地址换不过去 | 128 | 不安全 | 换成一句 | 无（不阻塞 2） |

- **清单和演示的成功路径**：`accept.sh` 没动；成功时第一支短路。真跑两份脚本那几行（成功那一种）：走查 `rc=0`、`steps/00-clone.txt` 还是「Cloning into 'Hivebot'...」；演示打「clone 好了（0 秒；提交 0403fef）」，文件里是短号（`probe/git-out/ok/`）。`ac1-lib.sh:47` 多要一个函数，同一个提交里有。
- **测试真的在跑那两行**：`WalkRedirectLeak`（`clone_source_test.py:597`）、`DemoRedirectLeak`（`:620`）跑测试的时候才从两份脚本里把 clone 那几行取出来（走查 `:38–45`，演示 `:106–116`），接在真的 `ac1-lib.sh` 后面跑，`user` 换成「第一次失败、把给的那份报错打到标准错误」。对着旧代码这两类都红。另有两处是字符串断言：`:594`（两份脚本里 `clone_stderr_safe` 各出现 1 次）、`:218`（`ac1-lib.sh` 里有 `declare -F clone_stderr_safe`）。
- **先红后绿的尾行和代码对得上**（条数的说法见阻塞 1）：拷贝里 `38 passed, 7 subtests passed in 2.52s`；三个文档守卫 `37 passed in 2.45s`；README 复现命令那四个文件一起 `75 passed, 7 subtests passed`。
- **K-084 的两个变异**：`mut-20.sh` 在拷贝里重跑——基线 1 passed、变异 1 failed、变异 2 failed、还原 1 passed，退出码 0（`probe/mut-out`），和 `tdd/mut-20.txt` 相同。新加的守卫自己没有恒真的断言：两个变异都让它红。
- **m30 的 README**：文件表和目录对得上（tdd/ 4 个、patches/ 7 个、reviews/ 2 个，加 README、SHA256SUMS 共 15 个）。`tdd/` 四份的尾行是 `9 failed, 33 passed, 3 subtests passed in 2.53s`、`38 passed, 7 subtests passed in 2.36s`、四行变异、`37 passed in 1.80s`，README 引的数都一样。`SHA256SUMS` 列 14 个、目录里也是 14 个，`sha256sum -c` 全 OK、rc=0。
- **`mk30.py` 不带 `--write`**：它从作者的 `/tmp/r39-run/` 取输入，作者已经在写收尾那一笔了（`docs-r40b.py`、`postmerge40/` 是这个提交之后才有的），现在直接干跑会报「新加 3 个」并以 1 退出——不是这一笔的问题。把 RUN 指到一份暂存（暂存里的 11 份和提交里的逐字节相同，`cmp` 过）：「这一页和重出来的一样（75 行，15 个文件）」（`probe/mk30-stage/`）。`mk29.py` 直接干跑：「这一页和重出来的一样（54 行，10 个文件）」。
- **`docs-r40a.py`**：拷贝里六个文档 `git checkout c9c39f0e -- …` 之后带 `--strict-first --write`：已改 9、新加 4、已有 0，脚本自查「主表 224 行，分类加起来 224」，六个文档和提交里的逐字节相同（`git diff --quiet HEAD`）；再干跑：已改 0、新加 0、已有 17（`probe/docs-replay-1.txt`）。
- **数**：`python3 -m pytest --collect-only -q scripts/tests | tail -n 1` → `469 tests collected`；`clone_source_test.py` 38、`product_docs_tables_test.py` 16、`evidence_checksums_test.py` 5、`newcomer_docs_test.py` 16；459 + 10 = 469；ACCEPTANCE 那一行点名的 22 个文件的条数都和收集到的一样。「469 条全过」按这一格的惯例写的是收集到的条数（第 39 轮的 459 也是先写、后跑的全量），全量的结果等收尾那一笔。
- **幻觉日志**：主表 224 行、H-01 到 H-224 连续不重复；分类 35、27、77、78、7 合计 224，逐类和主表相同；H-224 在 `:252`，判据写错；版本行末尾多了「写第 40 轮的变异驱动时一条」。
- **KNOWN-ISSUES**：K-084、K-085 各只剩一行，都在第三节（`:103`、`:104`），第一节里没有；抬头的「第 40 轮修掉 K-085、钉住 K-084，两条挪到第三节留档」对。K-085 留档里「先红后绿用的报错是 K-079 留下的原样输出」「路径段里带令牌的地址看不出来，没有防护」都和实情一致。
- **第 39 轮的尾**：`c9c39f0e` 的提交时间 2026-12-12 17:28:01 +0800（04:28:01），树和 `3f4d5fab` 相同（都是 `b5928d41`）。`reviews/recheck-2.md` 写的是通过、阻塞 0 条、不阻塞 1 条（自查只核文件名、不核目录），m29 的 README `:54` 和 `work/LOG.md:3062` 说的和它一致。主工作区只读看过：头 `1f3f874c`、暂存 10 个文件，和 PLAN `:120` 写的一样。`patches/msg-r40a.txt` 和提交说明相同（只差末尾一个空行）。
- **SHA256SUMS**：41 个带 SHA256SUMS 的证据目录 `sha256sum -c` 都是 rc=0；m1、m29、m30 是这一笔改过的，都列全（21 = 21、11 = 11、14 = 14）。
- **凭证**：这一个提交新加的行里，像令牌的串（`gh?_…`、`sk-…`、`AKIA…`、`eyJ…`、`用户:口令@主机`、`?token=`）0 处命中。
- **「读不到报错文件也不收」**：和代码一致（`clone-source.sh:39`，实测 UNSAFE）；grep 自己出错那一种见不阻塞 6。

## 四、没核的

- 全量、入库的清单、演示、20 单元：按规矩没跑。
- 只用了 git 2.43.0 和本机 HTTP（smart 协议）。没试：别的 git 版本、HTTPS、SSH 的地址、dumb HTTP 协议下的重定向、submodule。
- 「结论文件的修改时间是 04:28」：`/tmp/r39-review3/recheck-2.md` 已经不在，没法核。
- H-224 说出过错的那一版驱动：原件不在了，入库的是改好的那一版；只核了现在的 `mut-20.sh` 和 H-224、`work/LOG.md:3068` 的描述对得上（取第一个参数；改完之后 `grep -q` 确认，找不到就退出 1）。
- PR #73 的正文（「合并后的核对…记在 PR 正文里」）；GitHub 上 PR #74 的评论和评审记录。
