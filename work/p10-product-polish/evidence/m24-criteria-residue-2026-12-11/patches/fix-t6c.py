#!/usr/bin/env python3
"""第 37 轮第二批测试的第二次修订：开、关设置窗那三条等待的表达式，改成行为测试——
让 bash 自己解析那一行的引号，把表达式交给 node、配一个假的 document 去求值：有那个钮时回非空、没有时回空、不能抛错。
（第一版把表达式内外都写成双引号，bash 会把它切碎——找子串的写法检查查不出来。）用法：python3 fix-t6c.py <检出> [--write]"""
import sys
from pathlib import Path

ROOT = Path(next((a for a in sys.argv[1:] if not a.startswith("--")), "."))
WRITE = "--write" in sys.argv
p = ROOT / "scripts/tests/page_wait_test.py"
t = p.read_text(encoding="utf-8")
OLD = '''        self.assertIn('page_wait_eval 3 "(() => ', body, "先等菜单里的 Settings 出现再点")
        self.assertIn('querySelectorAll("button")].some(e => e.getClientRects().length > 0 && (e.innerText || e.getAttribute("aria-label") || "").trim() === "Settings") ? "menu" : "")()"', body, "等的是菜单里的 Settings 那一项（文字或者 aria-label）")
        self.assertIn("$P click button 'Settings' >/dev/null 2>&1", body)
        self.assertIn('page_wait_eval 15 "(() => ', body, "点了之后要等设置窗的左栏")
        self.assertIn('trim() === "Team") ? "yes" : "")()"', body, "设置窗的左栏画出来才算打开")
        close = text[text.index("close_settings() {"):text.index("# 打开设置窗的 Team 页")]
        self.assertIn('trim() === "Close settings") ? "" : "closed")()"', close, "关设置窗要等到那个钮不见了")
        self.assertIn("page_wait_eval 15", close)
        self.assertNotIn("sleep ", close, "关设置窗不再靠固定秒数")
'''
NEW = r'''        self.assertIn("$P click button 'Settings' >/dev/null 2>&1", body)
        self.assertIn("page_wait_eval 15", body, "点了之后要等设置窗的左栏")
        close = text[text.index("close_settings() {"):text.index("# 打开设置窗的 Team 页")]
        self.assertIn("page_wait_eval 15", close)
        self.assertNotIn("sleep ", close, "关设置窗不再靠固定秒数")
        # 三条等待各等的是哪一个钮
        waits = [l for l in text.split("\n") if "page_wait_eval" in l and "$P " in l]
        self.assertEqual([self._label(l) for l in waits], ["Settings", "Team", "Close settings"], waits)

    @staticmethod
    def _label(line):
        # 那一行里 trim() === 后面跟着的名字
        import re
        m = re.search(r"trim\(\) === '([^']+)'", line)
        return m and m.group(1)

    def test_the_three_settings_window_waits_are_non_empty_only_when_that_button_is_there(self):
        # 让 bash 自己解析那一行的引号（假探针把它收到的参数原样写出来），再把表达式交给 node、配一个假的 document 求值。
        # 第一版把表达式内外都写成双引号，bash 把它切碎了——找子串的写法检查查不出来，这里会。
        text = FOOT.read_text(encoding="utf-8")
        waits = [l.strip() for l in text.split("\n") if "page_wait_eval" in l and "$P " in l and "role=option" not in l]
        self.assertEqual(len(waits), 3, waits)
        with tempfile.TemporaryDirectory(prefix="page-wait-expr-") as d:
            fake = Path(d) / "fake-probe"
            cap = Path(d) / "args.txt"
            fake.write_text('#!/usr/bin/env bash\nprintf "%s\\n" "$@" > "' + str(cap) + '"\necho x\n', encoding="utf-8")
            fake.chmod(0o755)
            stub = Path(d) / "stub.mjs"
            stub.write_text(textwrap.dedent("""
                const expr = process.argv[2], LABEL = process.argv[3]
                const visible = (text) => ({ innerText: text, getClientRects: () => [1], getAttribute: () => null })
                const hidden = (text) => ({ innerText: text, getClientRects: () => [], getAttribute: () => null })
                const ariaOnly = (label) => ({ innerText: "", getClientRects: () => [1], getAttribute: () => label })
                const cases = [
                  ["withIt", [visible("Overview"), ariaOnly(LABEL), visible("About DS Bot")]],
                  ["withItText", [visible(LABEL), visible("Overview")]],
                  ["hiddenOnly", [hidden(LABEL), visible("Overview")]],
                  ["similar", [visible(LABEL + " x"), visible("Open settings file"), visible("Settings"), visible("Overview")]],
                  ["none", []],
                ]
                let BUTTONS = []
                globalThis.document = { querySelectorAll: (sel) => (sel === "button" ? BUTTONS : []) }
                for (const [name, buttons] of cases) {
                  BUTTONS = buttons
                  try { console.log(name + "=" + JSON.stringify(eval(expr))) } catch (e) { console.log(name + "=ERR " + String(e.message).slice(0, 80)) }
                }
            """), encoding="utf-8")
            for line in waits:
                label = self._label(line)
                self.assertTrue(label, line)
                r = subprocess.run(["bash", "-c", 'P="$1"; . "$2"; ' + line.replace(" && break", ""), "t", str(fake), str(LIB)],
                                   capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, (line, r.stdout, r.stderr))
                args = cap.read_text(encoding="utf-8").split("\n")
                self.assertEqual((args[0], len(args)), ("eval", 3), (line, args))
                expr = args[1]
                out = subprocess.run(["node", str(stub), "--", expr, label or ""], capture_output=True, text=True, timeout=30)
                self.assertEqual(out.returncode, 0, (label, out.stderr))
                got = dict(l.split("=", 1) for l in out.stdout.splitlines())
                self.assertNotIn("ERR", " ".join(got.values()), (label, got, expr))
                if "'closed'" in line:   # 关：钮不见了才回非空
                    yes, no = '""', '"closed"'
                else:
                    yes, no = None, '""'   # 开：回什么都行，只要不是空串
                for case in ("hiddenOnly", "similar", "none"):
                    self.assertEqual(got[case], no, (label, "那个钮不在的时候", case, got))
                for case in ("withIt", "withItText"):
                    self.assertNotEqual(got[case], '""', (label, "那个钮在的时候要回非空", case, got))
                    if yes is not None:
                        self.assertEqual(got[case], yes, (label, case, got))
'''
assert t.count(OLD) == 1, t.count(OLD)
t = t.replace(OLD, NEW)
print("ok")
if WRITE:
    p.write_text(t, encoding="utf-8")
    print("written")
