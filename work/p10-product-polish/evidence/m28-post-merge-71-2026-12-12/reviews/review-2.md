# PR #72（p10-r39-close）只读审查 · 第 2 份（只审 8996cd52..4dd590b5）

审的是 `/tmp/bot-wt/r39-review2`（游离在 `4dd590b5`；审前审后 `git status --porcelain` 都是 0 行、`git diff --cached` 0 个文件）。只审这一个提交，外加「第一次复核核过没问题的有没有被弄坏」。动手的实验都在拷贝 `/tmp/r39-review2/wt` 里做；产物在 `/tmp/r39-review2/`。时间都是这台机器的本地时间（EST）。没有打开 `app/ui/.env`，没有跑全量、清单、20 单元、演示，没有起 DS-Bot，没有用 sudo / pkill。

一个要说在前面的细节：拷贝是 `cp -a` 出来的，`.git` 是指向原检出那一份工作区元数据的文件，索引是共用的。所以我在拷贝里另用一个索引文件（`GIT_INDEX_FILE=/tmp/r39-review2/wt.index`），拷贝里所有的 `git checkout` 都没有碰原检出的索引。

## 结论：**不通过**

必改 3 条，不阻塞 5 条。

- 第一次复核的两条必改都改干净了：m28 的 README 里三个文件名现在都对、`mk28.py` 不带 `--write` 能逐字节重出；幻觉日志版本行改成「2026-12-12 凌晨」，主表、分类表、版本行的枚举都是 219。两条新守卫对着它们要拦的错都红（第一次复核的 G3、G4 现在变红；日期那条在 8996cd52 的文档上 1 failed）。
- 第一次复核核过没问题的没有被弄坏：改动范围还是只有文档、证据和一个测试文件；三个文档脚本从四个旧状态起跑八个文件逐字节相同；三个证据目录的清单都过；没有真令牌。
- 不通过的原因是这一笔**自己新写的三处话**和仓库里的事实对不上：① 说「没测的」四处统一了、「都处置了」，可 KNOWN-ISSUES 的 K-079 行没动；② K-055 新加的那句「按同一条命令…313 行、195 个文件」，同一条命令数不出 313；③ K-085 把两种在现在的脚本里到不了 git 的情形写成了「没有防护」。三处都是一句话的事，改掉之前不该合并。
- 另有五条不阻塞：新加的两条守卫和 `mk28.py` 的自查都比它们被概括的松（探针见第三节）。

---

## 一、必改

### 必改 1 · 「没测的」没有统一全，PLAN、work/LOG.md、更新说明、提交说明却写着统一了、都处置了

- **文件:行号**：
  - 写着统一的：`work/p10-product-polish/PLAN.md:110`、`work/LOG.md:3032`、`work/LOG.md:3040`、`docs-public/RELEASE-NOTES.md:9`、提交说明（`patches/msg-r39c.txt:6`）、PR 正文第 27 行。
  - 没改的：`docs/product/KNOWN-ISSUES.md:104`（K-079 行第三格的末尾）、`docs-public/RELEASE-NOTES.md:9`。
- **原文**：
  - PLAN:110、LOG:3032：「没测的（第一次复核之后四处写成一样的）：SSH 的地址；真 HTTPS 上认查询串令牌的网关；git 2.43.0 以外的版本；submodule；另有想到但没测、记成 K-085 的四种（…）。」
  - LOG:3040：「两处带上范围、四处「没测的」统一，想到而没测的四种记成 K-085」
  - RELEASE-NOTES:9：「…第一次复核指出的都处置了，处置之后的那一笔还没有请复核。」
  - KNOWN-ISSUES:104（这一笔没动）：「…判据脚本现在的处理（这几种地址失败时不收 git 的报错）是对的。没测的：SSH 的地址、git 2.43.0 以外的版本 |」
- **问题**：第一次复核的不阻塞 3 点了五处清单（README:70、LOG:3032、PLAN:110、KNOWN-ISSUES:103、RELEASE-NOTES:9），建议里专门写着「至少把「真 HTTPS 上认查询串令牌的网关」补进 PLAN 和 KNOWN-ISSUES」（`reviews/review-1.md:73`）。这一笔把 PLAN、work/LOG.md、m28 的 README:70 三处写成一样的（PR 正文第 32 行也有一份全的），**KNOWN-ISSUES 的 K-079 行一个字没动**，还是两种、缺网关那一种；更新说明第 9 行也还是只写 SSH。「四处」文中没说是哪四处：要是指 PLAN、work/LOG.md、m28 的 README 和 PR 正文，这四处确实一样；可第一次复核点名要补的 KNOWN-ISSUES 没改，PLAN:110 写着「四处写成一样的」、更新说明写着「都处置了」，读者去 KNOWN-ISSUES:104 对，对不上。
- **证据**：
  - `grep -c '真 HTTPS 上认查询串令牌的网关'`：PLAN.md 1、m28 README.md 1、work/LOG.md 1、KNOWN-ISSUES.md **0**、RELEASE-NOTES.md **0**。
  - K-079 行和 `git show 8996cd52:docs/product/KNOWN-ISSUES.md` 里的那一行逐字相同（脚本比的是 True）；`patches/docs-r39c.py` 里对这一行只有第 260 行「它在」的断言，没有替换。
