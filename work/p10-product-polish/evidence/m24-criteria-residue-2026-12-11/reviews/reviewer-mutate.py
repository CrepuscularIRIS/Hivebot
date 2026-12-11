#!/usr/bin/env python3
"""审查者自己的变异检查（只读审查；在自己的检出 /tmp/bot-wt/r37-review 里改、跑、按字节还原）。
每项：核对目标文件和 HEAD 里的一样 → 替换（old 必须正好出现 count 次）→ 跑指定的测试文件 → git checkout 还原 → 再按字节核对。"""
import hashlib, json, os, re, subprocess, sys, time
WT = "/tmp/bot-wt/r37-review"
OUT = "/tmp/r37-review/mutations"
os.makedirs(OUT, exist_ok=True)
ENV = dict(os.environ, HOME="/tmp/r37-review/home", TMPDIR="/tmp/r37-review/tmp",
           DBUS_SESSION_BUS_ADDRESS="unix:path=/tmp/r37-review/no-bus")

PW = "scripts/lib/page-wait.sh"
FOOT = "work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
WAIT = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak-wait.mjs"
SOAK = "work/p10-product-polish/evidence/m3-soak-20-2026-12-08/scripts/soak.mjs"
WALK = "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh"
NOTE_TEAM = '|| echo "注意：15 秒内设置窗的左栏（Team 那一项）还没有出现（下面照常判）"'
M = [
 ("A1", PW, 'case "$PAGE_TEXT" in *"$needle"*) return 0 ;; esac', 'case "$PAGE_TEXT" in *) return 0 ;; esac', 1, ["page_wait_test"], "page_wait_text：不等那一段文字，读到什么就算有"),
 ("A2", PW, "    sleep 0.5\n  done\n  return 1\n}", "    sleep 0.5\n  done\n  return 0\n}", 1, ["page_wait_test"], "page_wait_text：到上限没等到也返回 0"),
 ("A3", PW, r'''if [ "$rc" = 0 ] && [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi''', r'''if [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi''', 1, ["page_wait_test"], "page_wait_eval：不看探针的退出码，只看输出是不是空的"),
 ("A4", PW, '  [ "$rc" = 0 ] && return 1\n', '  [ "$rc" = 0 ] && return 0\n', 1, ["page_wait_test"], "page_wait_eval：到上限一直是空的也返回 0"),
 ("A5", PW, '    out="$("$@" eval "$expr")"\n    rc=$?\n', '    out="$("$@" eval "$expr")"\n    rc=0\n', 1, ["page_wait_test"], "page_wait_eval：探针的退出码不记，一律当 0"),
 ("B1", FOOT, 'if [ "${R1CARDS:-0}" -ge 1 ]; then', 'if [ "${R1CARDS:-0}" -ge 0 ]; then', 1, ["page_wait_test"], "R1：卡片 0 张也算过"),
 ("B2", FOOT, r"""s/.*"setDefaultCards":\([0-9]*\).*/\1/p'""", r"""s/.*"setDefaultCards":\([0-9]*\).*/9\1/p'""", 1, ["page_wait_test"], "R1：卡片数取出来时前面加一个 9（永远至少一张）"),
 ("B3", FOOT, r""".trim().split('\n')[0]).trim() === 'Team') ? 'yes' : '')()""", r""".trim() === 'Team') ? 'yes' : '')()""", 1, ["page_wait_test"], "等左栏的 Team：不取第一行（带着角标就永远等不到）"),
 ("B4", FOOT, 'page_wait_text 15 "record-keeping plugin" $P ||', 'page_wait_text 15 "DS Bot" $P ||', 1, ["page_wait_test"], "R2：等的是页面上本来就有的字"),
 ("B5", FOOT, 'page_wait_text 15 "New task default" $P ||', 'page_wait_text 15 "Agent presets" $P ||', 1, ["page_wait_test"], "R1：等的是左栏就有的字（第一版的错）"),
 ("B6", FOOT, None, None, 1, ["page_wait_test"], "关设置窗：表达式里的可见性判断永远为假（立刻当关好了）"),
 ("B7", FOOT, "return o.length ? 'open' : '' })()", "return 'open' })()", 1, ["page_wait_test"], "R3：不等下拉的选项就说画好了"),
 ("B8", FOOT, NOTE_TEAM, "", 1, ["page_wait_test"], "等左栏到上限时那一行「注意」去掉（静默照常判）"),
 ("C1", WAIT, ".sort((p, q) => p - q)", "", 1, ["soak_wait_test"], "median 不排序"),
 ("C2", WAIT, "(a[n / 2 - 1] + a[n / 2]) / 2", "a[n / 2]", 1, ["soak_wait_test"], "median 偶数个不取平均"),
 ("C3", WAIT, "return n ? (n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2) : 0", "return n % 2 ? a[(n - 1) / 2] : (a[n / 2 - 1] + a[n / 2]) / 2", 1, ["soak_wait_test"], "median 空数组不回 0"),
 ("C4", WAIT, "arr.filter((x) => Number.isFinite(x)).sort", "arr.slice().sort", 1, ["soak_wait_test"], "median 不过滤非有限的数"),
 ("D1", SOAK, "if (rec.busyMs < 0) { fail('单元 ' + i + '：150 秒内 worker 没有开新一轮，没有中断'); return }", "if (rec.busyMs < 0) log('  单元 ' + i + '：150 秒没等到 worker 开新一轮，照样中断')", 1, ["soak_wait_test"], "没等到 worker 开工：只打日志、照样中断"),
 ("D2", SOAK, "if (!stopped) { fail('单元 ' + i + '：' + (rec.kind === 'graceful-stop' ? '正常退出' : '崩溃') + '这一步没做成（看上面那行日志）'); return }", "", 1, ["soak_wait_test"], "正常退出/崩溃没做成也接着往下走"),
 ("D3", SOAK, "&& !rec.leftoverPaused && rec.tailsAtEnd", "&& !rec.leftoverPaused", 1, ["soak_wait_test"], "收尾时会话尾没加载出来也算单元通过"),
 ("D4", SOAK, "if (!(await startEngine('正常退出之后'))) throw new Error('ENGINE_DOWN')", "await startEngine('正常退出之后')", 1, ["soak_wait_test"], "重启没起来也不停"),
 ("D6", SOAK, "if ((await waitQuiet(chief, 120000, '暖场前')) < 0) { fail('暖场：Chief 120 秒内没有空下来'); log('RESULT: FAIL (1)'); process.exit(2) }", "await waitQuiet(chief, 120000, '暖场前')", 1, ["soak_wait_test"], "暖场前等空闲的结果又没人接"),
 ("D7", SOAK, "const first = median(normal.slice(0, half)), last = median(normal.slice(-half))", "const first = normal.slice(0, half)[half - 1], last = normal.slice(-half)[0]", 1, ["soak_wait_test"], "前后两半又不取真中位数"),
 ("D8", SOAK, "rec.tailsAtEnd = (await waitTails(state, [chief, worker.id], 30000)) >= 0", "rec.tailsAtEnd = true", 1, ["soak_wait_test"], "tailsAtEnd 写死为 true"),
 ("E1", WALK, r'''  if [ "$APP_UP" = 1 ]; then
    [ -n "$(app_pids)" ] && hands close >/dev/null 2>&1
    wait_gone || printf '  NOTE 收尾：还有应用或引擎进程没退干净（app: %s | engine: %s）\n' "$(app_pids)" "$(engine_pids)" >&2
  fi
''', r'''  if [ "$APP_UP" = 1 ] && [ -n "$(app_pids)" ]; then hands close >/dev/null 2>&1; fi
  wait_gone || printf '  NOTE 收尾：还有应用或引擎进程没退干净（app: %s | engine: %s）\n' "$(app_pids)" "$(engine_pids)" >&2
''', 1, ["verdict_library_test", "mp_group_title_test"], "收尾又不看起没起过应用（全机器的引擎都等）"),
 ("E2", WALK, "shot 03-group.png\n", '[ -n "$GROUP" ] || GROUP="You, Chief, $BOT"\nshot 03-group.png\n', 1, ["mp_group_title_test"], "默认群名那一行加回来"),
 ("E3", WALK, 'APP_UP=1\nR="$(hands ready 60000)"', 'R="$(hands ready 60000)"\nAPP_UP=1', 1, ["verdict_library_test", "mp_group_title_test"], "APP_UP=1 挪到等界面起来之后（这 60 秒里被打断就不收尾）"),
]

