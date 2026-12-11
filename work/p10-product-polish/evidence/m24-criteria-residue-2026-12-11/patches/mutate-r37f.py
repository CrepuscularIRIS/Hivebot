#!/usr/bin/env python3
"""第 37 轮只读审查返修（3a851ca0）的变异检查：审查者存活的 5 项（A3、B8、C4、D4、E3）各对应一项，加上这一轮新改的三处的写法。
另外三项是老批次里写法变了、锚点过期了的检查的新写法（第一批 R02「没做成也接着往下走」→ F09；第二批 R22「探针一直出错也报成找不到」→ F16；第三批 R37「等菜单不给时间」→ F15）。
用法：python3 mutate-r37f.py <检出> <输出文件>。要和别的变异脚本前后分开跑。"""
import hashlib, os, subprocess, sys, time

ROOT = sys.argv[1]
OUTF = sys.argv[2]
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
WALK = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
LIB = "scripts/lib/page-wait.sh"
SDIR = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/"
SOAK = SDIR + "soak.mjs"
WAIT = SDIR + "soak-wait.mjs"
T_PAGE = ["scripts/tests/page_wait_test.py"]
T_WALK = ["scripts/tests/verdict_library_test.py"]
T_SOAK = ["scripts/tests/soak_wait_test.py"]

NAV = "=== 'Team') ? 'yes' : '')()\" $P >/dev/null 2>&1 || echo \"注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）\"\n"
CLOSE = "=== 'Close settings') ? '' : 'closed')()\" $P >/dev/null 2>&1 || echo \"注意：15 秒内设置窗还没有关（下面照常判）\"\n"
RESTART = "      if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')\n"
KILLOLD = "      if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }\n"

M = [
    ("F01 page_wait_eval 出错那一次的输出也算有（审查者的 A3）", LIB, 'if [ "$rc" = 0 ] && [ -n "$out" ]; then', 'if [ -n "$out" ]; then', T_PAGE),
    ("F02 探针自己退出 1 时不回 125（又和「没等到」分不开）", LIB, '  [ "$rc" = 1 ] && return 125\n', '', T_PAGE),
    ("F03 等不到设置窗左栏时那一行「注意」去掉（审查者的 B8）", FOOT, NAV, "", T_PAGE),
    ("F04 等不到设置窗关上时那一行「注意」去掉", FOOT, CLOSE, "", T_PAGE),
    ("F05 等菜单的上限又回到 3 秒", FOOT, 'page_wait_eval 8 "(() =>', 'page_wait_eval 3 "(() =>', T_PAGE),
    ("F06 median 不过滤非有限数（审查者的 C4）", WAIT, '.filter((x) => Number.isFinite(x))', '', T_SOAK),
    ("F07 没做成那一步之后不把引擎拉起来", SOAK, RESTART, '', T_SOAK),
    ("F08 没做成那一步之后不清旧的 launcher", SOAK, KILLOLD, '', T_SOAK),
    ("F09 没做成那一步之后接着测中断之后的事（去掉 return）", SOAK, RESTART + "      return\n", RESTART, T_SOAK),
    ("F10 没做成那一步不记不过", SOAK,
     "      fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）')\n", '', T_SOAK),
    ("F11 重启没起来也不停（审查者的 D4）", SOAK, "if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN')",
     "await startEngine('正常退出之后')", T_SOAK),
    ("F12 轮转前等 Chief 空下来的结果又没人接", SOAK,
     "if ((await waitQuiet(chief, 120000, '轮转前等 Chief')) < 0) fail('轮转：轮转前 Chief 120 秒内没有空下来')",
     "await waitQuiet(chief, 120000, '轮转前等 Chief')", T_SOAK),
    ("F13 APP_UP=1 挪到「等应用就绪」之后（审查者的 E3）", WALK, 'APP_UP=1\nR="$(hands ready 60000)"\n', 'R="$(hands ready 60000)"\nAPP_UP=1\n', T_WALK),
    ("F14 APP_UP 一开始就是 1", WALK, 'XVFB_MINE=0; APP_UP=0\n', 'XVFB_MINE=0; APP_UP=1\n', T_WALK),
    ("F15 等菜单里的 Settings 不给时间（上限 0 秒；第三批 R37 的新写法）", FOOT, "    page_wait_eval 8 \"(() => ", "    page_wait_eval 0 \"(() => ", T_PAGE),
    ("F16 page_wait_eval 探针一直出错也报成「找不到」的 1（第二批 R22 的新写法）", LIB, '  return "$rc"\n', '  return 1\n', T_PAGE),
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