- **建议**：K-079 行的清单改成和 PLAN:110 一样（在 `docs-r39c.py` 里加一处，行从 8996cd52 里取，改完重跑 `verify-r39.sh` 和三个文档守卫）；更新说明第 9 行要么也统一，要么写明「全的清单见 K-079 那一页和 K-085」；PLAN、work/LOG.md、提交说明里的「四处」写明是哪几处，没统一的不要写「统一」「都处置了」。

### 必改 2 · K-055 新加的那句把两条命令说成「同一条」

- **文件:行号**：`docs/product/KNOWN-ISSUES.md:25`（K-055；由 `patches/docs-r39c.py:247` 生成）
- **原文**：「（这个数登记时是 2026-12-10 的口径；第 39 轮第一次复核按同一条命令在 8996cd52 上数是 313 行、195 个文件，之后每轮都收证据和复核材料，不再逐轮跟着数，对外分发前整体重审时再数）」
- **问题**：「同一条命令」不对。313 行、195 个文件是**第一次复核那条命令**数出来的（`reviews/review-1.md:80`：`git grep -I -n '/home/lingxufeng' <rev> -- scripts work/p10-product-polish/evidence | wc -l`——不带 `/bot`，什么文本文件都算）。K-055 登记时的数法记在 m15 的 `reviews/acceptance-3-verdict.md:53`：`git grep -n -F '/home/lingxufeng/bot' -- scripts work/p10-product-polish/evidence`，只算脚本（.sh / .py / .mjs 和没有扩展名的）。按登记的数法，在写下「23 行（21 个文件」的那个提交（411f5e83）上我数出来正好 23、21；在 8996cd52 上是 **61 行、59 个文件**。这一行讲的是「脚本里」写死路径的行数，313 里大半不是脚本（README、复核材料），照这句话去核，「同一条命令」数不出 313。
- **证据**（`/tmp/r39-review2/k055.py`）：

| 提交 | 登记的数法（带 /bot、只算脚本） | 第一次复核的命令（不带 /bot、所有文本文件） |
|---|---|---|
| 411f5e83（写下「23 行（21 个文件」的提交） | 23 行、21 个文件 | 192 行、111 个文件 |
| 1f3f874c | 57 行、55 个文件 | 307 行、189 个文件 |
| 8996cd52 | 61 行、59 个文件 | 313 行、195 个文件 |
| 4dd590b5 | 60 行、58 个文件 | 317 行、195 个文件 |

  任务书要我核的那两个数（313、195）在 8996cd52 上我按第一次复核的命令数出来是一样的；不对的只是「同一条命令」这五个字和它带来的对照（23 对 313）。
- **建议**：两条命令分开写，例如「第一次复核用的是另一条命令（不带 /bot、不限于脚本）：8996cd52 上 313 行、195 个文件；按登记时的数法是 61 行、59 个文件」。

### 必改 3 · K-085 把两种到不了 git 的情形写成了「没有防护」

