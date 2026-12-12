# PR #72（p10-r39-close）只读审查 · 第 1 份

审的是 `/tmp/bot-wt/r39-review1`（游离在 `8996cd52`，审前审后 `git status --porcelain` 都是 0 行）。两个提交 `ea2e08fb`、`8996cd52`，基线 `1f3f874c`（PR #71 的合并提交）。动手的实验都在拷贝 `/tmp/r39-review1/wt` 里做；产物在 `/tmp/r39-review1/`。时间都是这台机器的本地时间（EST）。没有碰 `/home/lingxufeng/bot`，没有打开 `app/ui/.env`。

## 结论：**不通过**

必改 2 条，不阻塞 7 条。

- 必改的两条都是「文档里写的东西对不上」，不是数错了：一条是 m28 这一页的文件表里 3 个文件名不存在，一条是幻觉日志版本行的「覆盖到」日期和表里最后两行对不上。
- 作者报的数（回测、两个演示 3 遍、K-079 的 13 + 3 种、条数 218、证据页文件数）我逐个到原始文件里核过，都对得上；改动范围只在 docs/、docs-public/、work/；三个文档脚本从四个旧状态起跑产物逐字节相同，演示的数确实是从证据读的。
- K-079 的结论我自己把入库的驱动改了路径重跑了一遍，13 种逐例输出和入库的逐字节相同；「令牌留在克隆目录的 .git/config 里」我也直接查到了。
- 三个文档守卫在它们声称的范围里没有「该拦没拦」；范围之外有几处不拦（列在不阻塞第 5 条）。

---

## 一、必改

### 必改 1 · m28 的文件表写了 3 个不存在的文件名

- **文件:行号**：`work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/README.md:68`、`README.md:120`；源头是 `patches/mk28.py:204`、`patches/mk28.py:246`。
- **原文**：
  - 第 68 行：「…令牌会进服务器的访问日志（`k079/server-http.txt` 里看得到）。」
  - 第 120 行：「| k079/ | K-079 实测：summary.txt（本机 13 种的汇总）、real-summary.txt（真 GitHub 三种，只有计数）、<例子>/{stdout.txt,stderr.txt,rc.txt}（16 种各一个目录）、server-http.txt、server-https.txt（本地服务器收到的请求行）、openssl.out |」
- **问题**：`k079/` 里没有 `server-http.txt`、`server-https.txt`。实际文件名是 `server-http-log.txt`、`server-https-log.txt`。第 68 行叫读者去看的那个文件，按名字找不到；文件表这一行 5 个文件名里 2 个是错的。
- **证据**：
  - `find work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/k079 -maxdepth 1 -type f | xargs -n1 basename | sort | tr '\n' ' '` → `openssl.out real-summary.txt server-http-log.txt server-https-log.txt summary.txt`
  - `grep -n -o -E '.{0,200}server-https?(-log)?\.txt.{0,200}' …/README.md` → 只有第 68、120 两处，都没有 `-log`。
  - `sed -n '204p;246p' …/patches/mk28.py` → 两个名字写死在脚本里（不是手改 README 造成的）。
  - 第 68 行说的内容本身是对的：`server-http-log.txt` 里有「…/redir.git/info/refs&service=git-upload-pack」这样的请求行（带着假令牌）。
- **建议怎么改**：改 `mk28.py:204`、`:246` 两处文件名，重跑 `mk28.py --write`（README.md 自己在 SHA256SUMS 里，清单要跟着重出），再跑 `verify-r39.sh` 和三个守卫。不要手改 README（这一页要求不带 `--write` 能逐字节重出）。`mk28.py:133` 的注释写着「这一页引的路径都要真的在」，实际只断言了 2 个路径；建议把文件表里列的路径也都断言一遍，这类错下次能让脚本自己拦住。

### 必改 2 · 幻觉日志版本行的「覆盖到」日期没跟着改

