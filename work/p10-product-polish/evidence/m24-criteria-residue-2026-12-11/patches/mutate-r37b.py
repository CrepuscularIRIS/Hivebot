#!/usr/bin/env python3
"""第 37 轮 K-073 后半（page_wait_eval + R3 三处读）的变异检查：改一处、跑相关测试、按字节还原（核对 sha256）。
用法：python3 mutate-r37b.py <检出> <输出文件>。要和别的变异脚本前后分开跑。"""
import hashlib, os, subprocess, sys, time

ROOT = sys.argv[1]
OUTF = sys.argv[2]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
LIB = "scripts/lib/page-wait.sh"
T_PAGE = ["scripts/tests/page_wait_test.py"]

M = [
    ("R21 page_wait_eval 求出来是空串也算有", LIB,
     'if [ "$rc" = 0 ] && [ -n "$out" ]; then printf', 'if [ "$rc" = 0 ]; then printf', T_PAGE),
    ("R22 page_wait_eval 探针一直出错也报成「找不到」的 1", LIB,
     '  [ "$rc" = 0 ] && return 1\n  return "$rc"\n', '  return 1\n', T_PAGE),
    ("R23 page_wait_eval 探针错一次就不等了", LIB,
     '    rc=$?\n    if [ "$rc" = 0 ] && [ -n "$out" ]', '    rc=$?\n    [ "$rc" != 0 ] && break\n    if [ "$rc" = 0 ] && [ -n "$out" ]', T_PAGE),
    ("R24 界面核对点完成员行又回去等固定秒数", FOOT,
     "  else $P xy $XYR >/dev/null   # 点开成员 Bot 的详情；下面读到下拉那颗钮才算（最多等 15 秒，K-073）\n",
     "  else $P xy $XYR >/dev/null; sleep 2.5\n", T_PAGE),
    ("R25 界面核对点开下拉又回去等固定秒数", FOOT,
     "    else $P xy $XYB >/dev/null   # 点开下拉；下一行等到选项画出来（最多等 15 秒，K-073）\n"
     "    page_wait_eval 15 \"(() => { const o = [...document.querySelectorAll('[role=option],[role=menuitem],[role=menuitemradio]')]"
     ".filter(e => e.getClientRects().length > 0); return o.length ? 'open' : '' })()\" $P >/dev/null 2>&1   # 等下拉的选项画出来再读\n",
     "    else $P xy $XYB >/dev/null; sleep 1.5\n", T_PAGE),
    ("R26 读 Team 页成员行又回去只读一次", FOOT, 'XYR="$(page_wait_eval 15 "', 'XYR="$($P eval "', T_PAGE),
    ("R27 读 Bot 详情里的下拉又回去只读一次", FOOT, 'XYB="$(page_wait_eval 15 "', 'XYB="$($P eval "', T_PAGE),
    ("R28 等下拉选项的那一行不看选项有没有画出来就说画好了", FOOT, "return o.length ? 'open' : '' })()", "return 'open' })()", T_PAGE),
    ("R29 界面核对取 page-wait 的库不带守卫", FOOT,
     'declare -F page_wait_text >/dev/null && declare -F page_wait_eval >/dev/null || {', '{', T_PAGE),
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
        killed += verdict == "KILLED"
        survived += verdict == "SURVIVED"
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