- **文件:行号**：`docs/product/KNOWN-ISSUES.md:30`（K-085；由 `patches/docs-r39c.py:249–254` 生成）
- **原文**：「地址本身不带、令牌从别处来的几种没有防护，也都没有实测（第 39 轮第一次复核指出）：服务器把不带令牌的地址重定向到带令牌的地址之后又失败（git 的报错两行都带地址，脚本照收）；用户级 gitconfig 的 `url.…insteadOf` 把地址改写成带令牌的；跑判据的环境里 `GIT_TRACE`、`GIT_CURL_VERBOSE` 一类变量开着（git 自己打印请求）。」第四格：「未修（修法：跑 git 的那几行前面去掉 `GIT_TRACE` 一类变量；clone 失败时一律不收 git 的报错，…）」
- **问题**：后两种在现在的判据脚本里**到不了 git**。唯一跑 `git clone` 又把输出收进 `00-clone.txt` 的两份脚本——`scripts/demo/demo-run.sh:111` 和 `m1-clean-install-2026-12-09/scripts/ac1-walk.sh:41`——clone 都是经「用户终端」跑的：`env -i HOME=<刚建的空目录> PATH=/usr/bin:/bin LANG=… bash --noprofile --norc -c …`（demo-run.sh:94–99、ac1-lib.sh:29–34）。外面的 `GIT_TRACE` 一类变量传不进去；HOME 是新的，读不到用户级的 gitconfig。所以这两种不是「没有防护」，「去掉 GIT_TRACE 一类变量」这个修法也已经是这样。三种里真正没有防护的只有服务器重定向那一种。第一次复核是把这四种当「漏项候选（都没测）」提的（review-1.md:72），K-085 把候选写成了确定的缺陷。
- **证据**：
  1. 代码：demo-run.sh:96 `env -i HOME="$CLONE_HOME" PATH=/usr/bin:/bin LANG=C.UTF-8 … bash --noprofile --norc -c "$cmd"`；ac1-lib.sh:31 同样的写法（`HOME="$SIM_HOME"`）。`git grep -n 'git clone' -- scripts` 和两份走查脚本里，只有这两处跑 clone。
  2. 实验（`/tmp/r39-review2/envtest.sh`：假的 git 只报告它看得到什么，临时 HOME 里放一份用户级 gitconfig `url "https://FAKETOKEN@h/".insteadOf = https://h/`，外面 `GIT_TRACE=1 GIT_CURL_VERBOSE=1`；没碰真的配置）：
     - 不带 `env -i`：`fake-git sees: HOME=…/userhome GIT_TRACE=[1] GIT_CURL_VERBOSE=[1]`、`fake-git sees url.*.insteadOf -> url.https://FAKETOKEN@h/.insteadof https://h/;`
     - 判据脚本的写法：`fake-git sees: HOME=…/simhome GIT_TRACE=[] GIT_CURL_VERBOSE=[]`、`fake-git sees url.*.insteadOf ->`（空）
  3. K-085 里说对了的部分（我对着代码核了，没有实测）：`clone_kind` 把 `https://令牌@主机/路径` 归「地址（带着用户名或令牌，不写）」，失败时不收 git 的报错；不带令牌的 `http://主机/redir.git` 归「地址原样」，失败时照收。四种情形确实都没测：`k079.sh` 的 13 种地址里 userinfo 都是 `user:令牌@`，重定向那一种地址本身带着 `?token=`，没有 insteadOf、GIT_TRACE。
- **建议**：K-085 只留重定向那一种当「没有防护」；另外两种写成「现在的脚本里到不了 git（clone 经 env -i、全新的 HOME 跑），以后改了跑 git 的方式才会成为问题」，修法一栏相应改。PLAN:110、work/LOG.md:3032、m28 的 README:3 里「想到但没测、记成 K-085 的四种」可以照旧（它们确实是没测的四种）。

---

## 二、不阻塞

### 不阻塞 1 · 「§4 的短号统一成 8 位」说大了

- **文件:行号**：`work/LOG.md:3040`、`docs-public/RELEASE-NOTES.md:4`、提交说明（`patches/msg-r39c.txt:6`）
- **原文**：「§4 的短号统一成 8 位」「§4 索引的短号统一成 8 位」
- **问题**：只改了 m27、m28 两行（`docs/product/ACCEPTANCE.md:154、:155`）。表里 `m1-clean-install-2026-12-09`（repo 88e63db，:131）、`m5-demo-2026-12-09`（repo 62ac381，:133）两行还是 7 位。第一次复核的不阻塞 6 说的是 m19–m28 那十行——那十行里写了的短号现在都是 8 位（m19、m20 两行那一格里没有短号，写的是「提交号见那一页」）。
- **证据**：`grep -E '^\| `m[0-9]' ACCEPTANCE.md | grep -o -E 'repo [0-9a-f]+' | awk '{print length($2)}' | sort | uniq -c` → `2 7`、`19 8`。
- **建议**：写成「m27、m28 两行改成 8 位」，或把那两行也改掉。

### 不阻塞 2 · `mk28.py` 的自查盖不到文件表；README 里两处小话不准

- **文件:行号**：`patches/mk28.py:292–293`（自查）、`mk28.py:244` → `README.md:108`、`mk28.py:260`（文件表 k079 那一行）
- **原文**：自查 `for m in sorted(set(re.findall(BT + "(k079/[A-Za-z0-9_./-]+)" + BT, NL.join(L)))): assert os.path.isfile(D + m), …`；README:108「必改的两条（这一页文件表里三个写错的文件名；…）」
- **问题**：
  1. 自查只认整段写在反引号里、以 `k079/` 开头的路径，现在一共 3 个。必改 1 的三个错名字里有两个在文件表那一行，写法是「server-http-log.txt、server-https-log.txt」，不带 `k079/`、不在反引号里，自查不管：把 `mk28.py:260` 的名字改回错的、带 `--write` 跑，照样写出去、rc=0。第一次复核的建议是「把文件表里列的路径也都断言一遍」（review-1.md:30）。提交说明、H-219、work/LOG.md:3040 的写法（「写在反引号里的 k079/… 路径」）字面上没错。
  2. README:108「这一页文件表里三个写错的文件名」不准：三个里两个在文件表，一个在第三节正文（README:68）。work/LOG.md:3038 和 H-219 写的是「正文和文件表里」，那两处对。
  3. 文件表里的「逐例清单是 14 行，最后一种重复了一次」是写死在脚本里的，不从证据读（对现在的文件是对的：summary.txt 第 3–17 行 14 行、13 个不同，第 16、17 行相同）。