- **文件:行号**：`docs/product/AI-HALLUCINATION-LOG.md:5`
- **原文**：「本表覆盖到 2026-12-11 上午（…第十二次复核之后一条，写第 39 轮的证据页时一条；第 15 轮只审了 PR、第 22 轮没有可记的错）。」
- **问题**：这一行这次两笔各加了一段枚举（`ea2e08fb` 加「第十二次复核之后一条」，`8996cd52` 加「写第 39 轮的证据页时一条」），开头的日期没动。表里最后两行都比「2026-12-11 上午」晚：H-217（第 245 行）记的是第十二次复核之后的事，那一轮复核在 2026-12-11 23:41–23:59（`work/LOG.md:3022`）；H-218（第 246 行）记的是第 39 轮两笔之间，两笔是 2026-12-12 00:31 和 01:08。
- **证据**：
  - `sed -n '5p' docs/product/AI-HALLUCINATION-LOG.md` → 「…本表覆盖到 2026-12-11 上午（…第十二次复核之后一条，写第 39 轮的证据页时一条；…）」
  - `grep -n -E '^\| H-21[78] ' …` → 第 245 行 H-217「第 38 轮第十二次复核之后」、第 246 行 H-218「第 39 轮第一笔和第二笔之间」
  - `git log -3 --format='%h %cd' --date=format-local:'%F %T'` → `8996cd52 2026-12-12 01:08:53`、`ea2e08fb 2026-12-12 00:31:12`、`1f3f874c 2026-12-12 00:02:18`
- **建议怎么改**：「覆盖到 2026-12-11 上午」改成「覆盖到 2026-12-12」。说明：这是旧账（基线上第 38 轮晚上的几条就已经落在「上午」之后），不算这两笔新写错的；但同一行这次动过两次而日期没跟上，按这一轮自己的口径（「没改到的内容」）应当一起改掉。三个守卫不管这一行（探针 G19 存活，见探针表）。

---

## 二、不阻塞

### 不阻塞 1 · `k079/summary.txt` 的逐例清单是 14 行，最后一种重复了一次

- **文件:行号**：`…/m28-post-merge-71-2026-12-12/k079/summary.txt:16–17`；成因在 `…/patches/k079.sh:27` 和 `:46`。
- **原文**：第 16、17 行都是「  https-userinfo-noca      rc=128  令牌：出 0 行、误 0 行  地址：出 0 行、误 1 行  stderr  152 字节：…」
- **问题**：README 第 120 行说它是「本机 13 种的汇总」，可逐例清单数出来是 14 行。`k079.sh` 的 `one()` 用 `printf … | tee -a "$SUM"`（第 27 行），而外层 `{ … } > "$SUM" 2>&1`（第 46 行）已经把标准输出指向同一个文件：同一行经两个描述符各写一次，前一种的那份被下一种覆盖，最后一种的那份没人盖，留成重复。结论行不受影响（「成功 7 种，令牌 0 行」是按例子目录另算的）。
- **证据**：
  - 我把入库的 `k079.sh` 改了路径（沙箱放到 `/tmp/r39-review1/k079-rerun/w`，不碰作者的 `/tmp/r39-k079`）原样重跑：rc=0，`summary.txt` 除时间戳那一个字段外和入库的逐字节相同，13 个例子的 stdout/stderr/rc 也逐字节相同，两份服务器日志相同 → 重复行是这份驱动每次都会产生的，不是入库时弄坏的。
  - 按上面的写法做模拟（每行先写标准输出那一份、再追加一份）：得到的 17 行和入库文件的前 17 行完全相同；换成「先追加、再写标准输出」则只有 16 行、对不上。
  - 最小复现：`{ echo H; one L1; one L2; one L3; } > f`，`one` 里 `printf | tee -a f` → 文件是 `H L1 L2 L3 L3`。
- **建议**：不改入库的文件。README 第 120 行或第三节加一句「逐例清单 14 行，最后一种重复了一次，是驱动把同一行写了两次」；这份驱动下次再用时把 `one()` 里的 `tee -a "$SUM"` 去掉。

### 不阻塞 2 · PLAN 里「演示 3 遍没有重跑」没跟上第二笔

