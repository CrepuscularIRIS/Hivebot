# PR #72（第 39 轮）只读审查 · 第 3 份（只审 b85a11c3）

被审的提交：`b85a11c3`（上一个提交 `4dd590b5`；和 main 的 merge-base 是 `1f3f874c`）。检出 `/tmp/bot-wt/r39-review3` 游离在 `b85a11c3`，审前、审后 `git status --porcelain` 都是 0 行。

## 结论：**不通过**

阻塞合并 2 条，记录不阻塞 6 条。第二次复核的 3 条必改都落地了；5 条不阻塞里 3 条落地、2 条落了一部分。不通过的原因是这一笔自己又写错两处：一句说做了而其实没做（和第二次复核必改 1 是同一类），一处把清单写成了列表。

下面 M28 指 `work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12`。探针都在拷贝 `/tmp/r39-review3/tmp/probe` 里做（证据目录只读链接），一共 12 个。

## 一、阻塞合并（2 条）

### 阻塞 1 · 写着「§4 另两行的短号也改成 8 位」，那两行没改
- **文件:行号**：`docs-public/RELEASE-NOTES.md:4`（末句「两条新守卫收紧；§4 另两行的短号也改成 8 位。」）、`work/LOG.md:3044`（「不阻塞：§4 另两行（m1-clean-install、m5-demo）的短号也改成 8 位；」）。生成这两句的是 `M28/patches/docs-r39d.py:129`、`:274`。
- **事实**：`docs/product/ACCEPTANCE.md:131` 还是 `repo 88e63db；`，`:133` 还是 `repo 62ac381；`，都是 7 位，这一笔没碰。
- **证据**：
  - `git diff -U0 4dd590b5 b85a11c3 -- docs/product/ACCEPTANCE.md | grep '^@@'` → 只有 `@@ -104 +104 @@`。
  - `git show b85a11c3:docs/product/ACCEPTANCE.md | grep -E '^\| `m[0-9]' | grep -o -E 'repo [0-9a-f]+' | awk '{print length($2)}' | sort | uniq -c` → `2 7`、`19 8`（4dd590b5 上相同）。
  - 同一个脚本说的是反的：`docs-r39d.py:231` 注释「照旧不改」，`:234` 断言 `l.count("repo " + s7 + "；") == 1`；提交说明写「照旧」；`work/LOG.md:3040` 写「第二次复核之后也没改」。LOG 的 3040、3044 两段互相矛盾。
  - 这两行也不该改成 8 位：那一页里只有 7 位（m1-clean-install 里 `88e63db` 开头的串 4 处、m5-demo 里 `62ac381` 开头的 21 处，都是 7 位）。探针 3：把 :131 写成 `88e63db2`，守卫红（「短号 88e63db2 在那一页里找不到」）。
- **建议**：`docs-r39d.py:129`、`:274` 改成「那两行照旧是 7 位（那一页里只有 7 位）」，重出 LOG 和更新说明。

### 阻塞 2 · mk28.py 把清单本身写进了文件表，写的不是行数
- **文件:行号**：`M28/patches/mk28.py:275`（`"逐例清单是 " + str(NLIST) + " 行"`）；产物 `M28/README.md:126`。
- **事实**：K-079 那一行文件表里，「逐例清单是」后面是 1,438 个字符的 Python 列表（14 个串，带引号），后面才接「行、只有 13 行不同」。「14 行」这个数没写出来。4dd590b5 上这一处是「是 14 行」。
- **证据**：`grep -E '^\| k079/ \|' M28/README.md | awk '{print length($0)}'` → 1682；行里是 `…逐例清单是 ["http-plain               rc=0  令牌：出 0 行…`。数本身没错：`mk28.py:155–157` 断言 14、13、末两行相同；我从 `k079/summary.txt` 另数也是 14 行、13 个不同、第 16、17 行相同。
- 这一行格子数没坏（3 个竖线），列表里没有令牌。
- **建议**：`str(NLIST)` 改成 `len(NLIST)`，带 `--write` 重出这一页和 SHA256SUMS。

