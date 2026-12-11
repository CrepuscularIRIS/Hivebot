#!/usr/bin/env python3
# recheck-2：对 c246752e 新写的判据（fresh-boot.sh A4.1、fresh_boot_evidence.py --work-status、crash-probe.mjs newpart-idle）做变异检查。
# 用法：python3 mut2.py <检出> <输出文件>。只改检出里的三个文件，每项跑完按字节还原。
import os, subprocess, sys, time
R, OUT = os.path.abspath(sys.argv[1]), sys.argv[2]
FB, FE, CP = "scripts/fresh-boot.sh", "scripts/fresh_boot_evidence.py", "work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
TFE, TCP = "scripts/tests/fresh_boot_evidence_test.py", "scripts/tests/crash_probe_test.py"
env = dict(PATH=os.environ["PATH"], HOME=os.environ.get("RH", "/tmp/r38-review3/home"), LANG="C.UTF-8",
           TMPDIR=os.environ.get("RT", "/tmp/r38-review3/tmp"), PYTHONDONTWRITEBYTECODE="1")
ORIG = {p: open(os.path.join(R, p), "rb").read() for p in (FB, FE, CP)}
def rep(old, new):
    def f(t):
        assert t.count(old) == 1, (t.count(old), old[:60])
        return t.replace(old, new)
    return f
MUTS = [
 ("M01", FE, "做完的三个里去掉 failed", rep('WORK_FINISHED = ("done", "failed", "stopped")', 'WORK_FINISHED = ("done", "stopped")'), [TFE]),
 ("M02", FE, "做完的三个里去掉 stopped", rep('WORK_FINISHED = ("done", "failed", "stopped")', 'WORK_FINISHED = ("done", "failed")'), [TFE]),
 ("M03", FE, "只要读到状态就算做完（不看 waiting）", rep('return 0 if status in WORK_FINISHED else 3', 'return 0'), [TFE]),
 ("M04", FE, "读不到也算 0（不说读不到）", rep('        if status is None:\n            return 4\n', ''), [TFE]),
 ("M05", FE, "查的不是 work_ref（换成 work_id）", rep('select status from works where work_ref = ?', 'select status from works where work_id = ?'), [TFE]),
 ("M06", FB, "循环里还在 waiting 就跳出去（条件写反）", rep('[ "$ok" -ne 3 ] && break', '[ "$ok" -eq 3 ] && break'), [TFE]),
 ("M07", FB, "等不到也把这一步判成不过", rep('K-081）";;', 'K-081）"; RC=1;;'), [TFE]),
 ("M08", FB, "只等一次（40 次改成 1 次）", rep('for i in $(seq 1 40); do', 'for i in $(seq 1 1); do'), [TFE]),
 ("M09", FB, "两次之间不等（去掉 sleep 3）", rep('  [ "$ok" -ne 3 ] && break\n  sleep 3\n', '  [ "$ok" -ne 3 ] && break\n'), [TFE]),
 ("M10", CP, "超时那一行不带最后一次返回", rep("out = v ?? 'timeout' + (last ? '（最后一次 new-part 的返回：' + last + '）' : '')", "out = v ?? 'timeout'"), [TCP]),
 ("M11", CP, "超时不设退出码 4", rep("    if (!v) process.exitCode = 4\n    // </newpart-idle>", "    // </newpart-idle>"), [TCP]),
 ("M12", CP, "把 ok:false 也当成成功", rep("""last.includes('"ok":true')""", """last.includes('"ok":')"""), [TCP]),
 ("M13", CP, "到期限也不停（去掉期限那一句）", rep("      if (Date.now() >= end) break\n", ""), [TCP]),
 ("M14", CP, "求值出错时不记下来", rep("} catch (e) { lastPollErr = String(e && e.message ? e.message : e).slice(0, 120) }\n      if (last.includes", "} catch (e) { }\n      if (last.includes"), [TCP]),
 ("M15", CP, "轮询间隔改成 30 秒", rep("const NEWPART_POLL_MS = 3000", "const NEWPART_POLL_MS = 30000"), [TCP]),
 ("M16", CP, "默认超时改成 6 秒", rep("Number(a2 || 60000)", "Number(a2 || 6000)"), [TCP]),
 ("M17", CP, "求值出错时把上一次的返回清掉", rep("} catch (e) { lastPollErr =", "} catch (e) { last = ''; lastPollErr ="), [TCP]),
 ("M18", FE, "库不在时不报、当成读到了", rep('        return None, "no-coordination-db（{} 不存在）".format(db)', '        return "done", None'), [TFE]),
]
def run(tests):
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x" if False else "-q", *tests], cwd=R, env=env, capture_output=True, text=True)
    tail = [l for l in r.stdout.splitlines() if l.strip()][-1:] or ["(no output)"]
    red = [l.split(" ")[1] for l in r.stdout.splitlines() if l.startswith("FAILED")]
    return r.returncode, (tail[0] if tail else ""), red
lines = ["# recheck-2 的变异检查（review-r38b）；对象：c246752e 新写的判据；检出 %s；共 %d 项" % (R[:R.rfind("/")] and os.path.basename(R), len(MUTS))]
k = s = 0
rc0, tail0, _ = run([TFE, TCP]); lines.append("BASELINE rc=%d %s" % (rc0, tail0))
if rc0 != 0:
    lines.append("基线就不过，停"); open(OUT, "w").write("\n".join(lines) + "\n"); sys.exit(1)
for mid, path, what, f, tests in MUTS:
    t0 = time.time(); src = ORIG[path].decode("utf-8")
    try:
        new = f(src)
    except AssertionError as e:
        lines.append("SKIPPED %s %s（锚点对上 %d 处，应 1 处）" % (mid, what, e.args[0][0])); continue
    open(os.path.join(R, path), "wb").write(new.encode("utf-8"))
    try:
        rc, tail, red = run(tests)
    finally:
        open(os.path.join(R, path), "wb").write(ORIG[path])
    v = "KILLED" if rc != 0 else "SURVIVED"; k += v == "KILLED"; s += v == "SURVIVED"
    lines += ["%s %s %s" % (v, mid, what), "         %s in %.1fs" % (tail, time.time() - t0)] + ["           red: " + x for x in red]
    print(lines[-len(red) - 2], flush=True)
lines.append("# 合计 %d 项：KILLED %d，SURVIVED %d" % (len(MUTS), k, s))
open(OUT, "w").write("\n".join(lines) + "\n")
for p, b in ORIG.items():
    assert open(os.path.join(R, p), "rb").read() == b, p
print("restored; git status: %r" % subprocess.run(["git", "-C", R, "status", "--porcelain"], capture_output=True, text=True).stdout)

