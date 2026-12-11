#!/usr/bin/env python3
"""复核返修时审查者自己的变异检查（在 /tmp/bot-wt/r37-recheck 里改、跑、按字节还原）。
老 5 项（A3、B8、C4、D4、E3）原样重做 + 新 10 项（G1–G10），重点在这次改的三处。"""
import hashlib, json, os, re, subprocess, sys, time
WT = "/tmp/bot-wt/r37-recheck"
OUT = "/tmp/r37-review/mutations2"
os.makedirs(OUT, exist_ok=True)
ENV = dict(os.environ, HOME="/tmp/r37-review/home", TMPDIR="/tmp/r37-review/tmp",
           DBUS_SESSION_BUS_ADDRESS="unix:path=/tmp/r37-review/no-bus")
PW = "scripts/lib/page-wait.sh"
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
WAIT = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-wait.mjs"
SOAK = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak.mjs"
WALK = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
NOTE_TEAM = '|| echo "注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）"'
RESTART = "      if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')\n"
KILLOLD = "      if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }\n"
ROT = "if ((await waitQuiet(chief, 120000, '轮转前等 Chief')) < 0) fail('轮转：轮转前 Chief 120 秒内没有空下来')"
M = [
 ("A3", PW, r'''if [ "$rc" = 0 ] && [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi''', r'''if [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi''', 1, ["page_wait_test"], "老：page_wait_eval 不看探针的退出码，只看输出是不是空的"),
 ("B8", FOOT, NOTE_TEAM, "", 1, ["page_wait_test"], "老：等左栏到上限时那一行「注意」去掉"),
 ("C4", WAIT, "arr.filter((x) => Number.isFinite(x)).sort", "arr.slice().sort", 1, ["soak_wait_test"], "老：median 不过滤非有限的数"),
 ("D4", SOAK, "if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN')", "await startEngine('正常退出之后')", 1, ["soak_wait_test"], "老：重启没起来也不停"),
 ("E3", WALK, 'APP_UP=1\nR="$(hands ready 60000)"', 'R="$(hands ready 60000)"\nAPP_UP=1', 1, ["verdict_library_test"], "老：APP_UP=1 挪到等界面起来之后"),
 ("G1", PW, '  [ "$rc" = 1 ] && return 125\n', '  [ "$rc" != 0 ] && return 125\n', 1, ["page_wait_test"], "新：探针出任何错都回 125（探针自己的退出码丢了）"),
 ("G2", FOOT, 'if [ "$XYRC" != 0 ]; then', 'if [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then', 1, ["page_wait_test"], "新：调用处把「没等到」也当成页面出错（上一遍的第 1 条又回来）"),
 ("G3", FOOT, 'if [ "$XYRC" != 0 ]; then', 'if [ "$XYRC" = 125 ]; then', 1, ["page_wait_test"], "新：调用处只把 125 当出错，探针退出 2、3（超时、连不上）会被说成「找不到」"),
 ("G4", FOOT, 'for i in $(seq 1 8); do', 'for i in $(seq 1 2); do', 1, ["page_wait_test"], "新：左下角菜单只试点 2 轮"),
 ("G5", SOAK, KILLOLD, "      if (!launcherExit) { try { process.kill(launcher.pid, 'SIGKILL') } catch {} }\n", 1, ["soak_wait_test"], "新：清旧 launcher 只杀 launcher 自己、不杀进程组、也不等它退"),
 ("G6", SOAK, ROT, ROT.replace("< 0)", "< 1)"), 1, ["soak_wait_test"], "新：轮转前 Chief 本来就空着（回 0）也记一条不过"),
 ("G7", SOAK, KILLOLD + RESTART, RESTART + KILLOLD, 1, ["soak_wait_test"], "新：没做成之后先起新引擎、再清旧 launcher（顺序反了）"),
 ("G8", SOAK, RESTART, "      if (!(await startEngine('没做成那一步之后'))) { fail('引擎没起来'); return }\n", 1, ["soak_wait_test"], "新：没做成之后引擎拉不起来也接着往下跑"),
 ("G9", SOAK, ROT, ROT.replace("< 0) fail(", "< 0) log("), 1, ["soak_wait_test"], "新：轮转前 Chief 没空下来只打一行日志、不记不过"),
 ("G10", WAIT, ".filter((x) => Number.isFinite(x))", ".filter((x) => x === x)", 1, ["soak_wait_test"], "新：median 只滤掉 NaN、不滤 Infinity"),
]
def head_bytes(path):
    return subprocess.run(["git", "-C", WT, "show", "HEAD:" + path], capture_output=True, check=True).stdout
def run_one(mid, path, old, new, count, tests, desc):
    rec = {"id": mid, "file": path, "desc": desc, "tests": tests}
    full = os.path.join(WT, path)
    head = head_bytes(path)
    cur = open(full, "rb").read()
    if cur != head:
        rec["skipped"] = "工作区里的文件和 HEAD 不一样，先不动"
        return rec
    text = cur.decode("utf-8")
    n = text.count(old)
    if n != count:
        rec["skipped"] = "old 出现 %d 次（期望 %d）" % (n, count)
        return rec
    open(full, "wb").write(text.replace(old, new).encode("utf-8"))
    t0 = time.time()
    try:
        p = subprocess.run(["python3", "-m", "pytest", "-q", "-p", "no:cacheprovider", *["scripts/tests/%s.py" % t for t in tests]],
                           cwd=WT, env=ENV, capture_output=True, text=True, timeout=420)
        out = p.stdout + p.stderr
        rec["rc"] = p.returncode
        rec["last"] = out.strip().splitlines()[-1] if out.strip() else ""
        rec["red"] = sorted(set(re.findall(r"^(?:FAILED|ERROR) (\S+)", out, re.M)))
        open(os.path.join(OUT, mid + ".out"), "w").write(out)
    except subprocess.TimeoutExpired:
        rec["rc"] = "timeout"
        rec["red"] = ["<pytest 超时 420 秒>"]
    finally:
        subprocess.run(["git", "-C", WT, "checkout", "--", path], check=True)
        back = open(full, "rb").read()
        rec["restored"] = (back == head)
        rec["secs"] = round(time.time() - t0, 1)
    return rec
if __name__ == "__main__":
    want = sys.argv[1:]
    res = []
    for m in M:
        if want and m[0] not in want: continue
        r = run_one(*m)
        res.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
    print("MUTDONE", sum(1 for x in res if x.get("rc") not in (0, None)), "red of", len(res))