- **证据**：探针 P1–P5（第三节）。
- **建议**：自查把文件表那一行的文件名也过一遍；README:108 改成「正文和文件表里」。

### 不阻塞 3 · 索引守卫比它的名字和文档里的概括松

- **文件:行号**：`scripts/tests/product_docs_tables_test.py:69–84`（`page_has`）、`:180–199`（`test_acceptance_evidence_index_rows_point_at_real_evidence`）；概括它的话在 `docs/product/ACCEPTANCE.md:104`、`work/LOG.md:3040`、测试文件第 6–7 行的头注释。
- **问题**：它实际查三样：(a) 每一行的目录在不在；(b) 第三格里紧跟「repo」的**第一个**短号；(c) 第三格**开头**的版本号。找的范围是那一页目录下所有 .md、.txt（3 MiB 以内），包括 `reviews/`、`tdd/`、`patches/` 里的文字，不只 README。于是：
  - m28 那行的短号改成 `6ba1f245`（PR #68 的合并提交，m28 的 README 里没有，只在 `reviews/review-1.md`、`tdd/tdd-18.txt` 里出现）照过；
  - m17 那行「repo」后面还有四个短号，只查第一个；
  - m2-ui-footprint、m3-crash-recovery、m2-idle-look 三行版本号不在开头，不查；
  - m19、m20 两行那一格里没有短号，不查；短号前不写「repo」、或写成大写，也不查；那一格里的文件名不查。

  ACCEPTANCE:104 和头注释把它概括成「§4 证据目录索引的每一行要在那一页里找得到依据」，比实际查的宽。第一次复核建议的是「短号出现在那一页 README；版本号出现在那一页 README 或 run/summary.txt」。读文件的方式没有问题：会读的 .md、.txt 一共 1584 个、4.2 MiB，没有超过 3 MiB 的，2 个不是干净的 UTF-8（m16 的 run/summary.txt 在内）用替换读、不报错，没有带 NUL 的；最坏情况（m26，492 个文件全读一遍）0.014 秒，整条 0.02–0.04 秒。
- **证据**：探针 I1–I14（第三节）。
- **建议**：找的范围收成 README.md（或 README 加 run/summary.txt）；短号取那一格里全部十六进制短号，不限「repo」后面；版本号不限在开头；概括的话改准。

### 不阻塞 4 · 日期守卫只认一种标题写法，只比到日

- **文件:行号**：`scripts/tests/product_docs_tables_test.py:201–213`
- **问题**：`re.findall(r"^## (20..-..-..) 第 [0-9]+ 轮", LOG.md, re.M)` 只认「## 日期 第 N 轮」开头的标题，取文件里最后一个。以后哪一轮的标题换个写法（work/LOG.md 里别的 `## ` 标题有「## 2026-11-07 · …」这种），这一轮就看不见。另外只比日期：同一天里更晚的一轮（版本行写「凌晨」，小节是当晚）不拦。现在 26 个轮次标题都是这个写法、日期是单调的，所以当下两条都够用。
- **证据**：探针 D4、D6。
- **建议**：可以不动；要钉就取所有 `## 20..-..-..` 标题里最大的日期。

### 不阻塞 5 · 三处小话

1. `docs-public/RELEASE-NOTES.md:3`「之后这一笔也只动文档和证据」是第二笔时的话，第三笔还动了 `scripts/tests/product_docs_tables_test.py`（+64 行）。同一节第 4 行和 PR 正文写的是对的。
2. `work/LOG.md:3038`「三个文档守卫范围之外有 12 个探针不拦」：review-1.md 的表里 SURVIVED 是 13 个（G3、G4、G5、G20、G21、G19、G15、G8a、G8b、G8c、G12、G24、G10a），它没写「12」这个数；13 去掉它注明「有意的」G10a 才是 12。作者怎么数的我没核出来。
3. `patches/docs-r39c.py:10–11` 重复一行 `import`，`:20` 和 `:93` 重复定义 `S5`。不影响结果。

---

## 三、探针

都在拷贝里做，每条做完 `git status --porcelain` 0 行。