## 二、记录不阻塞（6 条）

1. **「四处都写明是哪四处」说过头**。`work/LOG.md:3044`、提交说明、H-220 的处置栏都这么写。实际点名的是三处（`KNOWN-ISSUES.md:104`、`PLAN.md:110`、`work/LOG.md:3032`）；`M28/README.md:70` 的「没测的」没有「四处」两个字，也没点名。五项清单四处相同（脚本逐处取出来比过）。
2. **K-085 第二格对「令牌只在用户名位」说得不准**。`KNOWN-ISSUES.md:30` 第二格「后三种以后改了跑 git 的方式（不用 env -i，或者读了用户的配置）才会成为问题」。第三种（令牌在用户名位）是靠 `clone_kind` 归到「带着用户名或令牌」、失败时不收报错挡住的（`scripts/lib/clone-source.sh:22`），和怎么起 git 没关系；改的是失败时收不收报错。第一格对三种的说明是对的。
3. **ACCEPTANCE 和测试文件头注释把索引守卫说得比实际宽**。`ACCEPTANCE.md:104`、`product_docs_tables_test.py:6` 写「每一行里的提交短号和版本号」；代码只查第三格（`:208` `for name, _, version in rows`）。m17 行第二格的 `f8dafa22`、m8 和 m11 两行第二格的 `0.4.9` 都不查。探针 2（第二格改成 `f8dafa23`）照过。`work/LOG.md:3044` 写的「那一格里」是准的。
4. **全是数字的短号不查，概括里没提**。`:215–216` 有意跳过；探针 1（m28 行换成 `1234567`）照过。提交说明、LOG、ACCEPTANCE 写的是「所有像提交短号的串」。
5. **`work/LOG.md:3044` 的「（K-084）」指路不准**。K-084（`KNOWN-ISSUES.md:29`）记的是范围测试没钉住 PLAN 和更新说明真的被查；「正文里的数、版本行的枚举、抬头日期、PLAN 的勾选、加粗、没跟踪的多余文件」这六个探针没有对应的 K 条目。
6. **两处小话**。`docs-r39d.py:4` 的说明写「前两段里说过头的四句话当场改掉」，实际改了三段五句（`:162`、`:163`、`:164–167`）。`work/LOG.md:3044`「三处小话改掉」：改了两处，第三处（docs-r39c.py 重复的 import 和 S5）是留着没改，后半句自己说明了。

## 三、第二次复核 3 条必改、5 条不阻塞的处置

