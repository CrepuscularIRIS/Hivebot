"""修测试里自己的错（实现之前先把测试写对）：/tmp/r38-run/fix-tests-a.py"""
from pathlib import Path

R = Path("/tmp/bot-wt/r38")


def rep(path, pairs):
    p = R / path
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert t.count(old) == 1, (path, t.count(old), old[:70])
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")
    print("ok", path)


# 走查脚本头注释：两行粘成了一行
rep("work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh", [
    ("要测某一个提交时设#       AC1_CLONE_URL=", "要测某一个提交时设\n#       AC1_CLONE_URL="),
])

T = "scripts/tests/clone_source_test.py"
rep(T, [
    # 正则里的美元符没转义
    ("""r'^AC1_CLONE_URL="${AC1_CLONE_URL:-([^}]*)\}"'""", """r'^AC1_CLONE_URL="$\\{AC1_CLONE_URL:-([^}]*)\}"'"""),
    # 记参数的 user 只记了最后一次调用（结论行里还有一次 user）
    ("""user() { printf 'ARG=<%s>\\\\n' "$@" > "$REC"; }""",
     """user() { { printf -- '--\\\\n'; printf 'ARG=<%s>\\\\n' "$@"; } >> "$REC"; }"""),
    ("""            args = rec.read_text(encoding="utf-8").splitlines()
            if args != ['ARG=<cd "$HOME" && git clone "$1" Hivebot && cd Hivebot>', "ARG=<_>", "ARG=<%s>" % url]:
                bad.append((url, "地址不是单独一个参数传给 clone 的命令（带空格会被切碎）", args))   # 目录入固定名字 Hivebot
""",
     """            calls = [tuple(l[5:] for l in c.splitlines() if l.startswith("ARG=<"))    # 每一次调用一组：第一个是 clone 那条命令
                     for c in rec.read_text(encoding="utf-8").split("--\\n") if c.strip()]
            if not calls or calls[0] != ('cd "$HOME" && git clone "$1" Hivebot && cd Hivebot', "_", url):
                bad.append((url, "clone 的命令不是把地址当单独一个参数传进去的（带空格会被切碎），或者目录名不叫 Hivebot", calls[:2]))
"""),
    # PASS 那一行前面还有 if，不是行首
    ("""            L = [l for l in text.splitlines() if l.startswith(first)]
            self.assertEqual(len(L), 1, first)
            self.assertIn("（repo $REPO_SHA；""", """            L = [l for l in text.splitlines() if first in l]
            self.assertEqual(len(L), 1, first)
            self.assertIn("（repo $REPO_SHA；"""),
    # 第 11、12 步那两行里有 APPIMAGE
    ("""SUMMARY="$R/summary.txt"
""", """SUMMARY="$R/summary.txt"; APPIMAGE=不是真的 AppImage
"""),
])

rep("scripts/tests/engine_pids_test.py", [
    ("    def pids(self, *args):", "    def listed(self, *args):   # 叫 pids 会和 self.pids（这个测试起的替身的进程号）撞名"),
    ("self.pids()", "self.listed()"),
    ("self.pids(how)", "self.listed(how)"),
    ("self.pids(home_b)", "self.listed(home_b)"),
    ("self.pids(os.path.join(self.tmp, \"no-such-home\"))", "self.listed(os.path.join(self.tmp, \"no-such-home\"))"),
])