### F1 `mk28.py` 的自查（不带 `--write` 的干跑；带 `--write` 的用「自比那一项指向自己」的变体，免得先撞上「mk28.py 已经有了、内容不同」）

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 干净拷贝干跑 | 逐字节重出 | rc=0「这一页和重出来的一样（148 行，201 个文件） 干跑：动了 0 个文件」；README 的 sha256 和 `git show HEAD:` 的相同 | 基线 |
| P1 把 `k079/server-http-log.txt` 改个名 | 报错 | rc=1 `AssertionError: ('这一页里写在反引号里的 k079/ 路径不在：', 'k079/server-http-log.txt')` | KILLED |
| P2 往 mk28.py 里加一句、反引号里引 `k079/nope.txt` | 报错 | 干跑、`--write` 都是 rc=1，同一句 AssertionError（`'k079/nope.txt'`） | KILLED |
| P3 把 `mk28.py:260` 的名字改回 `server-http.txt、server-https.txt`，干跑 | 自查报错 | 自查没响；只报「第 124 行不一样…（148 行 / 148 行）」rc=1（因为库里那一份是对的） | 见下 |
| P3 同上，带 `--write` | 自查报错 | rc=0「写了这一页」，README:124 出现 `server-http.txt` | **SURVIVED** |
| P5 把文件表里的 `summary.txt` 改成 `summry.txt`，带 `--write` | 自查报错 | rc=0「写了这一页」 | **SURVIVED** |

### F2 日期那条（`test_hallucination_log_is_not_claimed_to_stop_before_the_last_logged_round`）

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 基线 | 过 | 1 passed | 基线 |
| D1 版本行日期改回 2026-12-11 | 红 | 1 failed，`'2026-12-12' not less than or equal to '2026-12-11'` | KILLED |
| D2 work/LOG.md 末尾加 `## 2026-12-13 第 40 轮：x` | 红 | 1 failed，`'2026-12-13' not less than or equal to '2026-12-12'` | KILLED |
| D3 `git checkout 8996cd52 -- docs work/LOG.md` 之后跑 | 日期那条红 | 日期 1 failed；两条一起 1 failed, 1 passed；还原后 1 passed | KILLED |
| D3' 入库的 `patches/tdd-18.sh` 在 8996cd52 的文档上重跑 | 和入库的 tdd-18.txt 相同 | 除第 1 行的 HEAD 短号和耗时外逐行相同（1 failed, 1 passed；G3 红；还原后过；G4 红；ACCEPTANCE 差别 0 行） | 一致 |
| D4 加一个更晚的轮次，标题写成 `## 2026-12-13 · 第 40 轮` | 应拦？ | 1 passed | **SURVIVED** |
| D6 同一天更晚的一轮（`## 2026-12-12 第 40 轮（当晚 23:59）`，版本行仍是「凌晨」） | 应拦？ | 1 passed | **SURVIVED**（只比到日） |

### F3 索引那条（`test_acceptance_evidence_index_rows_point_at_real_evidence`；表里 39 行）

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 基线 | 过 | 1 passed | 基线 |
| I1 m25 那行版本 0.4.7 → 0.4.8 | 红 | 1 failed「版本 0.4.8 在那一页里找不到」 | KILLED |
| I2 m25 短号 → eadd656d（真提交，那一页里没有） | 红 | 1 failed「短号 eadd656d 在那一页里找不到」 | KILLED |
| I13 m25 短号 → 5b53606（同上） | 红 | 1 failed | KILLED |
| I11 m25 的目录名改成 m23 的 | 红 | 1 failed「短号 6ba1f245 在那一页里找不到」 | KILLED |
| I3 m25 的目录换成空目录 | 红 | 1 failed（短号、版本都找不到） | KILLED |
| I4 表头改一个字（「版本上」→「版本上呢」） | 不许悄悄过 | 1 failed「[] is not true : 找不到 §4 的证据目录索引」 | KILLED |
| I5 m28 短号 → 6ba1f245（真提交；只在 m28 的 reviews/、tdd/ 里出现） | 应拦？ | 1 passed | **SURVIVED** |
| I6 m17 那行第二个短号 442f136b → 442f136c | 应拦？ | 1 passed | **SURVIVED** |
| I7 m2-ui-footprint「界面判据 0.4.7」→ 0.4.9 | 应拦？ | 1 passed | **SURVIVED** |
| I8b m2-idle-look 那一格：文件名 047 → 048、0.4.7 → 0.4.9 | 应拦？ | 1 passed | **SURVIVED** |
| I9「repo 6ba1f245」→「提交 6ba1f246」 | 应拦？ | 1 passed | **SURVIVED** |
| I10 `repo 1F3F874C`（大写） | 应拦？ | 1 passed | **SURVIVED** |
| I14 m19 那行加一个错的短号（d8fb3a9，不在「repo」后面） | 应拦？ | 1 passed | **SURVIVED** |
| I12 把 m28 的 README.md 挪走 | — | 1 passed（短号在别的文件里也认） | 说明范围 |