- **文件:行号**：`work/p10-product-polish/PLAN.md:117`
- **原文**：「…合并后主工作区重跑全量 457 passed、model_check 15/0（`…/m28-post-merge-71-2026-12-12/`）；入库的验收清单、20 单元、演示 3 遍没有重跑（代码没动）。归我们。」
- **问题**：这句是第一笔写的（当时确实没重跑）。第二笔在同一个 `1f3f874c` 上把演示 3 遍跑了两个，紧接着的第 118 行也写了，但第 117 行没改。`git diff ea2e08fb..8996cd52 -- work/p10-product-polish/PLAN.md` 里带「没有重跑」的增行、删行都是 0。`work/LOG.md:3028` 同样的话后面带着「留到这一轮」，读得通；PLAN 这一句没有这个指向。
- **建议**：改成「演示 3 遍留到第 39 轮重跑（见下一条）」。

### 不阻塞 3 · 「判据脚本现在的处理是对的」说得不带范围；「没测的」四处写法不一

- **文件:行号**：`work/p10-product-polish/PLAN.md:110`、`…/m28-…/README.md:3`、`README.md:70`、`docs/product/KNOWN-ISSUES.md:103`、`docs-public/RELEASE-NOTES.md:9`、`work/LOG.md:3032`
- **原文**：PLAN:110「…查询串和片段原样打印——判据脚本现在的处理是对的。没测的：SSH 的地址、git 2.43.0 以外的版本。」；README:3「…——判据脚本现在的处理是对的，不用改。」
- **问题**：
  1. PLAN:110 和 README:3 这两句没带范围。README:69 和 KNOWN-ISSUES:103 的写法是带范围的（「地址属于不进输出的那几种而 clone 失败时，不收 git 的报错」「这几种地址失败时不收 git 的报错」），那个范围正好是实测盖住的；去掉范围就比证据大。
  2. 「没测的」四处清单不一样：README:70 和 LOG:3032 列 4 样（SSH、真 HTTPS 上认查询串令牌的网关、git 2.43.0 以外的版本、submodule）；PLAN:110 和 KNOWN-ISSUES:103 列 2 样（SSH、git 版本）；RELEASE-NOTES:9 列 1 样（SSH）。
  3. 我看到的漏项候选（都没测，包括我也没测）：①地址本身可以写、服务器却 301 到一个带令牌的地址后失败——`http-redirect` 那一种的报错是「asked for」「redirect」两行都带地址，而 `scripts/lib/clone-source.sh:24` 把这种地址归「地址原样」，`scripts/demo/demo-run.sh:112` 对它失败时照收 git 的报错；②令牌只在用户名位（`https://令牌@主机/路径`，没有冒号）；③用户级 gitconfig 的 `url.…insteadOf` 把不带令牌的地址改写成带令牌的；④`GIT_TRACE*` 环境变量开着。
- **建议**：PLAN:110、README:3 照 README:69 的写法带上范围；四处清单统一成一样的（至少把「真 HTTPS 上认查询串令牌的网关」补进 PLAN 和 KNOWN-ISSUES）；①值不值得补一次实测，请作者定。

### 不阻塞 4 · 证据页 README 的正文里第一次写出个人路径；K-055 的数是旧的

- **文件:行号**：`…/m28-…/README.md:11`（由 `patches/mk28.py:163` 生成）；`patches/demo39.sh:8`、`patches/k079.sh:14`、`patches/post-merge71.sh:8`；`…/m27-…/reviews/recheck12-prompt.md`（1 处）；`docs/product/KNOWN-ISSUES.md:25`（K-055）
- **原文**：README:11「| 在哪跑 | 主工作区 /home/lingxufeng/bot，带着另一个会话没提交的改动（CLAUDE.md、work/LOG.md、PLAN.md），不是干净检出 |」
- **问题**：这个 PR 新增 6 行、6 个文件带 `/home/lingxufeng`（上面列的 6 个）。`scripts/` 加 p10 证据目录合计从 307 行/189 文件变成 313 行/195 文件。证据页的 README 正文里写全这个路径，m28 是第一份（m24、m26、m27 的 README 里 0 处；脚本和复核任务书里早有先例）。K-055 的行里仍写「23 行（21 个文件…2026-12-10 用 git grep 数的）」，这个 PR 没碰它。
- **证据**：`git diff 1f3f874c..8996cd52 | grep '^+' | grep -c '/home/lingxufeng'` 按文件计数得上面 6 个；`git grep -I -n '/home/lingxufeng' <rev> -- scripts work/p10-product-polish/evidence | wc -l` → 基线 307、头 313。
- **建议**：README:11 写「主工作区」就够（`mk28.py:163` 同改，随必改 1 一起重出）；K-055 的数注明口径并更新，或者写明「不再跟着数」。

