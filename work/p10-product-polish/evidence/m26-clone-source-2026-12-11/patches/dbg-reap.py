import os, re, shutil, subprocess, tempfile, textwrap, time, sys
sys.path.insert(0, "/tmp/bot-wt/r38/scripts/tests")
import verdict_rerun_findings_test as V
d = os.path.realpath(tempfile.mkdtemp(prefix="soak-reap-dbg-"))
home = os.path.join(d, "home-fresh"); out = os.path.join(d, "out")
os.makedirs(os.path.join(home, ".ds-bot", "bot")); os.makedirs(out)
for comm in ("MainThread", "node"):
    shutil.copy("/bin/sleep", os.path.join(d, comm))
launcher_src = textwrap.dedent('''
    DSH_HOME="$1/.ds-bot" exec -a "/x/node resources/app/src/host.mjs" "$2/MainThread" 300 &
    echo $! > "$3/engine.pid"
    echo $$ > "$3/launcher.pid"
    exec -a "node /x/engine-host.mjs --home $1 " "$2/node" 300
''').replace("$", chr(36))
p = subprocess.Popen(["setsid", "bash", "-c", launcher_src, "l", home, d, out])
time.sleep(1.5)
leader = int(open(os.path.join(out, "launcher.pid")).read()); own = int(open(os.path.join(out, "engine.pid")).read())
print(subprocess.run(["ps", "-o", "pid=,pgid=,sid=,ppid=,stat=,comm=", "-p", "%d,%d,%d" % (leader, own, p.pid)], capture_output=True, text=True).stdout)
block = V.cut_between(V.SOAK.read_text(encoding="utf-8"), 'echo "== 收引擎 =="', 'echo "== 4/5')
script = 'set -u\nT="$1"; OUT="$2"; REPO="$3"\n. "$REPO/scripts/lib/engine-pids.sh"\n'.replace("$", chr(36)) + block
t0 = time.time()
r = subprocess.run(["bash", "-c", script, "t", d, out, str(V.ROOT)], capture_output=True, text=True, timeout=120)
print("took %.1fs rc=%d" % (time.time() - t0, r.returncode)); print(r.stdout[-600:]); print("STDERR:", r.stderr[-600:])
print(subprocess.run(["ps", "-o", "pid=,pgid=,stat=,comm=", "-p", "%d,%d" % (leader, own)], capture_output=True, text=True).stdout)
for x in (leader, own, p.pid):
    try: os.kill(x, 9)
    except OSError: pass
shutil.rmtree(d, ignore_errors=True)
