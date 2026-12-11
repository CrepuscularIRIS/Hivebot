#!/usr/bin/env python3
"""第三遍：审查者自己的变异检查（在 /tmp/bot-wt/r37-recheck2 里改、跑、按字节还原）。
G2、G3、G7 按现在的写法重做 + 新 10 项（N1–N9 里去掉和 V 批重复的），重点在调用处三处判断和「先清后起」的顺序。"""
import hashlib, json, os, re, subprocess, sys, time
WT = "/tmp/bot-wt/r37-recheck2"
OUT = "/tmp/r37-review/mutations3"
os.makedirs(OUT, exist_ok=True)
ENV = dict(os.environ, HOME="/tmp/r37-review/home", TMPDIR="/tmp/r37-review/tmp",
           DBUS_SESSION_BUS_ADDRESS="unix:path=/tmp/r37-review/no-bus")
PW = "scripts/lib/page-wait.sh"
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
SOAK = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak.mjs"
S1 = '  if [ "$XYRC" -gt 1 ]; then'
S1B = '  elif [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then'
S2 = '    if [ "$XYBC" -gt 1 ]; then'
S3 = '      if [ "$R3RC" != 0 ]; then'
RESTART = "      if (!(await startEngine('没做成那一步之后'))) throw new Error('ENGINE_DOWN')\n"
KILLOLD = "      if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {}; await waitLauncherExit(5000) }\n"
FAILL = "      fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）')\n"
M = [
 ("G2-now", FOOT, S1, '  if [ "$XYRC" != 0 ] || [ -z "$XYR" ]; then', 1, ["page_wait_test"], "G2 按现在的写法：退出码不是 0 或输出为空都算页面出错"),
 ("G3-now", FOOT, S1, '  if [ "$XYRC" = 125 ]; then', 1, ["page_wait_test"], "G3 按现在的写法：只有 125 才算出错"),
 ("G7", SOAK, KILLOLD + RESTART, RESTART + KILLOLD, 1, ["soak_wait_test"], "G7：先起新引擎、再清旧 launcher"),
 ("N1", FOOT, S2, '    if [ "$XYBC" -gt 2 ]; then', 1, ["page_wait_test"], "读下拉：no page（退 2）被说成「找不到」"),
 ("N2", FOOT, S1, '  if [ "$XYRC" -gt 125 ]; then', 1, ["page_wait_test"], "读成员行：命令找不到（127）被说成「找不到」"),
 ("N4", FOOT, S3, '      if [ "$R3RC" -gt 1 ]; then', 1, ["page_wait_test"], "读选项：探针自己退 1 不算出错，掉到按内容判"),
 ("N5", FOOT, S3, '      if false; then', 1, ["page_wait_test"], "读选项：出错那一支整个不要"),
 ("N6", SOAK, KILLOLD + RESTART + "      return\n", RESTART + "      return\n" + KILLOLD, 1, ["soak_wait_test"], "清旧 launcher 挪到 return 之后（走不到）"),
 ("N7", SOAK, KILLOLD + RESTART, "      if (!launcherExit) { try { process.kill(-launcher.pid, 'SIGKILL') } catch {} }\n" + RESTART + "      await waitLauncherExit(5000)\n", 1, ["soak_wait_test"], "等旧 launcher 退出挪到起新引擎之后"),
 ("N8", SOAK, FAILL + KILLOLD + RESTART, RESTART + FAILL + KILLOLD, 1, ["soak_wait_test"], "先起新引擎、再记不过、再清旧 launcher"),
 ("N9", PW, '  [ "$rc" = 1 ] && return 125\n', '', 1, ["page_wait_test"], "库函数：探针自己退 1 不再回 125"),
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