### 不阻塞 5 · 三个文档守卫范围之外不拦的地方

- **文件:行号**：`scripts/tests/product_docs_tables_test.py`、`scripts/tests/evidence_checksums_test.py`、`scripts/tests/newcomer_docs_test.py`
- **问题**：34 条在它们声称的范围（表格格数、行内代码里的竖线、幻觉日志分类合计、pytest 行和收集数一致、证据清单）内都拦住了；下面这些不在范围内，改了照样 34 passed（探针编号见第三节）：§4 索引行指向不存在的目录（G3）、短号写错（G4）、正文里的数（G5、G20、G21）、幻觉日志版本行的枚举（G19）、KNOWN-ISSUES 抬头日期（G15）、PLAN 条目的 `- [ ]` 写法和勾选状态（G8a/b/c）、要点和加粗记号（G12、G24）、证据目录里没被 git 跟踪的多余文件（G10a；`git add` 之后才拦，G10b）。PLAN 和更新说明「在名单里但不一定真被查」K-084 已经记了。
- **另外**：`mk28.py` 写进 README 的说法里，「本机 13 种」和文件表的文件名是写死的，不从证据读（探针 R2 也说明逐例行不在它比的范围里）。
- **建议**：给 §4 的十行加一条小测试（目录存在；短号出现在那一页 README；版本号出现在那一页 README 或 `run/summary.txt`），必改 2 那种日期也顺手钉一下。

### 不阻塞 6 · §4 索引 m23、m25 两行的「0.4.7」在那一页的 README 里找不到

- **文件:行号**：`docs/product/ACCEPTANCE.md:150`（m23）、`:152`（m25）；另 `:154`、`:155` 的短号是 7 位
- **原文**：「| `m23-post-merge-regression-2026-12-11` | … | 0.4.7（repo eadd656d） |」
- **问题**：索引第三列表头是「留证那次跑在哪个版本上」。m19–m28 里只有 m23、m25 两页的 README 一个字没写 0.4.7（`grep -c '0\.4\.7' README.md` 都是 0）；版本号在各自的 `run/summary.txt:3`（「DS-Bot: 0.4.7」）里，说法本身不假。m27、m28 两行的短号是 7 位（5b53606、1f3f874），其余是 8 位。
- **建议**：可以不动；要一致就统一成 8 位，或在 m23、m25 两页 README 的「被测」那一行补上版本。

### 不阻塞 7 · ACCEPTANCE 的 pytest 那一格读起来绕

- **文件:行号**：`docs/product/ACCEPTANCE.md:104`
- **原文**：「…最后一次整遍跑过的是 `1f3f874c`…；再之前是 `5b536066`；更早整遍跑过的最后一遍是 `a592d613`：455 条全过；之后文档守卫多 2 条——…只跑过三个文档守卫；在合并之后的主线 `5b536066`…上整遍跑过：457 passed…216.62s…」
- **问题**：一句话里 `5b536066` 出现两次、「之后」「再之前」来回跳，数都对，但第一次读容易当成又多一遍。
- **建议**：拆成按时间从近到远的三短句。

---

## 三、探针

都在拷贝 `/tmp/r39-review1/wt` 里做，做完 `git status --porcelain` 0 行。F3、K-079 重跑用的是改了路径的副本（原脚本写死 `/tmp/r38-run/m27-README.md` 等作者文件、`/tmp/r39-k079`）；作者那两个文件跑前跑后 sha256 相同。

