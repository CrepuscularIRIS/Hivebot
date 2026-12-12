#!/usr/bin/env python3
"""m29 入库，并写这一页的 README（第 39 轮的日志提交：PR #72 合并之后的回测；复查的结论入 m28）。用法：mk29.py <仓库> [--write]
收进来（原样拷贝；已经有了且内容相同就不动，不同就报错，除非带 --write）：
  /tmp/r39-run/postmerge72/ 的三份输出 -> 本目录；/tmp/r39-run/ 下的驱动、提交说明、PR 正文 -> patches/；日志提交的只读审查结论和任务书 -> reviews/。
README 里的数都从这些文件和 git 里读，不手写；主工作区当时的状态（头、暂存区里的文件数）是定稿时的事实，写死在 MAIN_HEAD、MAIN_STAGED 里。
文件数数本目录里除 README.md 和 SHA256SUMS 之外的文件（定稿时现算）。不带 --write：只报会不会动；这一页已经有了的话，再和重出来的一份逐字节比。"""
import io, os, re, subprocess, sys
R = sys.argv[1].rstrip("/")
WRITE = "--write" in sys.argv
NL, BT = chr(10), chr(96)
FENCE = BT * 3
M29 = "work/p10-product-polish/evidence/m29-post-merge-72-2026-12-12/"
D = R + "/" + M29
MERGE, REVIEWED, BASE = "ed3b560e", "c68f9fb5", "1f3f874c"
MERGED_AT = "2026-12-12 03:48:13（机器时间）"
MAIN_HEAD, MAIN_STAGED = "1f3f874c", 10          # 定稿时主工作区的头、暂存区里另一个会话的文件数
SRC = [("pytest.txt", "/tmp/r39-run/postmerge72/pytest.txt"),
       ("model-check.txt", "/tmp/r39-run/postmerge72/model-check.txt"),
       ("doc-guards.txt", "/tmp/r39-run/postmerge72/doc-guards.txt"),
       ("patches/post-merge72b.sh", "/tmp/r39-run/post-merge72b.sh"),
       ("patches/pr-body-72.md", "/tmp/r39-run/pr-body-72.md"),
       ("patches/mk29.py", "/tmp/r39-run/mk29.py"),
       ("patches/msg-r39log.txt", "/tmp/r39-run/msg-r39log.txt"),
       ("patches/msg-r39log2.txt", "/tmp/r39-run/msg-r39log2.txt"),
       ("reviews/review-4.md", "/tmp/r39-review3/review-4.md"),
       ("reviews/review4-prompt.md", "/tmp/r39-run/review4-prompt.md")]
DESC = {"post-merge72b.sh": "回测的驱动（在合并提交的干净检出上跑）", "pr-body-72.md": "PR #72 合并时的正文（含合并前核对的几行）",
        "mk29.py": "入库和写这一页", "msg-r39log.txt": "日志提交第一个提交的提交说明", "msg-r39log2.txt": "日志提交第二个提交的提交说明"}
REV = {"review-4.md": "日志提交的只读审查结论（review-r39c，在 2fcea2a2 上）", "review4-prompt.md": "它的任务书"}
# docs-r39f.py、verify-r39.sh 只存在 m28 的 patches/ 下（日志提交的只读审查指出重复入库）：这一页用到它们时写 m28 的路径。
changed = []
for dst, src in SRC:
    assert os.path.isfile(src), ("要收的文件不在", src)
    new = io.open(src, "rb").read()
    p = D + dst
    os.makedirs(os.path.dirname(p), exist_ok=True)
    old = io.open(p, "rb").read() if os.path.isfile(p) else None
    if old == new:
        continue
    assert old is None or WRITE, ("已经有了且内容不同", dst)
    changed.append(dst)
    if WRITE:
        io.open(p, "wb").write(new)
if not WRITE and changed:
    print("不带 --write：会动 %d 个文件：%s" % (len(changed), "、".join(changed)))
    sys.exit(1)
print("%s %d 个文件：%s" % ("动了" if WRITE else "一样", len(changed), "、".join(changed) if changed else "无"))