| 条 | 落没落地 | 在哪、依据 |
|---|---|---|
| 必改 1（K-079 行没改） | 落地 | `KNOWN-ISSUES.md:104` 的清单补齐；`RELEASE-NOTES.md:9` 改成指向 K-079、K-085；`work/LOG.md:3032、3040` 和 `:3038` 的「12 个探针」改成实情。四处清单都是 SSH 的地址；真 HTTPS 上认查询串令牌的网关；git 2.43.0 以外的版本；submodule；K-085 的四种。说过头的一句见不阻塞 1 |
| 必改 2（K-055 两条数法） | 落地 | `KNOWN-ISSUES.md:25`。四个数重算相同：`git grep -I -n -F '/home/lingxufeng/bot' 8996cd52 -- scripts work/p10-product-polish/evidence` 只算 .sh/.py/.mjs 和没有扩展名的 → 61 行、59 个文件；`git grep -I -n -F '/home/lingxufeng' 8996cd52 -- …` 什么文本文件都算 → 313 行、195 个文件；411f5e83 按登记的数法 → 23 行、21 个文件（和 m15 的 `reviews/acceptance-3-verdict.md:53` 的数法一致） |
| 必改 3（K-085 两种情形） | 落地 | `KNOWN-ISSUES.md:30`：只留重定向那一种；另两种写成「到不了 git」；修法一栏去掉了 GIT_TRACE。`PLAN.md:110`、`M28/README.md:3` 改成「只有服务器重定向那一种」。代码对得上：`scripts/demo/demo-run.sh:94–99`（clone 在 `:111`）、m1 的 `scripts/ac1-lib.sh:29–34`（clone 在 `ac1-walk.sh:41`）都是 `env -i HOME=<新目录> PATH=/usr/bin:/bin … bash --noprofile --norc`；`k079/http-redirect/stderr.txt` 里「asked for」「redirect」两行都带着令牌。见不阻塞 2 |
| 不阻塞 1（短号「统一成 8 位」） | 落了一部分 | `work/LOG.md:3040`、`RELEASE-NOTES.md:4` 前半、提交说明改成了实情；可新写的两句又说改了（阻塞 1） |
| 不阻塞 2（mk28.py 自查、README 小话） | 落了一部分 | `README.md:108` 改成「正文和文件表里」；自查扩到文件表三行（`mk28.py:311–317`），探针 11、12 把 `summary.txt`、`review-2.md` 改错都报错；行数改成从 summary.txt 数了，写出去的却是列表（阻塞 2） |
| 不阻塞 3（索引守卫松） | 落地 | 收紧后第二次复核的 7 个探针都拦（I8b 是按代码和那一页推的，没单独跑）；概括有两处比实际宽（不阻塞 3、4） |
| 不阻塞 4（日期守卫） | 落地 | 取所有以日期开头的二级标题里最大的（`:230`、`:235`）；仍只比到日 |
| 不阻塞 5（三处小话） | 落地 | `RELEASE-NOTES.md:3`、`work/LOG.md:3038`（review-1.md 的表里 SURVIVED 是 13 个，G10a 注明有意）；docs-r39c.py 的 `:10–11`、`:20`、`:93` 原样留着，`RELEASE-NOTES.md:9` 写明 |

## 四、两条守卫现在查什么、不查什么

读的是 `scripts/tests/product_docs_tables_test.py`。

- **索引守卫**（`:200–222`）：目录要在；**第三格**里 7 到 40 位、至少带一个 a–f 的十六进制串，按前缀在那一页的文件里找得到（那一页里的不能更短）；第三格里所有 x.y.z 要在那一页找得到（子串匹配）。读的范围是 README.md 加那一页目录下其余 .md、.txt（3 MiB 以内），不进 reviews/、tdd/ 两个子目录（`:73–93`；patches/ 里的提交说明、别的子目录都算）。不查：前两格、文件名、全是数字的短号、.md/.txt 以外的文件。
- **日期守卫**（`:224–236`）：版本行恰好一行；work/LOG.md 里所有 `## 20YY-MM-DD` 开头的二级标题取最大的日期，不许晚于「本表覆盖到」的那一天。不查：一、三级标题，不带日期的标题，同一天里更晚的轮次，版本行的枚举。
- 提交说明、`work/LOG.md:3044` 写的「查什么、不查什么」和代码一致；「所有像提交短号的串」「每一行里的」两处比实际宽（不阻塞 3、4）。

| 探针（拷贝里做） | 结果 |
|---|---|
| 基线，不变异 | 2 passed |
| 1 索引：m28 行第三格换成全是数字的 1234567 | passed（不查） |
| 2 索引：m17 行第二格 f8dafa22 → f8dafa23 | passed（只查第三格） |
| 3 索引：m1-clean-install 行 88e63db → 88e63db2 | failed「短号 88e63db2 在那一页里找不到」 |
| 4 索引：m28 行 → 6ba1f245（只在 reviews/、tdd/ 里） | failed（I5 在 b85a11c3 的文档上仍红） |
| 5 索引：m2-idle-look 行文件名 047 → 048 | passed（不查文件名，照实记着） |
| 6 索引：m28 行 1f3f874c 缩成 1f3f874 | passed（索引里短于那一页，按设计放行） |
| 7 日期：work/LOG.md 中间插 `## 2026-12-13 第 40 轮` | failed（取最大的，不是最后一个） |
| 8 日期：末尾加三级标题 `### 2026-12-13 第 40 轮` | passed（只认二级） |
| 9 日期：末尾加 `## 2026-12-12 第 40 轮（当晚 23:59）` | passed（只比到日，照实记着） |
| 10 日期：版本行改回 2026-12-11 凌晨 | failed |
| 11 mk28.py 自查（复刻 `:311–317` 对着 README 拷贝）：k079 行 summary.txt → summry.txt | 报错「文件名不在」 |
| 12 同上：reviews 行 review-2.md → review-2x.md | 报错「文件名不在」 |