### F1 `mk28.py` 不带 `--write`

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 干净拷贝干跑（作者的 /tmp 源都在） | rc=0，动了 0 个文件 | rc=0「这一页和重出来的一样（140 行，193 个文件） 干跑：动了 0 个文件」 | 基线 |
| 改 `k079/summary.txt` 一个数（3 种改法：RESULT 行 7→8 等） | 报不一致、rc 非 0 | 3 次都是 rc=1「AssertionError: k079/summary.txt 已经有了、内容不同；确认要换就带 --write」 | KILLED |
| 改 `README.md` 一个字（123 行 193→194） | 同上 | rc=1「第 123 行不一样…这一页和重出来的不一样（140 行 / 140 行）」 | KILLED |
| 改 `demo-public/demo.out`、`pytest-main.txt`（2 种）、`k079/real-summary.txt` | 同上 | 4 次都是 rc=1「…已经有了、内容不同」 | KILLED |
| 去掉「收文件」那几行、只留「重出后逐字节比」的变体：RESULT 行 7→8 | 报不一致 | rc=1「第 63 行不一样」 | KILLED |
| 同上：逐例清单里一行「令牌：出 0 行」→「出 2 行」 | 报不一致 | rc=0「这一页和重出来的一样」 | **SURVIVED**（逐例行不在它引的内容里） |
| 同上：REAL RESULT 2→3 | 报不一致 | rc=1「第 64 行不一样」 | KILLED |
| 同上：pytest 457→458、218.91→218.92 | 报不一致 | rc=1「第 17 行不一样」×2 | KILLED |
| 同上：clone 用时 73.29 改一位 | 报不一致 | rc=1「第 29 行不一样」 | KILLED |
| 同上：某一遍分步用时改一位 | 报不一致 | rc=1「第 37 行不一样」 | KILLED |
| 同上：删一张 png / 多放一个文件 | 报不一致 | rc=1「第 123 行不一样」（192 / 194 个文件）×2 | KILLED |
| 同上：demo.out 的退出码、PASS × 3→× 2、多一行 FAIL；clone 短号 1f3f874→1f3f875；dirty 0→1 | 报不一致 | 都是 rc=1 AssertionError | KILLED |
| 同上：summary.txt「失败的几种」引的报错原文改一个字 | 报不一致 | rc=1「第 89 行不一样」 | KILLED |

### F2 `docs-r39b.py`（数是不是从证据读的）

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 最终树上干跑 | 内容没变 | rc=0「干跑 6 个文件；已改 0、新加 0、已有 22」 | 基线 |
| 从 `ea2e08fb` 的文档状态带 `--write` | 重出 8996cd52 的六个文档 | rc=0「已写 6 个文件；已改 13、新加 6、已有 0」；六个文件和 `git show 8996cd52:<路径>` 逐字节相同 | KILLED（能重出） |
| 同上，但先把 `demo-public/demo.out` 里 162.7 改成 163.7 | 文档里的数跟着变 | LOG、ACCEPTANCE、PLAN、RELEASE-NOTES 里对应的位置都是 163.7 | 证实数是从证据读的 |
| 最终树上证据改了再带 `--write` | 拒绝 | rc=1「已经有了，但和这一版不一样」 | KILLED |

### F3 `verify-r39.sh`（改了路径的副本）

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| 八个文档从四个旧状态（9cc786c8、53a39d86、69bdfc30、d70740c8）起跑 | 产物逐字节相同 | 四条路都 rc=0，八个文件逐字节相同；从 d70740c8 带 `--strict-first`：前者 已改 15、新加 10、已有 0，后者 已改 13、新加 6、已有 0（和 PR 正文写的一样） | 通过 |
| 改完再干跑 | 内容没变 | rc=0「已改 0、新加 0、已有 22；内容没变的文件 6 个」；带 `--strict-first` 干跑 rc=1（应当是 1） | 通过 |
| m28 逐字节重出 | 动了 0 个文件 | rc=0「干跑：动了 0 个文件」 | 通过 |
| `verify-out/final-sha256.txt` 的八个哈希 | = `git show 8996cd52:<路径> \| sha256sum` 的八个值 | 8/8 相同 | 通过 |
| 收尾 | VERIFY RESULT: PASS | 「VERIFY RESULT: PASS」 | 通过 |

### F4 三个文档守卫（`python3 -B -m pytest -q -p no:cacheprovider` 三个文件）

基线：`34 passed`（product_docs_tables 13、evidence_checksums 5、newcomer 16）。

