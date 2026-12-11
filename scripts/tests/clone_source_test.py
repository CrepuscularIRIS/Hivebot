#!/usr/bin/env python3
"""K-075（第 38 轮）：入库的验收清单里，第 11 步（干净安装实走）和第 12 步（演示）是 clone 一份仓库再从头装。
走查脚本写死从公开仓库 clone，演示脚本默认也是公开仓库，清单也没有把被测的检出传给它们——所以合并前跑的清单，
这两步测到的是公开仓库当时的主干，不是被测的提交（第 37 轮写证据页时发现，H-173）。

修法：走查脚本加一个和演示脚本一样的 clone 地址开关（AC1_CLONE_URL；默认还是 README 里写的公开地址，新人照 README 走不变）；
清单默认把被测的检出传给这两步（ACCEPT_CLONE_URL 可以改成别的地址，比如合并之后测公开仓库）。
输出里不写本地的路径（可能是个人目录），也不写带着用户名或令牌的地址。
"""
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
EVID = ROOT / "work/p10-product-polish/evidence"
WALK = EVID / "m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
LIB = EVID / "m1-clean-install-2026-12-09/scripts/ac1-lib.sh"
ACCEPT = EVID / "m15-wait-window-2026-12-09/scripts/accept.sh"
PUBLIC = "https://github.com/CrepuscularIRIS/Hivebot"
SECRET = "NOT-A-REAL-SECRET-0123456789"      # 故意不像真的令牌：扫凭证的模式不会命中它
MASKED = "地址（带着用户名或令牌，不写）"
LOCAL = "本地检出"
FAKE_WALK = "work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
FAKE_DEMO = "scripts/demo/demo-run.sh"


def span(text, first, last):
    """从以 first 开头的那一行起，到它后面第一行让 last 成立的那一行止（两头都含）。first 必须只对上一行。"""
    L = text.splitlines()
    a = [i for i, l in enumerate(L) if l.startswith(first)]
    assert len(a) == 1, (first, a)
    b = [i for i in range(a[0], len(L)) if last(L[i])]
    assert b, first
    return "\n".join(L[a[0]:b[0] + 1])


def cut(text, first, stop):
    """同 span，但结束的那一行不要（到 stop 成立的那一行之前）。"""
    L = text.splitlines()
    a = [i for i, l in enumerate(L) if l.startswith(first)]
    assert len(a) == 1, (first, a)
    b = [i for i in range(a[0], len(L)) if stop(L[i])]
    assert b, first
    return "\n".join(L[a[0]:b[0]])


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="k075-clone-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def run_walk(self, url, record=None):
        """把走查脚本里 clone 那几行原样拿出来，接在真的 ac1-lib.sh 后面跑。给了 record 就用一个只记参数的 user 代替真的。"""
        fragment = span(WALK.read_text(encoding="utf-8"), 'AC1_CLONE_URL="', lambda l: l.startswith('REPO_SHA="$(user '))
        script = textwrap.dedent('''
            set -u
            AC1="$1"; export AC1
            . "$2"
            since() { echo 0; }
            os=测试机
            mkdir -p "$SIM_HOME"
            REC="$3"; if [ -n "$REC" ]; then user() { { printf -- '--\\n'; printf 'ARG=<%s>\\n' "$@"; } >> "$REC"; }; fi
        ''') + fragment + textwrap.dedent('''
            printf 'SHA=%s\\nFAILS=%s\\nKIND=%s\\n' "$REPO_SHA" "$FAILS" "$CLONE_KIND"
        ''')
        ac1 = Path(self.tmp) / "ac1"
        env = dict(os.environ, AC1_CLONE_URL=url)
        r = subprocess.run(["bash", "-c", script, "t", str(ac1), str(LIB), str(record or "")], env=env, capture_output=True, text=True, timeout=120)
        log = ac1 / "walk.log"
        r.everything = r.stdout + r.stderr + (log.read_text(encoding="utf-8") if log.exists() else "")
        return r


