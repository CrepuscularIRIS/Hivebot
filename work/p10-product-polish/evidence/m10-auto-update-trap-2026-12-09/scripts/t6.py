#!/usr/bin/env python3
"""T6（p10 第 24 轮，2026-12-09）：auto-update.sh 真机验证，外加「被自动更新换过之后安装器怎么说」。
这台机器没有 libfuse2：用 APPIMAGE_EXTRACT_AND_RUN=1 代替挂载（和 T3/T4/T5 一样）。全程只用 /tmp/r24/t6 下的 home，不碰真实 home。"""
import hashlib, os, pathlib, re, shutil, subprocess, time

T = pathlib.Path("/tmp/r24/t6"); H = T / "home"; W = pathlib.Path("/tmp/bot-wt/r24")
GH = "/home/lingxufeng/bot/work/p10-product-polish/evidence/m9-first-run-2026-12-09/scripts/gh.mjs"
DISP, PORT = ":95", "9446"
APP = "DS-Bot-0.4.7-linux-x86_64.AppImage"; NEW = "DS-Bot-0.4.9-linux-x86_64.AppImage"
OFF = '{\n  "autoUpdate": false\n}\n'; ON = '{\n  "autoUpdate": true\n}\n'
PREF = pathlib.Path(".config/DS Bot/update-prefs.json")
LOG = T / "timeline.log"; CHECKS = []; started_xvfb = False

def say(msg):
    line = time.strftime("%H:%M:%S") + "  " + msg
    print(line, flush=True)
    LOG.open("a", encoding="utf-8").write(line + chr(10))

def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok)))
    say(("OK   " if ok else "FAIL ") + name + ("：" + str(detail) if detail else ""))
    return bool(ok)

def user_env():
    return {"HOME": str(H), "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "DISPLAY": DISP, "TMPDIR": str(H / "tmp"),
            "XDG_RUNTIME_DIR": str(H / "run"), "DBUS_SESSION_BUS_ADDRESS": "unix:path=" + str(H / "run" / "no-bus"),
            "XDG_SESSION_TYPE": "x11"}

def pids(pattern):
    r = subprocess.run(["pgrep", "-u", str(os.getuid()), "-f", pattern], capture_output=True, text=True)
    return [p for p in r.stdout.split() if p]

def apps(): return pids("^" + str(H) + "/.*(squashfs-root|appimage_extracted_[0-9a-f]+)/dsbot( |$)")
def engines(): return pids("^" + str(H) + "/.*resources/app/src/host[.]mjs")

def gh(*args):
    try:
        return subprocess.run(["node", GH, PORT, *args], capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timeout")

def page_text():
    return gh("text", "-", "8000").stdout

def images():
    out = []
    for f in sorted(H.glob("*.AppImage")):
        h = hashlib.sha256()
        with f.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""): h.update(chunk)
        out.append(f.name + " " + str(f.stat().st_size) + " " + h.hexdigest()[:16])
    return "；".join(out) or "（没有 AppImage）"

def pending():
    d = H / ".cache/dsbot-updater/pending"
    return sum(f.stat().st_size for f in d.glob("*") if f.is_file()) if d.is_dir() else 0

def ulog():
    out = []
    for f in (H / ".config/DS Bot/logs").glob("*.log"):
        out += [l.rstrip()[:220] for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if "pdate" in l]
    return out

def tool(action):
    return subprocess.run(["bash", str(W / "scripts/dsbot-provision/auto-update.sh"), action, str(H)],
                       capture_output=True, text=True, timeout=60, env=user_env())

def pref(): return (H / PREF).read_text(encoding="utf-8") if (H / PREF).exists() else None

def launch(n):
    out = (T / ("launch-%d.log" % n)).open("w")
    subprocess.Popen(["bash", "--noprofile", "--norc", "-c",
                       'exec env APPIMAGE_EXTRACT_AND_RUN=1 "$HOME/' + APP + '" --remote-debugging-port=' + PORT],
                      env=user_env(), stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)

def wait_page(limit):
    t0 = time.time()
    while time.time() - t0 < limit:
        if "127.0.0.1" in gh("pages").stdout: return int(time.time() - t0)
        time.sleep(1)
    return -1

def wait_engines(limit):
    t0 = time.time()
    while time.time() - t0 < limit:
        if engines(): return int(time.time() - t0)
        time.sleep(1)
    return -1

def wait_gone(limit=120):
    t0 = time.time()
    while time.time() - t0 < limit:
        if not apps() and not engines(): return int(time.time() - t0)
        time.sleep(0.5)
    return -1

def state():
    t = page_text().replace(chr(10), " ")
    m = re.search(r"DS Bot [0-9.]+ is out|has finished downloading[^;]*|Restart now", t)
    return (m.group(0)[:60] if m else "无更新框") + "  下载目录=" + str(pending())

def monitor(limit, shot=None):
    t0 = time.time(); last = None; seen = set()
    while time.time() - t0 <= limit:
        s = state()
        if s != last: say("[T+%ds] %s" % (int(time.time() - t0), s)); last = s; seen.add(s)
        if shot and "finished downloading" in s:
            gh("shot", "-", str(shot)); return True, seen
        time.sleep(3)
    if shot: gh("shot", "-", str(shot))
    return False, seen