| 探针 | 预期 | 实际 | 结论 |
|---|---|---|---|
| G1 ACCEPTANCE §4 m28 行多一格 | 拦 | 1 failed（test_every_row_has_the_header_width） | KILLED |
| G2 §4 m28 行的行内代码里放一个没转义的竖线 | 拦 | 1 failed（同上） | KILLED |
| G17 AC-8 主行多一格 | 拦 | 1 failed（同上） | KILLED |
| G14 KNOWN-ISSUES K-079 行多一格 | 拦 | 1 failed（同上） | KILLED |
| G7 幻觉日志 H-218 行多一格 | 拦 | 1 failed（同上） | KILLED |
| G22 PLAN 表格一行多一格 | 拦 | 1 failed（同上） | KILLED |
| G13 ACCEPTANCE「457 条全过」→458 | 拦 | 1 failed（test_the_pytest_line_in_acceptance_matches_what_is_collected） | KILLED |
| G6 幻觉日志分类表「工具误用 77」→76 | 拦 | 1 failed（test_hallucination_log_category_counts_match_rows） | KILLED |
| G9 改证据目录里一个文件（summary.txt 7→9） | 拦 | 1 failed（test_every_manifest_verifies_inside_its_own_directory） | KILLED |
| G11 删证据目录里一个文件 | 拦 | 1 failed（同上） | KILLED |
| G10b 证据目录多一个文件并 `git add` | 拦 | 1 failed（test_no_tracked_evidence_file_is_left_out_of_its_manifest） | KILLED |
| G3 §4 m23 行的目录名改成不存在的 | 应拦？ | 34 passed | **SURVIVED** |
| G4 §4 一行短号 6ba1f245→6ba1f246 | 应拦？ | 34 passed | **SURVIVED** |
| G5 ACCEPTANCE 正文 528.8→529.8 | 应拦？ | 34 passed | **SURVIVED** |
| G21、G20 更新说明 162.7→162.8、「共 218 条」→219 | 应拦？ | 34 passed | **SURVIVED** |
| G19 幻觉日志版本行删一段枚举 | 应拦？ | 34 passed | **SURVIVED** |
| G15 KNOWN-ISSUES 抬头 2026-12-12→2026-12-11 | 应拦？ | 34 passed | **SURVIVED** |
| G8a/b/c PLAN 一条：`- [ ] X`→`- [ ]X`、去掉方括号、`[x]`→`[ ]` | 应拦？ | 34 passed ×3 | **SURVIVED** |
| G24 ACCEPTANCE 要点少一个「- 」；G12 更新说明加粗少一个星号 | 应拦？ | 34 passed ×2 | **SURVIVED** |
| G10a 证据目录多一个没跟踪的文件 | 应拦？ | 34 passed（`git add` 后才拦，见 G10b） | **SURVIVED**（按测试的名字是有意的） |

### F5 三个证据目录 `sha256sum -c --quiet SHA256SUMS`

| 目录 | 文件数（不含 README、SHA256SUMS）/ 清单行数 | 结果 |
|---|---|---|
| m26-clone-source-2026-12-11 | 897 / 898 | rc=0 |
| m27-post-merge-regression-2026-12-11 | 103 / 104 | rc=0 |
| m28-post-merge-71-2026-12-12 | 193 / 194 | rc=0 |

### K-079 驱动重跑（额外做的）

入库的 `patches/k079.sh` 只改路径（沙箱、`k079-server.py`、收尾的 reap），git 2.43.0：rc=0；`summary.txt` 34 行，除时间戳外和入库的逐字节相同；13 个例子的 `stdout.txt`、`stderr.txt`、`rc.txt` 逐字节相同；两份服务器日志相同。我直接查了克隆目录的 `.git/config`：带令牌的 6 种成功例子各 1 行，`http-plain`（地址里本来没有令牌）0 行，和 `summary.txt:19–25` 一致。收尾：自己起的两个服务器按 PID 清掉，18765、18766 两个端口现在没有监听；重跑的沙箱（里面只有假令牌）已删。

---

## 四、核过没问题的

