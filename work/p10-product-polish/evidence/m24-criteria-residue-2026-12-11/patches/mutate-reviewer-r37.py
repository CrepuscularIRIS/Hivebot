#!/usr/bin/env python3
"""review-r36 的 45 项变异（第 37 轮的副本：只把 S11、S17 两处过期的锚点换成本轮改完之后的原文，其余没动）。
原说明：在检出里改一处、跑相关测试、按字节还原（核对 sha256），结果写到输出文件。
用法：python3 mut.py <检出> <输出文件> [只跑名字带这个子串的项]"""
import hashlib, os, subprocess, sys, time

ROOT = sys.argv[1]
OUTF = sys.argv[2]
ONLY = sys.argv[3] if len(sys.argv) > 3 else ""
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
SOAK_DIR = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/"
MP_DIR = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/"
T_SOAK = ["scripts/tests/soak_wait_test.py"]
T_TITLE = ["scripts/tests/mp_group_title_test.py", "scripts/tests/main_path_evidence_test.py"]
T_ENGINE = ["scripts/tests/engine_pids_test.py", "scripts/tests/verdict_rerun_findings_test.py"]

REPLIED_LINE = "if (calm >= 3 && (replied || (ran && shown))) return"
WAITTAILS_UNIT = "  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) { fail('单元 ' + i + '：30 秒内 Chief 或 worker 的会话尾没加载出来'); return }\n"
BASELINE_BLOCK = WAITTAILS_UNIT + """  const v0 = await state()
  if (!v0) { fail('单元 ' + i + '：读不到状态'); return }
  const file = path.join(WS, 'soak-' + i + '.txt')
  rmSync(file, { force: true })
  const w0 = lastTurn(v0, worker.id), c0 = lastTurn(v0, chief)
"""
BASELINE_MOVED = """  const v0 = await state()
  if (!v0) { fail('单元 ' + i + '：读不到状态'); return }
  const w0 = lastTurn(v0, worker.id), c0 = lastTurn(v0, chief)
  if ((await waitTails(state, [chief, worker.id], 30000)) < 0) { fail('单元 ' + i + '：30 秒内 Chief 或 worker 的会话尾没加载出来'); return }
  const file = path.join(WS, 'soak-' + i + '.txt')
  rmSync(file, { force: true })
"""
DEMO_GUARD = '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "demo-run.sh：取不到 scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }'
WALK_GUARD = '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null; declare -F engine_pids >/dev/null || { echo "main-path-walk.sh：取不到 scripts/lib/engine-pids.sh，或者里面没有 engine_pids 函数。HIVEBOT_REPO 指对了吗？" >&2; exit 2; }'
COMM_CASE = '    case "$(ps -o comm= -p "$p" 2>/dev/null)" in node|MainThread) printf \'%s \' "$p" ;; esac'
PS_COMM = '"$(ps -o comm= -p "$p" 2>/dev/null)"'
WRAP_COUNT = '''                if after and ev.get("type") == "assistant/message":
                    replies += 1
'''
WRAP_NOSILENT = '''                if after and ev.get("type") == "assistant/message":
                    if " ".join(fbe._assistant_texts(ev)).strip() not in ("[PASS]",):
                        replies += 1
'''