class WalkCloneSource(Tmp):
    def test_by_default_it_still_clones_the_public_repo_that_the_readme_names(self):
        text = WALK.read_text(encoding="utf-8")
        m = re.search(r'^AC1_CLONE_URL="\$\{AC1_CLONE_URL:-([^}]*)\}"', text, re.M)
        self.assertIsNotNone(m, "没有带默认值的 AC1_CLONE_URL 这一行")
        self.assertEqual(m.group(1), PUBLIC)
        # 默认值只许在这一行里出现：clone 那条命令里不许再写死它（注释不算）
        others = [l for l in text.splitlines() if PUBLIC in l and not l.startswith("#") and not l.startswith('AC1_CLONE_URL="')]
        self.assertEqual(others, [])

    def test_it_clones_the_checkout_it_is_pointed_at_even_if_the_path_has_spaces(self):
        src = Path(self.tmp) / "被测 仓库" / "repo with spaces"
        src.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", "-b", "main", str(src)], check=True)
        (src / "README.md").write_text("x\n", encoding="utf-8")
        git = ["git", "-C", str(src), "-c", "user.name=t", "-c", "user.email=t@example.invalid"]
        subprocess.run(git + ["add", "README.md"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", "init"], check=True)
        sha = subprocess.run(git + ["rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        ac1 = Path(self.tmp) / "ac1"
        # 模拟机里不让连 GitHub（本机 9 口没有服务）：谁把 clone 那条命令改回写死的公开地址，这里立刻失败，不是去等网络
        (ac1 / "home").mkdir(parents=True)
        (ac1 / "home" / ".gitconfig").write_text('[http "https://github.com/"]\n\tproxy = http://127.0.0.1:9\n', encoding="utf-8")
        r = self.run_walk(str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SHA=%s\n" % sha, r.stdout)           # 结论行里的 repo 就是 clone 到的那个提交
        self.assertIn("FAILS=0\n", r.stdout)
        self.assertIn("KIND=%s\n" % LOCAL, r.stdout)
        self.assertTrue((ac1 / "home" / "Hivebot" / ".git").exists())   # 目录名固定叫 Hivebot（clone 本地路径时默认名字不是它）
        self.assertIn("clone 来源：%s" % LOCAL, r.stdout)
        for needle in (str(src), "被测 仓库", "repo with spaces"):       # 路径不进任何输出
            self.assertNotIn(needle, r.everything)
            self.assertNotIn(needle, (ac1 / "steps" / "00-clone.txt").read_text(encoding="utf-8"))

    def test_an_address_is_written_as_itself_unless_it_carries_a_secret(self):
        cases = [
            ("https://example.invalid/owner/repo.git", "https://example.invalid/owner/repo.git"),
            ("http://example.invalid/o/r", "http://example.invalid/o/r"),
            ("git://example.invalid/o/r", "git://example.invalid/o/r"),
            ("git@github.com:owner/repo.git", "git@github.com:owner/repo.git"),     # scp 的写法，@ 前面是用户名
            ("https://x-access-token:" + SECRET + "@example.invalid/o/r.git", MASKED),
            ("https://" + SECRET + "@example.invalid/o/r.git", MASKED),
            ("/tmp/nowhere/repo", LOCAL),
            ("../some/checkout", LOCAL),
            ("file:///tmp/nowhere/repo", LOCAL),
        ]
        bad = []      # 一种地址没对上就记下来，最后一起报（不用 subTest：它的父测试在子项失败时仍记成通过）
        for i, (url, kind) in enumerate(cases):
            rec = Path(self.tmp) / ("rec-%d.txt" % i)
            r = self.run_walk(url, record=rec)
            if r.returncode != 0:
                bad.append((url, "退出码 %d" % r.returncode, r.stderr[-300:]))
                continue
            calls = [tuple(l[5:-1] for l in c.splitlines() if l.startswith("ARG=<"))    # 每一次调用一组：第一组是 clone 那条命令
                     for c in rec.read_text(encoding="utf-8").split("--\n") if c.strip()]
            if not calls or calls[0] != ('cd "$HOME" && git clone "$1" Hivebot && cd Hivebot', "_", url):
                bad.append((url, "clone 的命令不是把地址当单独一个参数传进去的（带空格会被切碎），或者目录名不叫 Hivebot", calls[:2]))
            if "clone 来源：%s" % kind not in r.stdout or "KIND=%s\n" % kind not in r.stdout:
                bad.append((url, "输出里写的来源不对", [l for l in r.stdout.splitlines() if "clone 来源" in l or l.startswith("KIND=")]))
            if kind != url and (url in r.everything or SECRET in r.everything):
                bad.append((url, "不该写的地址或令牌写进了输出", ""))
        self.assertEqual(bad, [])

    def test_the_conclusion_lines_say_where_the_repo_was_cloned_from(self):
        text = WALK.read_text(encoding="utf-8")
        for first in ('mark "RESULT: PASS on DS-Bot ', 'mark "RESULT: FAIL ($FAILS) on DS-Bot '):
            L = [l for l in text.splitlines() if first in l]      # PASS 那一行前面还有 if，不在行首
            self.assertEqual(len(L), 1, first)
            self.assertIn("（repo $REPO_SHA；$os；运行目录 $AC1；clone 来源：$CLONE_KIND）", L[0])


class ChecklistCloneSource(Tmp):
    def setUp(self):
        super().setUp()
        repo = Path(self.tmp) / "被测的 检出"       # 路径带空格：传参数的时候不能被切碎
        self.repo = repo
        w = repo / FAKE_WALK
        w.parent.mkdir(parents=True)
        w.write_text('#!/usr/bin/env bash\nprintf "walk saw AC1_CLONE_URL=[${AC1_CLONE_URL-<unset>}]\\n"\n', encoding="utf-8")
        d = repo / FAKE_DEMO
        d.parent.mkdir(parents=True)
        d.write_text('#!/usr/bin/env bash\nprintf "demo saw DEMO_CLONE_URL=[${DEMO_CLONE_URL-<unset>}]\\n"\n', encoding="utf-8")
        text = ACCEPT.read_text(encoding="utf-8")
        self.parts = [
            span(text, 'CLONE="${ACCEPT_CLONE_URL:-', lambda l: True),      # 这一行后面带着注释，不是以引号结尾：只取它本身
            span(text, 'case "$CLONE" in', lambda l: l.rstrip().endswith("esac")),
            span(text, 'echo "第 11、12 步 clone 自：', lambda l: l.endswith('tee -a "$SUMMARY"')),
            span(text, "step() {", lambda l: l == "}"),
            span(text, "step 11-clean-install-walk ", lambda l: True),
            span(text, "step 12-demo ", lambda l: True),
        ]

    def run_checklist(self, url=...):
        script = textwrap.dedent('''
            set -u
            cd "$1"
            REPO="$1"; E="$REPO/work/p10-product-polish/evidence"; R="$2"; OUT="$R/out"; SUMMARY="$R/summary.txt"; APPIMAGE=dummy-appimage
            mkdir -p "$OUT"; : > "$SUMMARY"; PASS_N=0; FAIL_N=0
        ''') + "\n".join(self.parts) + '\necho "PASS_N=$PASS_N FAIL_N=$FAIL_N"\n'
        env = dict(os.environ)
        env.pop("ACCEPT_CLONE_URL", None)
        if url is not ...:
            env["ACCEPT_CLONE_URL"] = url
        r = Path(self.tmp) / "r"
        out = subprocess.run(["bash", "-c", script, "t", str(self.repo), str(r)], env=env, capture_output=True, text=True, timeout=60)
        out.summary = (r / "summary.txt").read_text(encoding="utf-8")
        out.steps = {n: (r / "out" / (n + ".txt")).read_text(encoding="utf-8") for n in ("11-clean-install-walk", "12-demo")}   # step() 把每一步的输出写进文件，不在标准输出里
        out.everything = out.stdout + out.stderr + out.summary
        return out

    def test_by_default_both_steps_clone_the_checkout_under_test(self):
        out = self.run_checklist()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % self.repo, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % self.repo, out.steps["12-demo"])
        self.assertIn("PASS_N=2 FAIL_N=0", out.stdout)
        for step in ("11-clean-install-walk", "12-demo"):
            self.assertEqual(len([l for l in out.summary.splitlines() if l.startswith(step) and "一致" in l]), 1, step)
        self.assertIn("clone 自：", out.summary)
        self.assertNotIn(str(self.repo), out.everything)      # 汇总里只说「这个检出」，不写本地的路径
        self.assertNotIn("被测的", out.everything)
        self.assertNotIn(PUBLIC, out.everything)

    def test_an_address_given_to_the_checklist_reaches_both_steps(self):
        out = self.run_checklist(PUBLIC)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % PUBLIC, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % PUBLIC, out.steps["12-demo"])
        self.assertIn("clone 自：%s" % PUBLIC, out.summary)

    def test_an_scp_style_address_is_written_as_itself(self):
        url = "git@github.com:owner/repo.git"          # scp 的写法：@ 前面是用户名，不是令牌
        out = self.run_checklist(url)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % url, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % url, out.steps["12-demo"])
        self.assertIn("clone 自：%s" % url, out.summary)

    def test_an_address_with_a_secret_reaches_the_steps_but_not_the_summary(self):
        url = "https://x-access-token:" + SECRET + "@example.invalid/o/r.git"
        out = self.run_checklist(url)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % url, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % url, out.steps["12-demo"])
        self.assertIn("clone 自：%s" % MASKED, out.summary)
        self.assertNotIn(SECRET, out.everything)


if __name__ == "__main__":
    unittest.main()