**A 范围**
- `git diff --stat 1f3f874c..8996cd52` → 207 files changed；按顶层目录：docs 3、docs-public 1（`RELEASE-NOTES.md`）、work 203。严格说不是「只有 docs/ 和 work/」，还有 docs-public/ 的 1 个文件，也是文档。
- `git diff --stat 1f3f874c..8996cd52 -- scripts app README.md` → 空。
- `gh pr view 72 --repo CrepuscularIRIS/Hivebot`：OPEN，base main，head `p10-r39-close` = `8996cd52`，2 个提交（ea2e08fb、8996cd52），changedFiles 207。

**B 数（逐个到 m28 原始文件里找）**
- 回测：`pytest-main.txt` 末行「457 passed, 7 subtests passed in 218.91s (0:03:38)」，rc=0；`model-check-main.txt`「pass=15 fail=0」，rc=0。两份的时间（00:03:45、00:07:24）在合并（00:02）之后。
- 演示（`demo-public/demo.out`）：00:32:47–00:41:39，clone 73.29 秒，三遍 162.7、147.1、132.9 秒，整次 528.8 秒，「RESULT: PASS on DS-Bot 0.4.7 × 3（repo 1f3f874…）」，rc=0。（`demo-local/demo.out`）：00:41:40–00:49:36，clone 2.165 秒，三遍 169.1、159.6、129.0 秒，整次 472.9 秒，repo 1f3f874c，rc=0。README 两张分步用时表逐格相同；6 份 `run-N/main-path.txt` 的结论行 repo 都是被测提交；两份 `clone-head.txt` 都是 `1f3f874cb691a007933bcde3d1a4af0c9587f9c3`、porcelain 0 行；`driver.out` 里起跑和结束时 Xvfb 都是 0。
- 「带 FAIL、WARN、注意、失败的行都是 0」：两份 `demo.out`、`demo-log.txt`、`driver.out` 里数都是 0。
- 这个 PR 新加的行里带 a–f 的十六进制短号共 23 个（查的是 work/LOG.md、ACCEPTANCE、KNOWN-ISSUES、幻觉日志、更新说明、PLAN 和 m26、m27、m28 三份 README），`git rev-parse --verify` 都能解析、都不歧义；PR #66/#68/#70/#71 对应合并提交 eadd656d/6ba1f245/5b536066/1f3f874c。
- `git diff --stat 5b536066..1f3f874c -- scripts app` 空；1f3f874c 的树和 9cc786c8 相同；演示脚本最后改于 bbcce844；53a39d86 的提交说明里「那一对错的锚点在两个旧提交里都找不到，现在起不来」1 次、「那一对错的锚点现在起不来」0 次（H-217 的说法对）。
- m27 README 写「共 103 个文件…（104 行）」，实数一致。

**C K-079**
- 假令牌是 `FAKE.token.for-K079`（`k079/summary.txt:1`）。本机 13 个目录我自己数：成功 7（http-plain、http-userinfo、http-userinfo-q、http-query、https-plain-ca、https-userinfo-q-ca、https-query-ca），stdout、stderr 里令牌 0 行，stderr 只有「Cloning into 'clone'...」（24 字节）或 0 字节（带 -q）。失败 6：`http-404`「repository 'http://127.0.0.1:18765/nope.git/' not found」（地址里的 user:令牌 被去掉）；`http-fragment` 报错里片段原样（令牌 1 行）；`http-redirect`「asked for」「redirect」两行都带；`https-query-wrong`「could not read Username for 'https://127.0.0.1:18766'」（查询串没打）；`https-userinfo-noca`「server certificate verification failed」，地址去掉了 userinfo；`https-userinfo-wrong`「Authentication failed for 'https://127.0.0.1:18766/repo.git/'」。
- 真 GitHub 3 个目录（没重跑，只核入库的）：`github-userinfo` rc=0、stderr 1186 字节；`github-userinfo-q` rc=0、stderr 0 字节；`github-query-fake` rc=128、stderr 147 字节，原样带着假令牌。和 `real-summary.txt` 的字节数、rc 一致；`real-summary.txt` 第 5 行「克隆到的提交：1f3f874」和公开仓库那一遍演示 clone 到的一样。
- 「令牌留在克隆目录的 .git/config 里」：证据页里有 `summary.txt:19–25` 驱动自己数的「.git/config 里令牌 1 行」（6 种；http-plain 0 行）；克隆目录没收（LOG:3030 也照实写了）。我重跑时直接查了，对得上。
- 令牌扫描：m28 里没有 `ghp_`、`gho_`、`github_pat_`、`sk-`、JWT、AKIA 开头的串；40 位十六进制只有合并提交号；「x-access-token」只出现在 `k079-real.sh:25–26`（用户名，令牌是 `$TOK` 变量）。这个 PR 的增行里长得像令牌的只有一个 `ghp_NOTAREALSECRET0123456789`（m27 `reviews/recheck-12.md`，引的是 m26 变异测试用的假令牌），是假的。