def rd(n): return io.open(D + n, encoding="utf-8").read()
PY, MC, GD = rd("pytest.txt"), rd("model-check.txt"), rd("doc-guards.txt")
m = re.search(r"(\d+) passed, (\d+) subtests passed in ([0-9.]+)s \(([0-9:]+)\)", PY)
assert m and PY.rstrip(NL).endswith("pytest rc=0") and PY.startswith("# 合并提交 " + MERGE), PY[:80]
PYSUM = "%s passed, %s subtests passed in %ss (%s)" % m.groups()
assert re.search(r"^pass=(\d+) fail=(\d+)$", MC, re.M).groups() == ("15", "0") and MC.rstrip(NL).endswith("model_check rc=0")
g = re.search(r"(\d+) passed in ([0-9.]+)s", GD)
assert g and GD.rstrip(NL).endswith("guards rc=0")
GSUM = "%s passed" % g.group(1)
PT = re.search(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", PY).group(1)

def git(*a): return subprocess.check_output(["git", "-C", R] + list(a)).decode("utf-8", "replace").strip()
assert git("rev-parse", "--short=8", MERGE) == MERGE
assert git("rev-parse", MERGE + "^{tree}") == git("rev-parse", REVIEWED + "^{tree}")       # 合并提交的树和审过的那个提交相同
assert git("diff", "--stat", BASE, MERGE, "--", "scripts/lib", "scripts/demo", "app") == ""  # 判据脚本、产品代码没动
NCOMMIT = len(git("log", "--format=%h", BASE + ".." + REVIEWED).splitlines())      # 合并提交的第一个父提交就是 BASE，所以要数分支那一头
assert NCOMMIT == 5, NCOMMIT
ALLF = sorted(os.path.relpath(os.path.join(root, f), D) for root, _, fs in os.walk(D) for f in fs
              if f not in ("README.md", "SHA256SUMS"))
PFL = sorted(x for x in ALLF if x.startswith("patches/"))
assert sorted("patches/" + x for x in DESC) == PFL, PFL
L = []
A = L.append
A("# m29 · 第 39 轮的日志提交：PR #72 合并之后的回测；对第五笔的复查")
A("")
A("**一句话结论**：(1) PR #72（" + str(NCOMMIT) + " 个提交，头 " + BT + REVIEWED + BT + "）合并之后，在合并提交 " + BT + MERGE + BT + " 的干净检出上全量 " + PYSUM + "、" + BT + "model_check" + BT + " pass=15 fail=0、三个文档守卫 " + GSUM + "；"
  "(2) 这一遍没有在主工作区跑：主工作区的暂存区里有另一个会话的 " + str(MAIN_STAGED) + " 个文件，快进脚本按规矩停下，作者没有动它们，所以三项都挪到干净检出上跑（合并提交的树和审过的 " + BT + REVIEWED + BT + " 相同，主工作区快进之后就是这棵树）；"
  "(3) " + BT + REVIEWED + BT + " 的复查（review-r39c）通过：阻塞 0 条、不阻塞 2 条，结论入 m28 的 " + BT + "reviews/" + BT + "；两条不阻塞在这个日志提交里处置。(4) 这个日志提交的第一个提交请过一次只读审查（review-r39c，在 2fcea2a2 上）：不通过，阻塞 1 条（work/LOG.md 里一个文件名写错）、记录不阻塞 1 条（两份脚本重复入库），在第二个提交里处置；处置之后还没有请复核。几样读数都是作者跑的；基座 DS-Bot 0.4.7，产品代码、判据脚本没动。")
A("")
A("## 主工作区全量、model_check、文档守卫（改在合并提交的干净检出上跑）")
A("")
A("- 为什么不在主工作区跑：PR #72 合并之后，主工作区（main，头 " + BT + MAIN_HEAD + BT + "）的暂存区里有另一个会话的 " + str(MAIN_STAGED) + " 个文件（CLAUDE.md、work/LOG.md、PLAN.md、classroom/ 下 7 个）。快进脚本 ff-main.py 遇到暂存区非空会停（它打印的一句是「主工作区的暂存区里有东西，停。」），这是有意的：那是另一个会话暂存的改动，不是这个会话的，不能动。")
A("- 被测的提交：" + BT + MERGE + BT + "（PR #72 的合并提交）；" + BT + "git rev-parse " + MERGE + "^{tree}" + BT + " 和 " + BT + REVIEWED + "^{tree}" + BT + " 相同（复查通过的就是它）；游离检出 /tmp/bot-wt/r39m，跑之前 " + BT + "git status --porcelain" + BT + " 为空，起跑时间 " + PT + "（输出文件第一行还带着当时的负载）。")
A("- 读数：全量 " + PYSUM + "（" + BT + "pytest.txt" + BT + "）；" + BT + "model_check" + BT + " pass=15 fail=0（" + BT + "model-check.txt" + BT + "）；三个文档守卫 " + GSUM + "（" + BT + "doc-guards.txt" + BT + "）。三个文件末尾各自的 rc 行都是 0。")
A("- " + BT + "scripts/lib" + BT + "、" + BT + "scripts/demo" + BT + "、" + BT + "app" + BT + " 相对 " + BT + BASE + BT + " 的改动为空（脚本里核过），所以入库的验收清单、20 单元、演示没有重跑；演示 3 遍这一轮在合并前的 " + BT + BASE + BT + " 的干净检出上跑过（m28）。")
A("- 驱动的一个毛病，照实记：post-merge72b.sh 的最后一行引号写坏了，三项检查都跑完之后脚本以 2 退出，最后那行「检出是否干净」没有打出来；作者事后手动核过检出是干净的（" + BT + "git status --porcelain" + BT + " 0 行）。三项结果不受影响，各自在输出文件里带着 rc 行。")
A("- 主工作区写这一页的时候还停在 " + BT + MAIN_HEAD + BT + "，等那个会话的暂存区清了再快进。")
A("")
A("## 对第五笔的复查")
A("")
A("review-r39c 在 " + BT + REVIEWED + BT + " 上只核第三次复核 2 条阻塞、6 条不阻塞的处置和第五笔自己新写的行：通过，阻塞 0 条、记录不阻塞 2 条。上次 2 条阻塞都落地；6 条不阻塞 5 条落地，1 条（docs-r39d.py 开头说明那一句）是有意不改、改用记录。它重算过的和 5 个探针的结果都在结论里（m28 的 " + BT + "reviews/recheck-1.md" + BT + "、任务书 " + BT + "reviews/recheck1-prompt.md" + BT + "）。两条不阻塞——m28 的 README 里 " + BT + "verify-r39.sh" + BT + " 还写着「核对四个文档脚本」；「两处小话」的括号里只列了一处——在 m28 的 README 里改掉（mk28.py），没有再请复核。")
A("")
A("## 合并")
A("")
A("- 合并前核对（记在 PR #72 的正文里，" + BT + "patches/pr-body-72.md" + BT + "）：PR 的头是 " + BT + REVIEWED + "a9af0e9fde5ea873397712e5acca2623" + BT + "、MERGEABLE、CLEAN；复核用的检出在同一个提交上、" + BT + "git status --porcelain" + BT + " 0 行。")
A("- " + BT + "gh pr merge 72 --merge" + BT + "：" + MERGED_AT + "，合并提交 " + BT + MERGE + BT + "；PR #72 一共 " + str(NCOMMIT) + " 个提交（ea2e08fb、8996cd52、4dd590b5、b85a11c3、" + REVIEWED + "）。")
A("")
A("## 没做的")
A("")
A("- 入库的验收清单、20 单元、演示没有重跑：判据脚本和被测产品都没变（演示 3 遍见 m28）。")
A("- 主工作区还没有快进（见上）。")
A("- K-083、K-084、K-085 记着没修。")
A("")
A("## 文件表（" + str(len(ALLF)) + " 个文件，另有本页和 SHA256SUMS）")
A("")
A("| 文件 | 是什么 |")
A("|---|---|")
A("| pytest.txt | 全量的输出；第一行写被测的提交、检出的路径、起跑的时间和负载 |")
A("| model-check.txt | model_check 的输出（15 项逐项的 ok 和 rc） |")
A("| doc-guards.txt | 三个文档守卫的输出 |")
A("| patches/ | " + "；".join(k + "（" + DESC[k] + "）" for k in sorted(DESC)) + " |")
RFL = sorted(x for x in ALLF if x.startswith("reviews/"))
assert sorted("reviews/" + x for x in REV) == RFL, RFL
A("| reviews/ | " + "；".join(k + "（" + REV[k] + "）" for k in sorted(REV)) + " |")
A("")
A("## 复现")
A("")
A(FENCE + "bash")
A("# 回测（在合并提交的干净检出上；输出写 /tmp/r39-run/postmerge72）")
A("bash patches/post-merge72b.sh " + MERGE)
A("# 重出这一页要 /tmp/r39-run（回测的原件、驱动、提交说明）和 /tmp/r39-review3（复查的结论）在；回测当时用的检出是 /tmp/bot-wt/r39m")
A("# 入库并重写这一页（不带 --write 只核对：这一页能逐字节重出）")
A("python3 patches/mk29.py <仓库> --write")
A("# m28 那一页（复查的结论入它的 reviews/、两条不阻塞的处置）由 m28 的 patches/mk28.py 写；")
A("# 各份文档由 m28 的 patches/docs-r39a.py 到 docs-r39f.py 一个接一个跑，核对用 m28 的 patches/verify-r39.sh。")
A(FENCE)
A("")
A("这一页由 " + BT + "patches/mk29.py" + BT + " 写：数从输出文件和 git 里读，不手写。")
A("")
A("## 只读审查")
A("")
A("日志提交的第一个提交（2fcea2a2）请了一次只读审查（review-r39c；只审那一个提交）：不通过，阻塞合并 1 条、记录不阻塞 1 条；结论和任务书在 " + BT + "reviews/review-4.md" + BT + "、" + BT + "reviews/review4-prompt.md" + BT + "。阻塞的：work/LOG.md 第 39 轮「复查」那一段把复查结论的文件名写成 review-1.md（那是第一次复核的结论），应为 recheck-1.md。不阻塞的：docs-r39f.py、verify-r39.sh 在 m28、m29 的 patches/ 下各存一份。它重算过的数和事实都对得上，上一轮复查的两条不阻塞都落地（结论文件里列了）。处置（第二个提交）：改那一个词，docs-r39f.py 加一道自查（新段落里写的复核文件对着目录核）；m29 不再存那两份脚本。处置之后的这个提交（3f4d5fab）请了复查，通过（review-r39c；阻塞 0 条、不阻塞 1 条，不阻塞的那一条是自查只核文件名、不核目录；结论和任务书入 m30 的 reviews 目录）。对第五笔 " + BT + REVIEWED + BT + " 的复查结论在 m28 的 " + BT + "reviews/recheck-1.md" + BT + "。")
text = NL.join(L) + NL
for t in (MERGE, REVIEWED, BASE, "0.4.7", PYSUM):
    assert t in text, t
for name in re.findall(BT + "patches/([A-Za-z0-9_.-]+)" + BT, text):
    assert os.path.isfile(D + "patches/" + name), ("这一页里写在反引号里的 patches/ 路径不在", name)
for name in re.findall(BT + "reviews/([A-Za-z0-9_.-]+)" + BT, text):
    where = D if name in REV else R + "/work/p10-product-polish/evidence/m28-post-merge-71-2026-12-12/"     # 不在 m29 的，就是写着「m28 的」那几个
    assert os.path.isfile(where + "reviews/" + name), ("这一页里写在反引号里的 reviews/ 路径不在", name)
cur = io.open(D + "README.md", encoding="utf-8").read() if os.path.exists(D + "README.md") else None
if cur == text:
    print("这一页和重出来的一样（%d 行，%d 个文件）" % (len(L), len(ALLF)))
else:
    print("这一页%s（%d 行，%d 个文件）" % ("写了" if WRITE else "和重出来的不一样", len(L), len(ALLF)))
    if not WRITE:
        sys.exit(1)
    io.open(D + "README.md", "w", encoding="utf-8").write(text)