### F4 `verify-r39.sh`（跑的是改了路径的副本：`mk27readme2.py` 会往作者的两个文件里写）

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 四个旧状态（9cc786c8、53a39d86、69bdfc30、d70740c8）起跑 | 八个文件逐字节相同 | 三行「和从 9cc786c8 状态跑出来的逐字节相同」；d70740c8 带 --strict-first：docs-r39a 已改 15、新加 10、已有 0；docs-r39b 13、6、0；docs-r39c 15、3、0 | 通过 |
| `docs-r39c.py` 再干跑（脚本里一遍，我又跑两遍） | 内容不变 | 每遍 rc=0「干跑 6 个文件；已改 0、新加 0、已有 19」，内容没变的文件 6 个；三遍输出相同，没写文件 | 通过 |
| 改完带 --strict-first 干跑 | rc=1 | rc=1 | 通过 |
| m28 逐字节重出 | 动了 0 个文件 | rc=0「干跑：动了 0 个文件」 | 通过 |
| `verify-out/final-sha256.txt` 对 `git show 4dd590b5:<路径> | sha256sum` | 8 个都相同 | 通过 |
| 收尾 | PASS | `VERIFY RESULT: PASS`，rc=0；作者的 `/tmp/r38-run/m27-README.md`、`m27-facts.json` 跑前跑后 sha256 相同 | 通过 |

### F5 `docs-r39c.py` 里新加的 `assert o not in n`（第 39 行，docs-r39a.py、docs-r39b.py 里没有）

| 做了什么 | 实际 |
|---|---|
| 从 8996cd52 的文档状态干跑一份加了打印的副本 | 经过 `fwd` 的 (旧, 新) 一共 9 对，没有一对新文本里含着旧文本，也没有一对新旧相同 → 现在这 9 对没有被误伤 |
| 假设实验：把「更新说明「没做的」」那一对改成「新文本 = 旧文本 + 一句」，断言留着，`--write` | rc=1，`AssertionError: ('新文本里还含着旧文本，再跑一遍会又替换一次', '更新说明「没做的」')`，没写文件 |
| 同一对，把断言去掉，`--write` 跑两遍 | 两遍都 rc=0，第二遍「已改 1」：RELEASE-NOTES.md 的 sha256 从 ea65fb65… 变成 3c105484… |

它防的是：`fwd` 靠「旧文本在文里正好出现一次」决定要不要替换，新文本要是含着旧文本，再跑一遍又会换一次、越写越长；有了这一句，第一次就停。它只在新文本真的含着旧文本时才响，对「新旧相同」和「新文本里不含旧文本」的替换都不响，所以只挡不幂等的那一种。

### F6 三个文档守卫、清单、扫描

| 做了什么 | 实际 |
|---|---|
| `python3 -B -m pytest -q -p no:cacheprovider` 三个文件 | 36 passed（product_docs_tables 15、evidence_checksums 5、newcomer 16） |
| `sha256sum -c --quiet SHA256SUMS` | m26 rc=0（898 行）、m27 rc=0（104 行）、m28 rc=0（202 行）；m28 被 git 跟踪的文件（不算 SHA256SUMS）202 个 = 清单 202 行 |
| 这一个提交新增的 819 行 | 像令牌的只有 1 处 `ghp_NOTAREALSECRET0123456789`（review-1.md:207，复核者引的假令牌；8996cd52 上已经在 9 个文件里）；带 userinfo 的地址 0；`token=` 这类 0；40 位的十六进制只有合并提交号，其余是 SHA256SUMS 里的 64 位 |
| 新增行里的个人路径 | 只在 `KNOWN-ISSUES.md` K-055 那一行自己的主题（1 处，旧文本就有）、`reviews/review-1.md`（6 处）、`reviews/review1-prompt.md`（1 处）——都是原样收的复核材料。`mk28.py` 和 m28 的 README 里只有「/home 下的那个检出」，完整的个人路径 0 处。`scripts` 加证据目录里带 `/home/lingxufeng` 的从 313 行变成 317 行，文件数还是 195 |

### F7 `clone_kind` 的分类（source 进来直接调，纯函数）