**D ACCEPTANCE §4 十行**
- 十行的短号都出现在各自 README 里：m19 d8fb3a4、m20 e30948cd、m21 f6c84a93、m22 b73afb84、m23 eadd656d、m24 5127bdde、m25 6ba1f245、m26 d22d100f、m27 5b536066、m28 1f3f874c。「对应的验收项」和各页的一句话结论一致（m21：20 单元通过、卸载还原通过、演示 3 遍不通过；m23：13 步一致、第 07 步是判据读早了；m25、m27：14 步一致；m26：清单九遍）。m22 那页还有演示 3 遍全过，索引只写 AC-5，没说过头。

**E KNOWN-ISSUES**
- K-079 在第 103 行，「三、已经修掉的（留档）」的最后一行。第三列表头「修在」，这一格写「实测关掉，没改脚本（第 39 轮，…k079/）：…」——不是提交号，但同一节早有先例（第 68 行 K-009 的第三格写的是现象说明），放得下；这句话本身把「没改脚本」说清楚了。
- 抬头（第 3 行）「更新到 2026-12-12（第 37 轮、第 38 轮、第 39 轮；…；第 39 轮把 K-079 实测清楚，关掉）」，读得通。三节共 83 行（19 + 20 + 44），编号 1–84 缺 K-045，没有重复；挪动前后总条数不变，文件里没有写死的总条数要跟着改（PLAN:69 的「第 38 轮 83 条」说的是第 38 轮，仍然对）。

**G 话说得实不实**
- 「还没有请复核」都照实写了：PR 正文「只读审查：还没有请」、PLAN:119 未勾、README:3 末句、LOG 和更新说明各一句。
- 「没做的」照实写了：入库的验收清单和 20 单元没重跑；主工作区的全量是带着另一个会话没提交的改动跑的；K-083、K-084 没修。
- 来源写清了（PR 正文「来源」一节；ACCEPTANCE 的「Hivebot（脚本）；被演示的界面、Chief、成员是 DS-Bot 的」）。
- 看过头的地方只有不阻塞第 3 条那两句。

**H 幻觉日志**
- H-217、H-218 都是 8 格。主表 218 行（H-1 到 H-218，连续）；8 格的检查只有 H-83 一行按原始竖线数是 11 个（竖线在行内代码里，这个 PR 没动它）。分类表 31 + 27 + 76 + 77 + 7 = 218，和逐行数出来的一致。版本行的枚举加起来 218（106 + 57 + 25 + 30），「共 218 条」对。版本行只有日期那处不对（必改 2）。

---

## 五、没核的

- 真 GitHub 那 3 种没有重跑（只许 `gh pr view 72`），只核了入库输出之间自洽。
- 全量 pytest、model_check、演示 3 遍没有重跑（规矩不许，机器在跑训练）；只核了输出文件内部自洽和时间先后。
- 48 张截图只看了 3 张（`demo-public/shots/new-bot-1.png`、`result-1.png`、`demo-local/run-2/main-path/shots/04-result.png`）：界面是 DS Bot 0.4.7 的样子，Chief 派活、Recorder-A 建文件、Chief 回报，没有 key 或令牌；其余 45 张没看。
- PR #71 正文里那处更正（「不占提交」）没法核。PR #72 的评论和评审记录没看。
- 「docs-r38o.py 整份重写」（m26 README:757）是过程说法：9cc786c8 里它是 +129/−118、247→258 行，从 diff 核不出「整份」。
- `verify-r39.sh` 和 `k079.sh` 我都是跑的改了路径的副本，原样没跑；`k079-real.sh`（要真令牌）没跑。
- `/home/lingxufeng/bot` 没碰。