def head_bytes(path):
    return subprocess.run(["git", "-C", WT, "show", "HEAD:" + path], capture_output=True, check=True).stdout

def b6(text):
    i = text.index("=== 'Close settings') ? '' : 'closed')()")
    j = text.rindex(".some(e =>", 0, i)
    old = text[j:i + len("=== 'Close settings') ? '' : 'closed')()")]
    return old, old.replace("e.getClientRects().length > 0 && ", "false && ")

def run_one(mid, path, old, new, count, tests, desc):
    rec = {"id": mid, "file": path, "desc": desc, "tests": tests}
    full = os.path.join(WT, path)
    head = head_bytes(path)
    cur = open(full, "rb").read()
    if cur != head:
        rec["skipped"] = "工作区里的文件和 HEAD 不一样，先不动"
        return rec
    text = cur.decode("utf-8")
    if old is None:
        old, new = b6(text)
        rec["old"] = old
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
    except subprocess.TimeoutExpired as e:
        rec["rc"] = "timeout"
        rec["red"] = ["<pytest 超时 420 秒>"]
    finally:
        subprocess.run(["git", "-C", WT, "checkout", "--", path], check=True)
        back = open(full, "rb").read()
        rec["restored"] = (back == head)
        rec["sha256"] = hashlib.sha256(back).hexdigest()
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
    old_res = []
    if os.path.exists(os.path.join(OUT, "results.json")):
        try: old_res = json.load(open(os.path.join(OUT, "results.json")))
        except Exception: old_res = []
    keep = [x for x in old_res if x.get("id") not in {y["id"] for y in res}]
    json.dump(keep + res, open(os.path.join(OUT, "results.json"), "w"), ensure_ascii=False, indent=1)