| 地址 | `clone_kind` 说 | clone 失败时 |
|---|---|---|
| `https://github.com/o/r.git`、`http://127.0.0.1:18765/repo.git`、`http://h/redir.git` | 地址原样 | git 的报错照收 |
| `https://user:令牌@h/r.git`、`https://令牌@h/r.git`、`https://令牌@h/r.git?q=1`、`ssh://令牌@h/r.git` | 地址（带着用户名或令牌，不写） | 不收，改收一句 |
| `http://h/r.git?token=令牌`、`http://h/r.git#x令牌`、`git@h:r.git?token=令牌` | 地址（后面带着 ? 或 #，不写） | 不收，改收一句 |
| `git@h:r.git` | 地址原样 | 照收 |
| `/tmp/x/y` | 本地检出 | 不收，改收一句 |

---

## 四、核过没问题的

**A 范围**
- `git diff --stat 8996cd52..4dd590b5` → 19 files changed, 819 insertions(+), 56 deletions(-)：docs 3、docs-public 1、scripts 1、work 14（m28 的 12 个文件、work/LOG.md、PLAN.md）。
- `git diff --stat 8996cd52..4dd590b5 -- scripts app README.md` → 只有 `scripts/tests/product_docs_tables_test.py | 64 +++`（1 file changed, 64 insertions(+)）。
- `gh pr view 72`：OPEN，base main，head `p10-r39-close` = `4dd590b579474cb5b7f9f86f390286cc73c048a9`，3 个提交（ea2e08fb、8996cd52、4dd590b5），changedFiles 216（= `git diff --stat 1f3f874c..4dd590b5` 的 216）。

**B 两条必改**
- README：`grep -c -E 'server-https?\.txt' README.md` → 0；`grep -c 'k079/out'` → 0；带 `-log` 的两处在第 68、124 行。
- `k079/` 下的文件：`openssl.out real-summary.txt server-http-log.txt server-https-log.txt summary.txt`，16 个例子目录都有 stdout.txt、stderr.txt、rc.txt；文件表那一行列的都在。README 第 129 行「共 201 个文件…（202 行）」和实数一致。
- `mk28.py` 不带 `--write`：逐字节重出（F1 第一行）。
- 幻觉日志：版本行只有 1 行，「本表覆盖到 2026-12-12 凌晨」，枚举末尾多了「第 39 轮第一次复核之后一条」。主表 219 行，H-1 到 H-219 连续；逐行数出来的分类 误操作 7、事实记错 32、结论下早了 27、判据写错 76、工具误用 77，和分类表相同，合计 219；版本行的枚举里写明的条数加起来 113，剩下 106 行的第二列都落在第 29 轮及之前（含 13 行没写轮次的；第一次复核数出来的也是 106），合计 219。按轮次逐行数：第 32 轮 22、33 轮 8、34 轮 12、35 轮 6、36 轮 9（五条加返修四条）、37 轮 25、38 轮 29、39 轮 2，和版本行的枚举一致。H-218、H-219 都是 9 个竖线。
- work/LOG.md 的 26 个轮次标题都是「## 日期 第 N 轮」的写法，日期单调不减，最后一个是 `## 2026-12-12 第 39 轮`（第 3020 行）。

**C 两条新守卫**：基线 2 passed（第三节）。`tdd/` 的三个文件和入库的说法一致：tdd-18.txt 我重跑复现（D3'），green-18.txt「2 passed, 13 deselected」是当前文档上的结果，guard-18.txt「36 passed」。

**D 七条不阻塞的处置**
- 不阻塞 1（summary.txt 重复一行）：README:124 写了。文件属实：逐例清单第 3–17 行 14 行、13 个不同、第 16、17 行都是 https-userinfo-noca。
- 不阻塞 2（PLAN「演示 3 遍没有重跑」）：PLAN:117 现在是「入库的验收清单、20 单元没有重跑（代码没动）；演示 3 遍留到第 39 轮重跑（见下一条）」，下一条就是重跑那一条。
- 不阻塞 3（带范围）：PLAN:110、README:3 都带上了范围，范围的写法和 `clone_kind` 对得上（地址带着用户名、令牌、查询串或片段 → 失败时不收）。清单统一没做全，见必改 1。
- 不阻塞 4（个人路径、K-055）：README:11 现在是「主工作区（/home 下的那个检出，路径写在 `patches/post-merge71.sh` 里）」，那个脚本里确实有路径；README 里完整的个人路径 0 处。K-055 的 313、195 按第一次复核的命令数得出来；「同一条命令」不对，见必改 2。
- 不阻塞 5（守卫范围）：G3、G4 现在变红（I11 类、I2/I13）；版本行的日期钉住了（D1、D2）。它列的其余探针（正文里的数、版本行的枚举、抬头日期、PLAN 的勾选、加粗、没跟踪的多余文件）这一笔没有去管，PLAN 的 K-084 那一条也没说它们已经钉住。
- 不阻塞 6、7：见不阻塞 1；ACCEPTANCE 那一格按时间从近到远拆开了（E）。