入库的 `tdd/tdd-19.txt` 读了：七个探针（I5、I6、I7、I9、I10、I14、D4）旧守卫都过、新守卫都红，基线 2 passed；`green-19.txt` 2 passed；`guard-19.txt` 36 passed。`tdd-19.sh` 没重跑。

## 五、核过没问题的

- **范围**：`git diff --stat 4dd590b5..b85a11c3` → 19 个文件（docs 3、docs-public 1、scripts/tests 1、work 14：LOG、PLAN、m28 的 12 个）。`git diff --stat 1f3f874c..b85a11c3 -- scripts app README.md` → 只有 `product_docs_tables_test.py`（+87）。判据脚本、产品代码、安装器没动。
- **三个文档守卫**（检出里，HOME、TMPDIR 设在 /tmp/r39-review3 下）：`36 passed in 2.28s`，rc=0（15 + 5 + 16）。`pytest --collect-only -q scripts/tests` → 459。
- **K-055 的四个数**：见第三节必改 2。
- **K-085 引的事实**：`git grep -n -E 'git +clone' b85a11c3 -- scripts m1 的 scripts/` 里真跑 clone 的只有那两处；`k079.sh:37` 的重定向那一种地址自带 `?token=`，服务器 301 到另一个带令牌的地址（`k079-server.py:5`、`:46`）。
- **幻觉日志**：主表 220 行，H-1 到 H-220 连续；逐行数出来 误操作 7、事实记错 33、结论下早了 27、判据写错 76、工具误用 77，合计 220，和分类表相同。版本行只有 1 行，「覆盖到 2026-12-12 凌晨」，枚举末尾多了「第二次复核之后一条」；枚举里写明的条数加起来 114（上一版 113 加 1）。H-220 在 `:248`，9 个竖线，事实记错。
- **m28 的数**：除 README.md、SHA256SUMS 外 209 个文件；git 跟踪 211 个；SHA256SUMS 210 行；`sha256sum -c --quiet` 没有输出。文件表 patches/ 一行 18 个名字和目录里的 18 个相同。写在反引号里的 `k079/` 路径 3 个，都在。
- **提交说明**：和 `M28/patches/msg-r39d.txt` 逐行相同（只差末尾换行）。「docs-r39d 已改 12、新加 2」按代码数得出一样（K-085 那一行从 d70740c8 起算走 reline，算「已改」），没有跑。
- **凭证和个人路径**：这一笔新增的行里像令牌的只有 1 处，在 `M28/reviews/review-2.md:191`，是复核者引的假令牌；带 userinfo 的地址 0；40 位的十六进制只有 4dd590b5 的全号。`M28/README.md` 里个人路径 0 处；新带进来的只在 `docs-r39d.py:112、115`（K-055 自己的主题）和两份原样收的复核材料里。

## 六、没核的

- `verify-r39.sh`、`mk28.py`（不带 --write）、`docs-r39d.py` 的干跑、`tdd-19.sh` 都没有重跑：mk28.py 会跑 `git status` 并读作者的 /tmp 下的目录，verify-r39.sh 会调 `mk27readme2.py` 往作者的 /tmp/r38-run 里写，规矩也只许跑三个文档守卫。所以「四条路逐字节相同」「再干跑六个文件内容没变」「这一页能逐字节重出」只读了代码，没有复现。
- K-085 的服务器重定向那一种没有实测；只对着代码和 K-079 的近亲推。
- PR #72 的正文、评论、评审记录没看；`gh pr view` 没跑。
- 「结论 02:37 送到」只对上 `/tmp/r39-review2/review-2.md` 的修改时间是 02:36:53。
- 48 张截图、真 GitHub 那 3 种没看。全量 pytest、model_check、验收清单、20 单元、演示没有跑（规矩不许）。
