#!/usr/bin/env python3
"""第 37 轮第二批实现（开关设置窗、R1 卡片数、R2 等内容、K-074）的变异检查：改一处、跑相关测试、按字节还原（核对 sha256）。
用法：python3 mutate-r37c.py <检出> <输出文件>。要和别的变异脚本前后分开跑。"""
import hashlib, os, subprocess, sys, time

ROOT = sys.argv[1]
OUTF = sys.argv[2]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
WALK = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
T_PAGE = ["scripts/tests/page_wait_test.py"]
T_WALK = ["scripts/tests/verdict_library_test.py"]

NAV = "=== 'Team') ? 'yes' : '')()\" $P >/dev/null 2>&1 || echo \"注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）\"\n"
CLOSE = "=== 'Close settings') ? '' : 'closed')()\" $P >/dev/null 2>&1 || echo \"注意：15 秒内设置窗还没有关（下面照常判）\"\n"
MENU_TAIL = "=== 'Settings') ? 'menu' : '')()\" $P >/dev/null 2>&1 && break\n"

M = [
    ("R30 R1 又回去等左栏就有的「Agent presets」", FOOT, 'page_wait_text 15 "New task default" $P', 'page_wait_text 15 "Agent presets" $P', T_PAGE),
    ("R31 R2 又回去只等标题「Installed plugins」", FOOT, 'page_wait_text 15 "record-keeping plugin" $P', 'page_wait_text 15 "Installed plugins" $P', T_PAGE),
    ("R32 R1 卡片一张都没有也算过", FOOT, 'if [ "${R1CARDS:-0}" -ge 1 ]; then', 'if [ "${R1CARDS:-0}" -ge 0 ]; then', T_PAGE),
    ("R33 R1 的卡片数取错了字段（永远是 0 张）", FOOT, """'s/.*"setDefaultCards":\\([0-9]*\\).*/\\1/p'""", """'s/.*"hasWorkerPreset":\\([0-9]*\\).*/\\1/p'""", T_PAGE),
    ("R34 点了 Settings 之后不等设置窗的左栏", FOOT, NAV, "", T_PAGE),
    ("R35 关设置窗又回去数 1 秒", FOOT, CLOSE, "  sleep 1\n", T_PAGE),
    ("R36 左下角只点一轮，菜单没出来也不再点", FOOT, "  for i in $(seq 1 8); do\n    $P xy 30 827", "  for i in $(seq 1 1); do\n    $P xy 30 827", T_PAGE),
    ("R37 等菜单里的 Settings 不给时间（上限 0 秒）", FOOT, "    page_wait_eval 3 \"(() => ", "    page_wait_eval 0 \"(() => ", T_PAGE),
    ("R38 点 Settings 之前不等菜单出来", FOOT, MENU_TAIL, "    break\n", T_PAGE),
    ("R40 等左栏的 Team 又回去比整个文字（真界面上它带着角标，永远等不到）", FOOT, "trim().split('\\n')[0]).trim() === 'Team'", "trim() === 'Team'", T_PAGE),
    ("R41 等菜单里的 Settings 又回去比整个文字", FOOT, "trim().split('\\n')[0]).trim() === 'Settings'", "trim() === 'Settings'", T_PAGE),
    ("R42 等设置窗关上又回去比整个文字", FOOT, "trim().split('\\n')[0]).trim() === 'Close settings'", "trim() === 'Close settings'", T_PAGE),
    ("R39 走查的收尾在自己没起过应用时也去等全机器的引擎", WALK, '  if [ "$APP_UP" = 1 ]; then\n    [ -n "$(app_pids)" ] && hands close',
     '  if [ "$APP_UP" = 0 ]; then\n    [ -n "$(app_pids)" ] && hands close', T_WALK),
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
