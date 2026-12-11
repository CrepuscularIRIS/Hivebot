#!/usr/bin/env python3
"""第 37 轮（K-069 到 K-073）这一轮改动的变异检查：改一处、跑相关测试、按字节还原（核对 sha256）。
用法：python3 mutate-r37.py <检出> <输出文件> [只跑名字带这个子串的项]
和审查者的 45 项（mutate-reviewer-r37.py）、上一轮的 24 项（mutate-mine-r37.py）前后分开跑，不要在同一个检出上同时跑。"""
import hashlib, os, subprocess, sys, time

ROOT = sys.argv[1]
OUTF = sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
SOAK_DIR = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/"
MP_DIR = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/"
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
T_SOAK = ["scripts/tests/soak_wait_test.py"]
T_TITLE = ["scripts/tests/mp_group_title_test.py", "scripts/tests/main_path_evidence_test.py"]
T_ENGINE = ["scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]
T_PAGE = ["scripts/tests/page_wait_test.py"]
WAIT_R2 = 'page_wait_text 15 "Installed plugins" $P || echo "注意：15 秒内 Plugins 页的文字还没有出现（下面照常判）"   # 底栏的插头 = Plugins\n'
WAIT_R1 = 'page_wait_text 15 "Agent presets" $P || echo "注意：15 秒内预设页的文字还没有出现（下面照常判）"'

# (名字, 文件, 旧串, 新串, 要跑的测试)
M = [
    ("R01 soak 没等到 worker 开工还是照样中断（只打日志）", SOAK_DIR + "soak.mjs",
     "if (rec.busyMs < 0) { fail('单元 ' + i + '：150 秒内 worker 没有开新一轮，没有中断'); return }",
     "if (rec.busyMs < 0) log('  单元 ' + i + '：150 秒没等到 worker 开新一轮，照样中断')", T_SOAK),
    ("R02 soak 正常退出、崩溃没做成也接着往下走", SOAK_DIR + "soak.mjs",
     "    if (!stopped) { fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）'); return }\n", "", T_SOAK),
    ("R03 soak 收尾时会话尾没加载出来也不让单元不过", SOAK_DIR + "soak.mjs",
     "!rec.leftoverPaused && rec.tailsAtEnd", "!rec.leftoverPaused", T_SOAK),
    ("R04 soak「后半段有没有变慢」的后一半不取中位数（取最后一个）", SOAK_DIR + "soak.mjs",
     "const first = median(normal.slice(0, half)), last = median(normal.slice(-half))",
     "const first = median(normal.slice(0, half)), last = normal[normal.length - 1]", T_SOAK),
    ("R05 soak 汇总的中位数又回去取时间顺序的中间一个", SOAK_DIR + "soak.mjs",
     "ms(median(normal))", "ms(normal[Math.floor(normal.length / 2)] || 0)", T_SOAK),
    ("R07 median 不排序", SOAK_DIR + "soak-wait.mjs", ".sort((p, q) => p - q)", "", T_SOAK),
    ("R08 median 偶数个不取中间两个的平均", SOAK_DIR + "soak-wait.mjs",
     "return n ? (n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2) : 0", "return n ? a[Math.floor(n / 2)] : 0", T_SOAK),
    ("R10 soak-20 收引擎那一行又回去数启动器", SOAK_DIR + "soak-20.sh",
     'ENGINES="$(engine_pids)"', """ENGINES="$(pgrep -f '[e]ngine-host[.]mjs')\"""", T_ENGINE),
    ("R11 soak-20 取 engine_pids 的库不带守卫", SOAK_DIR + "soak-20.sh",
     '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || {', '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; {', T_ENGINE),
    ("R12 page-wait 没读到（空的）也算等到了", "scripts/lib/page-wait.sh",
     'case "$PAGE_TEXT" in *"$needle"*) return 0 ;; esac', 'case "$PAGE_TEXT" in *"$needle"*|"") return 0 ;; esac', T_PAGE),
    ("R13 page-wait 只读一次就下结论", "scripts/lib/page-wait.sh",
     'while [ $((SECONDS - t0)) -lt "$limit" ]; do', 'for _ in 1; do', T_PAGE),
    ("R14 page-wait 到上限也没等到却返回 0", "scripts/lib/page-wait.sh", "  return 1\n}", "  return 0\n}", T_PAGE),
    ("R15 page-wait 两次读之间等 5 秒", "scripts/lib/page-wait.sh",
     'case "$PAGE_TEXT" in *"$needle"*) return 0 ;; esac\n    sleep 0.5\n', 'case "$PAGE_TEXT" in *"$needle"*) return 0 ;; esac\n    sleep 5\n', T_PAGE),
    ("R16 界面核对读 Plugins 页之前不再等页面文字", FOOT,
     '; page_wait_text 15 "record-keeping plugin" $P || echo "注意：15 秒内 Plugins 页还没有画出我们那一行（下面照常判）"', '', T_PAGE),
    ("R17 界面核对读预设页之前不再等页面文字", FOOT,
     '; page_wait_text 15 "New task default" $P || echo "注意：15 秒内预设页的卡片还没有画出来（下面照常判）"', '', T_PAGE),
    ("R18 界面核对取 page-wait 的库不带守卫", FOOT,
     'declare -F page_wait_text >/dev/null && declare -F page_wait_eval >/dev/null || {', '{', T_PAGE),
    ("R19 走查脚本把基线的默认群名加回来", MP_DIR + "main-path-walk.sh",
     "shot 03-group.png\n", '[ -n "$GROUP" ] || GROUP="You, Chief, $BOT"\nshot 03-group.png\n', T_TITLE),
    ("R20 走查脚本没读到标题时又说「交给会话证据脚本自己认」", MP_DIR + "main-path-walk.sh",
     "；走查到这里就停，不带着猜的群名去找证据\"; fi", "；群名交给会话证据脚本自己认\"; fi", T_TITLE),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def run_tests(tests):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x", *tests],
                       cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=900)
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    return r.returncode, (lines[-1] if lines else "")


def main():
    rows = []
    killed = survived = skipped = 0
    for name, rel, old, new, tests in M:
        if ONLY and ONLY not in name:
            continue
        path = os.path.join(ROOT, rel)
        orig = open(path, "rb").read()
        h0 = sha(orig)
        text = orig.decode("utf-8")
        n = text.count(old)
        if n != 1:
            rows.append((name, "SKIPPED(old 出现 %d 次)" % n, ""))
            skipped += 1
            print(rows[-1], flush=True)
            continue
        t0 = time.time()
        try:
            open(path, "wb").write(text.replace(old, new).encode("utf-8"))
            rc, tail = run_tests(tests)
        finally:
            open(path, "wb").write(orig)
        back = sha(open(path, "rb").read())
        assert back == h0, "还原后字节不一样：" + rel
        verdict = "KILLED" if rc != 0 else "SURVIVED"
        if verdict == "KILLED":
            killed += 1
        else:
            survived += 1
        rows.append((name, verdict, "%.1fs %s" % (time.time() - t0, tail)))
        print(rows[-1], flush=True)
    st = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    with open(OUTF, "w", encoding="utf-8") as f:
        f.write("检出 %s\n" % head)
        for name, v, tail in rows:
            f.write("%-24s %s  [%s]\n" % (v, name, tail))
        f.write("合计：变红 %d，存活 %d，锚点过期跳过 %d\n" % (killed, survived, skipped))
        f.write("跑完之后 git status --porcelain：%s\n" % (st.strip() or "（干净）"))
    print("DONE killed=%d survived=%d skipped=%d; git status: %r" % (killed, survived, skipped, st.strip()))


if __name__ == "__main__":
    main()