def main():
    shutil.rmtree(T, ignore_errors=True)
    for d in (H / "tmp", H / "run", T / "shots"): d.mkdir(parents=True)
    os.chmod(T, 0o700)
    shutil.copy("/tmp/bot-demo-047/" + APP, H / APP); os.chmod(H / APP, 0o755)
    global started_xvfb
    if not pids("^Xvfb " + DISP + "( |$)"):
        subprocess.Popen(["Xvfb", DISP, "-screen", "0", "1320x860x24"], stdin=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        started_xvfb = True; time.sleep(1)
    say("== 开头：home 里的 AppImage：" + images())
    r = tool("status"); check("C1 全新的 home：status 报开着、没有偏好文件、没有已下载的更新", r.returncode == 0 and "Automatic updates: on" in r.stdout and "已下载的更新：没有" in r.stdout and pref() is None, r.stdout.replace(chr(10), " | "))
    r = tool("off"); check("C2 off 之后文件与 DS-Bot 自己写的格式相同", r.returncode == 0 and pref() == OFF, (r.stdout + r.stderr).replace(chr(10), " | ")[:200])
    r = tool("status"); check("C2b status 报已关", "Automatic updates: off" in r.stdout)
    say("== 第一次启动（已关自动更新；APPIMAGE_EXTRACT_AND_RUN=1 代替 FUSE）")
    launch(1); w = wait_page(120)
    if not check("C3 窗口出来", w >= 0, "%d 秒" % w): return finish()
    say("引擎出现：" + str(wait_engines(90)) + " 秒后"); time.sleep(2)
    gh("click", "-", "Turn all off"); time.sleep(1); gh("click", "-", "Continue")
    r1 = tool("on"); r2 = tool("off")
    check("C4 运行中改不了：on 和 off 都被拒（退出码 1），文件原样", r1.returncode == 1 and r2.returncode == 1 and "正在这个 home 上运行" in r1.stderr and pref() == OFF, (r1.stderr.strip())[:160])
    got, seen = monitor(180, T / "shots/t6-01-off-after-180s.png")
    check("C5 关着的时候 180 秒内没有更新框、没有下载", not got and pending() == 0 and not any("is out" in s or "finished" in s for s in seen), "; ".join(sorted(seen))[:200])
    gh("close"); g = wait_gone()
    check("C6 退出退净、AppImage 原样、日志里没有下载/安装更新的行", g >= 0 and [f.name for f in H.glob("*.AppImage")] == [APP] and images().endswith("9b6162a6e42b1505") and not any("ownload" in l or "install" in l.lower() for l in ulog()), images() + " | " + " ; ".join(ulog())[:200])
    say("日志里和更新有关的行（%d）：%s" % (len(ulog()), " ; ".join(ulog())[:300]))
    r = tool("on"); check("C7 on 之后重新打开（文件写 true）", r.returncode == 0 and pref() == ON and "Automatic updates: on" in tool("status").stdout)
    say("== 第二次启动（重新打开自动更新）")
    launch(2); w = wait_page(120)
    if not check("C8 窗口出来", w >= 0, "%d 秒" % w): return finish()
    time.sleep(2); gh("click", "-", "Turn all off"); time.sleep(1); gh("click", "-", "Continue")
    t0 = time.time(); got, seen = monitor(240, T / "shots/t6-02-downloaded-again.png")
    check("C9 重新打开后它又自动下载了（出现 has finished downloading）", got, "%d 秒；下载目录 %d 字节" % (int(time.time() - t0), pending()))
    (H / PREF).write_text(OFF, encoding="utf-8")
    say("实验：它运行着、已下载的时候，绕过脚本把偏好文件改成 off，然后退出")
    gh("close"); g = wait_gone(); time.sleep(5)
    names = [f.name for f in H.glob("*.AppImage")]
    say("观察：退出后 home 里的 AppImage：" + images() + "；偏好文件现在：" + repr(pref()))
    say("日志：" + " ; ".join(ulog())[-400:])
    check("C10 退出后 AppImage 被换成了 0.4.9、0.4.7 的文件没了（和 T3 一致）", names == [NEW], names)
    say("== 被换过之后：安装器照 README 里写的旧文件名去指")
    r = subprocess.run(["bash", str(W / "scripts/dsbot-provision/provision.sh"), str(H), "--appimage", str(H / APP)], capture_output=True, text=True, timeout=120, env=user_env())
    say(r.stderr.strip())
    check("C11 安装器说明同一目录里有一份新版本、并给出两条出路", r.returncode == 2 and "FAIL: --appimage 文件不存在" in r.stderr and "DS-Bot-0.4.9-linux-x86_64.AppImage" in r.stderr and "auto-update.sh off" in r.stderr and "--allow-unverified" in r.stderr)
    r = subprocess.run(["bash", str(W / "scripts/dsbot-provision/provision.sh"), str(H), "--appimage", str(H / NEW)], capture_output=True, text=True, timeout=300, env=user_env())
    say(r.stderr.strip()[:600])
    check("C12 换成新文件名：版本门槛照旧拦下，并指到「自动更新」", r.returncode == 2 and "还没验证过" in r.stderr and "自动更新" in r.stderr)
    r = tool("status"); say("status：" + r.stdout.replace(chr(10), " | "))
    return finish()

def finish():
    if apps() or engines():
        gh("close"); say("收尾：退出用了 " + str(wait_gone()) + " 秒")
    if started_xvfb:
        subprocess.run(["python3", "/home/lingxufeng/bot/scripts/bot-reap", *pids("^Xvfb " + DISP + "( |$)")], capture_output=True)
    ok = sum(1 for _, o in CHECKS if o)
    say("进程：app=%d engines=%d" % (len(apps()), len(engines())))
    say("RESULT: %s on T6（%d/%d）" % ("PASS" if ok == len(CHECKS) and CHECKS else "FAIL", ok, len(CHECKS)))

if __name__ == "__main__":
    try: main()
    except Exception as e:
        say("ABORTED：%r" % (e,)); finish()