# (名字, 文件, 旧串, 新串, 要跑的测试)
M = [
    # ---- soak-wait.mjs / soak.mjs（作者做过 24 项；这里挑边角和它的清单里没有的）----
    ("S1 tailReady 要求 lastAt>0（空会话不算加载出来）", SOAK_DIR + "soak-wait.mjs",
     "export const tailReady = (v, id) => botOf(v, id).lastAt !== undefined",
     "export const tailReady = (v, id) => botOf(v, id).lastAt !== undefined && botOf(v, id).lastAt > 0", T_SOAK),
    ("S2 turnOf 加载出来的空会话回 undefined（不是 0）", SOAK_DIR + "soak-wait.mjs",
     "return Number.isFinite(n) ? n : 0 }",
     "return Number.isFinite(n) ? n : undefined }", T_SOAK),
    ("S3 waitReplied 的 replied 用 >=（同一条旧回话也算新）", SOAK_DIR + "soak-wait.mjs",
     "const replied = replyAt(v, id) > (Number(before && before.replyAt) || 0)",
     "const replied = replyAt(v, id) >= (Number(before && before.replyAt) || 0)", T_SOAK),
    ("S4 waitReplied 连着 2 次空闲就收工（不是 3 次）", SOAK_DIR + "soak-wait.mjs",
     REPLIED_LINE, REPLIED_LINE.replace("calm >= 3", "calm >= 2"), T_SOAK),
    ("S5 waitReplied 去掉「干过活且末条换了」这一种", SOAK_DIR + "soak-wait.mjs",
     REPLIED_LINE, "if (calm >= 3 && replied) return", T_SOAK),
    ("S6 waitReplied 去掉 ran（末条换了就收工）", SOAK_DIR + "soak-wait.mjs",
     REPLIED_LINE, "if (calm >= 3 && (replied || shown)) return", T_SOAK),
    ("S7 waitIdle 连着 1 次空闲就算（不是 2 次）", SOAK_DIR + "soak-wait.mjs",
     "if (calm >= 2) return now() - t0 }",
     "if (calm >= 1) return now() - t0 }", T_SOAK),
    ("S8 waitTurn 用 >=（第 0 轮也算开了新一轮）", SOAK_DIR + "soak-wait.mjs",
     "if (turn !== undefined && turn > turn0) return now() - t0",
     "if (turn !== undefined && turn >= turn0) return now() - t0", T_SOAK),
    ("S9 waitTails 只要有一个 Bot 的会话尾到了就收工", SOAK_DIR + "soak-wait.mjs",
     "if (v && ids.every((id) => tailReady(v, id))) return now() - t0",
     "if (v && ids.some((id) => tailReady(v, id))) return now() - t0", T_SOAK),
    ("S10 soak.mjs 暖场前等空闲放回 60 秒", SOAK_DIR + "soak.mjs",
     "await waitQuiet(chief, 120000, '暖场前')", "await waitQuiet(chief, 60000, '暖场前')", T_SOAK),
    ("S11 soak.mjs 去掉单元收尾那次 waitTails", SOAK_DIR + "soak.mjs",
     "  rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0",
     "  rec.tailsAtEnd = true", T_SOAK),
    ("S12 soak.mjs 暖场不再要求 replied", SOAK_DIR + "soak.mjs",
     "if (warmed.ms < 0 || !warmed.replied || !/PONG/i.test(warmed.preview)) {",
     "if (warmed.ms < 0 || !/PONG/i.test(warmed.preview)) {", T_SOAK),
    ("S13 soak.mjs 等回话放回 90 秒", SOAK_DIR + "soak.mjs",
     "await waitReplied(state, chief, before, 180000)", "await waitReplied(state, chief, before, 90000)", T_SOAK),
    ("S14 soak.mjs 暖场的 before 不记 lastBotAt（记成 0）", SOAK_DIR + "soak.mjs",
     "const before = { replyAt: replyAt(b0, chief), preview: String(b0.preview || '') }",
     "const before = { replyAt: 0, preview: String(b0.preview || '') }", T_SOAK),
    ("S15 soak.mjs 单元里先记起点、再等会话尾（顺序对调）", SOAK_DIR + "soak.mjs",
     BASELINE_BLOCK, BASELINE_MOVED, T_SOAK),
    ("S16 soak.mjs 暖场去掉开头的 waitTails", SOAK_DIR + "soak.mjs",
     "  if ((await waitTails(state, [chief], 30000)) < 0) { fail('暖场：30 秒内 Chief 的会话尾没加载出来（latestTurn 和 preview 一直没有值）'); log('RESULT: FAIL (1)'); process.exit(2) }\n",
     "", T_SOAK),
    ("S17 soak.mjs 暖场前不再等 Chief 空下来", SOAK_DIR + "soak.mjs",
     "if ((await waitQuiet(chief, 120000, '暖场前')) < 0) { fail('暖场：Chief 120 秒内没有空下来'); log('RESULT: FAIL (1)'); process.exit(2) }\n", "await waitQuiet(chief, 120000, '暖场前')\n", T_SOAK),
    # ---- mp-title.mjs / mp-hands.mjs / main-path-walk.sh / mp_evidence.py ----
    ("T1 isGroupTitle 不看成员名", MP_DIR + "mp-title.mjs",
     "return s.startsWith('You, ') && members.every((m) => s.indexOf(m) > 0)",
     "return s.startsWith('You, ')", T_TITLE),
    ("T2 settleTitle 第一读不等异步函数", MP_DIR + "mp-title.mjs",
     "let seen = stripTitle(await read()), reads = 1", "let seen = stripTitle(read()), reads = 1", T_TITLE),
    ("T3 stripTitle 少去掉一个破折号", MP_DIR + "mp-title.mjs",
     ".replace(/ — DS Bot$/, '')", ".replace(/ DS Bot$/, '')", T_TITLE),
    ("T4 settleTitle 两次读之间不等", MP_DIR + "mp-title.mjs",
     "    await pause(150)\n", "    await pause(0)\n", T_TITLE),
    ("T5 settleTitle 只读一次就下结论", MP_DIR + "mp-title.mjs",
     "while (!isGroupTitle(seen, members) && now() - t0 < leftMs) {",
     "while (false && !isGroupTitle(seen, members) && now() - t0 < leftMs) {", T_TITLE),
    ("T6 mp-hands 等标题不给剩余时间（用整个 ms）", MP_DIR + "mp-hands.mjs",
     "Math.max(0, ms - (Date.now() - t0))", "ms", T_TITLE),
    ("T7 mp-hands 没等到标题不记 why", MP_DIR + "mp-hands.mjs",
     "if (!st.title) { o.titleSeen = st.seen; o.why = 'window title is not the new group' }",
     "if (!st.title) { o.titleSeen = st.seen }", T_TITLE),
    ("T8 main-path-walk 标题没等到时拿读到的当群名", MP_DIR + "main-path-walk.sh",
     'GROUP="$(printf \'%s\' "$R" | jget \'v.get("title") or ""\')"',
     'GROUP="$(printf \'%s\' "$R" | jget \'(v.get("title") or v.get("titleSeen")) or ""\')"', T_TITLE),
    ("T9 main-path-walk 空群名也说建好了", MP_DIR + "main-path-walk.sh",
     'if [ -n "$GROUP" ]; then ok "建好了：群「$GROUP」；这一步 $(since "$T3") 秒"',
     'ok "建好了：群「$GROUP」；这一步 $(since "$T3") 秒"', T_TITLE),
    ("T10 mp_evidence 去掉「不是群名就自己认」", MP_DIR + "mp_evidence.py",
     'if not group or not group.startswith("You, "):', "if not group:", T_TITLE),
    ("T11 mp_evidence 收尾不要求在成员交活之后", MP_DIR + "mp_evidence.py",
     'if after and ev.get("type") == "assistant/message":',
     'if ev.get("type") == "assistant/message":', T_TITLE),
    ("T12 mp_evidence 收尾改回「必须带文件名」", MP_DIR + "mp_evidence.py",
     'out["wrapup"] = (replies > 0, "成员交活之后', 'out["wrapup"] = (named > 0, "成员交活之后', T_TITLE),
    ("T13 mp_evidence 收尾不算静默的 [PASS]（看测试怎么钉的）", MP_DIR + "mp_evidence.py",
     WRAP_COUNT, WRAP_NOSILENT, T_TITLE),
    ("T14 mp_evidence 交活那行不限定在首行", MP_DIR + "mp_evidence.py",
     'if r is not None and "finished the work you asked for" in r.split(chr(10))[0]:',
     'if r is not None and "finished the work you asked for" in r:', T_TITLE),
    ("T15 mp_evidence 群名守卫放宽到只看 You", MP_DIR + "mp_evidence.py",
     'if not group or not group.startswith("You, "):', 'if not group or not group.startswith("You"):', T_TITLE),
    # ---- 第 35 轮的修复：engine-pids.sh、demo-run.sh、soak-20.sh（没有人做过变异检查）----
    ("E1 engine_pids 只认 node（K-063 原样退回去）", "scripts/lib/engine-pids.sh",
     PS_COMM + " in node|MainThread) printf", PS_COMM + " in node) printf", T_ENGINE),
    ("E2 engine_pids 只认 MainThread", "scripts/lib/engine-pids.sh",
     "in node|MainThread) printf", "in MainThread) printf", T_ENGINE),
    ("E3 engine_pids 去掉进程名那一道筛（只看命令行）", "scripts/lib/engine-pids.sh",
     COMM_CASE, '    printf \'%s \' "$p"', T_ENGINE),
    ("E4 engine_pids 的正则不转义点（host.mjs）", "scripts/lib/engine-pids.sh",
     "-f 'resources/app/src/host[.]mjs'", "-f 'resources/app/src/host.mjs'", T_ENGINE),
    ("E5 engine_pids 多认一个名字 grep", "scripts/lib/engine-pids.sh",
     "in node|MainThread) printf", "in node|MainThread|grep) printf", T_ENGINE),
    ("E6 demo-run 去掉「取不到库就退出 2」的守卫", "scripts/demo/demo-run.sh",
     DEMO_GUARD, '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null', T_ENGINE),
    ("E7 demo-run 在取库之后又留一份只认 node 的 engine_pids（引号写法，躲开钉着的串）", "scripts/demo/demo-run.sh",
     DEMO_GUARD, DEMO_GUARD + "\n" + 'engine_pids() { for p in $(pgrep -u "$(id -u)" -f \'resources/app/src/host[.]mjs\' 2>/dev/null); do [ "$(ps -o comm= -p "$p" 2>/dev/null)" = "node" ] && echo "$p"; done | tr \'\\n\' \' \'; }', T_ENGINE),
    ("E8 demo-run clone 不给目标目录名（作者第一版的错）", "scripts/demo/demo-run.sh",
     'git clone -q "$2" Hivebot && cd Hivebot', 'git clone -q "$2" && cd Hivebot', T_ENGINE),
    ("E9 demo-run FAIL 行一条也不转（丢掉主路径的 FAIL）", "scripts/demo/demo-run.sh",
     'done < <(sed -n \'s/^.*  FAIL /  FAIL /p\' "$R/main-path.txt")', "done < <(true)", T_ENGINE),
    ("E10 soak-20 健康检查把 home 传错（指到试验目录的 home，不是 home-fresh）", SOAK_DIR + "soak-20.sh",
     'DSBOT_HOME="$T/home-fresh" bash "$REPO/scripts/health-check.sh"', 'DSBOT_HOME="$T/home" bash "$REPO/scripts/health-check.sh"', T_ENGINE),
    ("E11 soak-20 健康检查不再去掉继承的 DSH_HOME", SOAK_DIR + "soak-20.sh",
     'env -u DSH_HOME DSBOT_TRIAL="$T" DSBOT_HOME="$T/home-fresh"', 'DSBOT_TRIAL="$T" DSBOT_HOME="$T/home-fresh"', T_ENGINE),
    ("E12 soak-20 健康检查传回 DSH_HOME（第 35 轮的原样）", SOAK_DIR + "soak-20.sh",
     'DSBOT_HOME="$T/home-fresh" bash "$REPO/scripts/health-check.sh"', 'DSH_HOME="$T/home-fresh" bash "$REPO/scripts/health-check.sh"', T_ENGINE),
    ("E13 main-path-walk 去掉「取不到库就退出 2」的守卫", MP_DIR + "main-path-walk.sh",
     WALK_GUARD, '. "$REPO/scripts/lib/engine-pids.sh" 2>/dev/null', T_ENGINE),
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
    killed = survived = 0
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
            f.write("%-9s %s  [%s]\n" % (v, name, tail))
        f.write("合计：变红 %d，存活 %d\n" % (killed, survived))
        f.write("跑完之后 git status --porcelain：%s\n" % (st.strip() or "（干净）"))
    print("DONE killed=%d survived=%d; git status: %r" % (killed, survived, st.strip()))


main()
