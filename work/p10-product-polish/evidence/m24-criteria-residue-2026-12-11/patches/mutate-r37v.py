#!/usr/bin/env python3
"""第 37 轮复核之后补的变异检查（复核记录写的是通过、不阻塞 5 条，但它读错了一处：K-076 的调用处没改完；它后来更正，应是必改 1 条）：复核存活的 3 项（它的 G2、G3、G7）改写成现在的写法，加上同一处的另外几项。
被测：界面三处核对里前两处读的调用处（fix-g1b.py 之后）和 20 单元判据「没做成那一步之后」的两行顺序。
用法：python3 mutate-r37v.py <检出> <输出文件>。要和别的变异脚本前后分开跑。"""
import hashlib, os, subprocess, sys, time

ROOT = sys.argv[1]
OUTF = sys.argv[2]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
SDIR = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/"
SOAK = SDIR + "soak.mjs"
T_PAGE = ["scripts/tests/page_wait_test.py"]
T_SOAK = ["scripts/tests/soak_wait_test.py"]

R1 = '  if [ "$XYRC" -gt 1 ]; then'
R2 = '    if [ "$XYBC" -gt 1 ]; then'
R3 = '      if [ "$R3RC" != 0 ]; then'
RESTART = "      if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')\n"
KILLOLD = "      if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }\n"

M = [
    ("V01 读成员行：退出码不是 0 就算页面出错（返修 3a851ca0 时的写法，1 被说成「页面出错」）", FOOT, R1, '  if [ "$XYRC" != 0 ]; then', T_PAGE),
    ("V02 读成员行：只有 125 才算出错（复核的 G3；超时 3、no page 2 被说成「找不到」）", FOOT, R1, '  if [ "$XYRC" = 125 ]; then', T_PAGE),
    ("V03 读成员行：不是 0 或者输出是空的都算页面出错（复核的 G2）", FOOT, R1, '  if [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then', T_PAGE),
    ("V04 读下拉：退出码不是 0 就算页面出错", FOOT, R2, '    if [ "$XYBC" != 0 ]; then', T_PAGE),
    ("V05 读下拉：只有 125 才算出错", FOOT, R2, '    if [ "$XYBC" = 125 ]; then', T_PAGE),
    ("V06 读选项：只有 125 才算出错（探针退出 2、3 被说成选项里没有）", FOOT, R3, '      if [ "$R3RC" = 125 ]; then', T_PAGE),
    ("V07 没做成之后先起新引擎、再清旧 launcher（复核的 G7）", SOAK, KILLOLD + RESTART, RESTART + KILLOLD, T_SOAK),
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