**E 文档里的数和话**
- `python3 -B -m pytest --collect-only -q -p no:cacheprovider scripts/tests` → 459 tests collected；ACCEPTANCE:104 开头「459 条全过」。
- 那一格的顺序：`1f3f874c`（2026-12-12 00:02:18，2 个父提交，PR #71 的合并提交）→ `5b536066`（2026-12-11 20:26:23，2 个父提交，PR #70 的合并提交）→ `a592d613`（2026-12-11 18:53:30，1 个父提交）。455 + 2 = 457、457 + 2 = 459，和「之后多 2 条」的两句一致。
- §4 十行：m21–m28 的短号都是 8 位；m19、m20 那一格里没有短号。整张表 7 位的还剩两个，见不阻塞 1。
- KNOWN-ISSUES：一 20、二 20、三 44，合计 84（原 83，K-085 加在「一、还没修的」末尾，第 30 行）；编号 K-001 到 K-085，缺 K-045，没有重复。写死的条数只有 PLAN:69 的「第 38 轮 83 条」，说的是第 38 轮，仍然对。抬头加了「第一次复核之后新增 K-085」，读得通。
- work/LOG.md 第 39 轮「第一次复核」（3038）「处置」（3040）两段：逐句对过 review-1.md 和 `tdd/`。第一次复核那段里的必改两条、不阻塞七条、「核过没问题的」五句、「没核的」两句、H-219 的内容都能在 review-1.md 里找到依据；「12 个探针」见不阻塞 5；「结论 01:49 送到」review-1.md 里没有，只对了 `/tmp/r39-review1/review-1.md` 的修改时间是 01:48:37。处置那段里对不上的句子是必改 1（「四处「没测的」统一」）和不阻塞 1（「§4 的短号统一成 8 位」）；必改 2、3 的问题在 KNOWN-ISSUES 里，不在这一段。其余（自查的做法、两条守卫的名字和做法、G3 G4 变红、先红后绿的三个数、没有重跑、还没有请复核）都和实情一致。
- m28 的 README「只读审查」一节：「它核过没问题的」五句和 review-1.md 开头第 10–12 行、F3、F5 一致；「两个文档脚本（当时只有 docs-r39a.py、docs-r39b.py）」对（`git ls-tree 8996cd52` 的 patches/ 里文档脚本只有这两个）；「它没核的」两句对，但只是 review-1.md 第五节五条里的两条（另有：PR #71 正文里那处更正没法核；verify-r39.sh、k079.sh 跑的是改了路径的副本、k079-real.sh 没跑；docs-r38o.py「整份重写」核不出），全文在 reviews/ 里。「必改的两条（这一页文件表里三个写错的文件名…）」见不阻塞 2。
- 更新说明最上面一节：「改了什么」「重跑」「作者的更正」「没做的」里的数和说法都核过；两处小话见不阻塞 1、5。

**G 话说得实不实**
- 「处置之后的那一笔还没有请复核」到处一致：PR 正文第 28 行、m28 README:3 和 :108、work/LOG.md:3040、RELEASE-NOTES:9；PLAN:119「第 39 轮的收尾：PR #72 请只读复核、处置，合并，合并后回测」没有勾，PLAN:120「K-083、K-084、K-085 记着没修」。
- 「没做的」照实写了：全量、清单、20 单元、演示没有重跑（ACCEPTANCE:104 也写着最后一次整遍跑过的仍是 1f3f874c 的 457 passed）。
- 说过头的地方：必改 1、必改 3、不阻塞 1、不阻塞 3 里列的那些。

---

## 五、没核的

- 全量 pytest、model_check、入库的验收清单、20 单元、演示 3 遍没有重跑（规矩不许）；只核了这一笔没动那些输出文件（m28 的清单 rc=0）。
- K-079 的驱动没有重跑（第一次复核重跑过；这一笔没动 `k079/`）。K-085 的重定向那一种「脚本照收」是对着代码推的，没有实测。
- 真 GitHub 那 3 种、48 张截图没有看。
- `verify-r39.sh` 和 `mk27readme2.py` 跑的是改了路径的副本：原样的 `verify-r39.sh` 第 19 行会调 `mk27readme2.py` 往作者的 `/tmp/r38-run/m27-README.md`、`m27-facts.json` 里写，我没有原样跑。
- ACCEPTANCE:104 逐文件的条数：那一格里列了 22 个测试文件，实际收集到 26 个（`dsbot_version_test.py` 12、`install_record_test.py` 18、`product_docs_tables_test.py` 15、`profile_manifest_restore_test.py` 8 没列）；守卫只比列出来的，总数 459 对得上。这一笔之前就这样，我没往深处追。
- PR #72 的评论和评审记录没看，只看了正文和提交列表。
- `/home/lingxufeng/bot` 没碰。
