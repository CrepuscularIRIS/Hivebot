#!/usr/bin/env python3
"""K-075（第 38 轮）：入库的验收清单里，第 11 步（干净安装实走）和第 12 步（演示）是 clone 一份仓库再从头装。
走查脚本写死从公开仓库 clone，演示脚本默认也是公开仓库，清单也没有把被测的检出传给它们——所以合并前跑的清单，
这两步测到的是公开仓库当时的主干，不是被测的提交（第 37 轮写证据页时发现，H-173）。

修法：走查脚本加一个和演示脚本一样的 clone 地址开关（AC1_CLONE_URL；默认还是 README 里写的公开地址，新人照 README 走不变）；
清单默认把被测的检出传给这两步（ACCEPT_CLONE_URL 可以改成别的地址，比如合并之后测公开仓库）。
输出里不写本地的路径（可能是个人目录），也不写带着用户名或令牌的地址。
clone 失败时 git 的报错收不收（K-085，第 40 轮）：只看报错本身里有没有不该写的地址——同一串非空白字符里，:// 后面有 @、? 或 # 的就不收。
地址本身可以写、服务器却把它重定向到带令牌的地址之后又失败的，git 的报错里带着重定向后的地址，以前会原样收进输出。

同轮只读审查之后返修（审查者的记录在 m26-clone-source-2026-12-11/reviews/）：
- 「输出里怎么称呼这个地址」只留一份：scripts/lib/clone-source.sh 的 clone_kind。以前走查和清单各写一份，演示脚本没有——
  清单把被测的检出交给演示脚本之后，它输出里写的就是本机的路径。
- 地址后面带着 ? 或 # 的（查询串、片段里可能有令牌）也不写。
- clone 失败时 git 的报错里带着地址（实测：本地的路径、查询串里的令牌）：地址不进输出的那几种，失败时不收 git 的报错，改收一句。
- 清单自己核对第 11、12 步克隆到的提交是不是被测的提交（以前只靠人读），不是就多算一步不一致。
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
DEMO = ROOT / "scripts/demo/demo-run.sh"
CLONE_LIB = ROOT / "scripts/lib/clone-source.sh"
PUBLIC = "https://github.com/CrepuscularIRIS/Hivebot"
SECRET = "NOT-A-REAL-SECRET-0123456789"      # 故意不像真的令牌：扫凭证的模式不会命中它
MASKED = "地址（带着用户名或令牌，不写）"
QUERY = "地址（后面带着 ? 或 #，不写）"
LOCAL = "本地检出"
K079 = EVID / "m28-post-merge-71-2026-12-12/k079"     # 第 39 轮 K-079 实测留下的 git 原样报错（里面是假令牌）
K079_TOKEN = "FAKE.token.for-K079"                   # 那一批实测用的假令牌：输出里出现它，就说明令牌进了输出
FAKE_WALK = "work/p10-product-polish/evidence/m1-clean-install-2026-12-09/scripts/ac1-walk.sh"
FAKE_DEMO = "scripts/demo/demo-run.sh"
# 模拟机里不让连外网：这两个主机的 http 都指向本机一个没有服务的口（clone 那条命令要是又写死公开地址，或者用例给的是一个地址，
# 立刻失败，不去等网络）
DEAD_PROXY = ('[http "https://github.com/"]\n\tproxy = http://127.0.0.1:9\n'
             '[http "https://example.invalid/"]\n\tproxy = http://127.0.0.1:9\n'
             '[http "http://example.invalid/"]\n\tproxy = http://127.0.0.1:9\n')


def span(text, first, last):
    """从以 first 开头的那一行起，到它后面第一行让 last 成立的那一行止（两头都含）。first 必须只对上一行。"""
    L = text.splitlines()
    a = [i for i, l in enumerate(L) if l.startswith(first)]
    assert len(a) == 1, (first, a)
    b = [i for i in range(a[0], len(L)) if last(L[i])]
    assert b, first
    return "\n".join(L[a[0]:b[0] + 1])


def cut(text, first, stop):
    """同 span，但结束的那一行不要（到 stop 成立的那一行之前）。两处都必须只对上一行。"""
    L = text.splitlines()
    a = [i for i, l in enumerate(L) if l.startswith(first)]
    assert len(a) == 1, (first, a)
    b = [i for i in range(a[0], len(L)) if stop(L[i])]
    assert len(b) == 1, (stop, b)
    return "\n".join(L[a[0]:b[0]])


def make_repo(path):
    """建一个只有一个提交的仓库，返回它的短 sha。"""
    path.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(path)], check=True)
    (path / "README.md").write_text("x\n", encoding="utf-8")
    git = ["git", "-C", str(path), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false"]
    subprocess.run(git + ["add", "README.md"], check=True)
    subprocess.run(git + ["commit", "-q", "-m", "init"], check=True)
    return subprocess.run(git + ["rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def read(path):
    return path.read_text(encoding="utf-8", errors="replace") if path.exists() else ""


class Tmp(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="k075-clone-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def run_walk(self, url, record=None, fail_with=None):
        """把走查脚本里 clone 那几行原样拿出来，接在真的 ac1-lib.sh 后面跑。给了 record 就用一个只记参数的 user 代替真的；
        给了 fail_with（一个文件的路径），第一次 user（clone）不出声地失败：把那个文件的内容打到标准错误，退出码 128。"""
        fragment = span(WALK.read_text(encoding="utf-8"), 'AC1_CLONE_URL="', lambda l: l.startswith('REPO_SHA="$(user '))
        script = textwrap.dedent('''
            set -u
            AC1="$1"; export AC1
            . "$2"
            since() { echo 0; }
            os=测试机
            mkdir -p "$SIM_HOME"
            printf '%s' "$(cat "$4")" > "$SIM_HOME/.gitconfig"
            REC="$3"; if [ -n "$REC" ]; then user() { { printf -- '--\\n'; printf 'ARG=<%s>\\n' "$@"; } >> "$REC"; }; fi
            FAIL_TEXT="$5"; DID=0; if [ -n "$FAIL_TEXT" ]; then user() { if [ "$DID" = 0 ]; then DID=1; cat "$FAIL_TEXT" >&2; fi; return 128; }; fi
        ''') + fragment + textwrap.dedent('''
            printf 'SHA=%s\\nFAILS=%s\\nKIND=%s\\n' "$REPO_SHA" "$FAILS" "$CLONE_KIND"
        ''')
        ac1 = Path(self.tmp) / "ac1"
        proxy = Path(self.tmp) / "proxy.gitconfig"
        proxy.write_text(DEAD_PROXY, encoding="utf-8")
        env = dict(os.environ, AC1_CLONE_URL=url)
        r = subprocess.run(["bash", "-c", script, "t", str(ac1), str(LIB), str(record or ""), str(proxy), str(fail_with or "")], env=env,
                           capture_output=True, text=True, timeout=120)
        log = ac1 / "walk.log"
        r.everything = r.stdout + r.stderr + read(log) + read(ac1 / "steps" / "00-clone.txt")
        return r

    def run_demo(self, url, fail_with=None):
        """把演示脚本里 clone 那一段（从开关那一行到取 clone 下来的目录之前）和它自己的 user() 原样拿出来，接在真的 ac1-lib.sh 后面跑。
        演示脚本会先删掉模拟机的 home 再建，所以「不让连外网」那份 git 配置由包了一层的 user() 在每条命令之前放回去（测试员的仪器）。
        给了 fail_with（一个文件的路径），第一次 user（clone）不出声地失败：把那个文件的内容打到标准错误，退出码 128。"""
        text = DEMO.read_text(encoding="utf-8")
        user_fn = span(text, "user() {", lambda l: l == "}")
        fragment = cut(text, 'DEMO_CLONE_URL="${DEMO_CLONE_URL:-', lambda l: l.startswith("CLONE_DIR="))
        script = textwrap.dedent('''
            set -u
            RUN="$1"; AC1="$RUN"; export AC1; APPIMAGE="$RUN/dummy-appimage"; export APPIMAGE; PROXY_FILE="$3"; FAIL_TEXT="$4"; DID=0
            echo x > "$APPIMAGE"; mkdir -p "$RUN/steps"
            . "$2"
            since() { echo 0; }
            mark() { printf '%s\\n' "$*" | tee -a "$RUN/demo.log"; }
            ok()   { mark "  OK   $*"; }
            bad()  { mark "  FAIL $*"; }
            v_abort() { mark "ABORTED：$*"; }
        ''') + user_fn + textwrap.dedent('''
            eval "$(declare -f user | sed '1s/^user/user_real/')"
            user() { cat "$PROXY_FILE" > "$CLONE_HOME/.gitconfig" 2>/dev/null; if [ -n "$FAIL_TEXT" ] && [ "$DID" = 0 ]; then DID=1; cat "$FAIL_TEXT" >&2; return 128; fi; user_real "$@"; }
        ''') + fragment + textwrap.dedent('''
            printf 'SHA=%s\\nKIND=%s\\n' "$REPO_SHA" "$CLONE_KIND"
        ''')
        proxy = Path(self.tmp) / "proxy.gitconfig"
        proxy.write_text(DEAD_PROXY, encoding="utf-8")
        env = dict(os.environ, DEMO_CLONE_URL=url)
        r = subprocess.run(["bash", "-c", script, "t", str(self.tmp), str(LIB), str(proxy), str(fail_with or "")], env=env, capture_output=True, text=True, timeout=120)
        r.everything = r.stdout + r.stderr + read(Path(self.tmp) / "demo.log") + read(Path(self.tmp) / "steps" / "00-clone.txt")
        return r


class CloneKindLib(unittest.TestCase):
    """scripts/lib/clone-source.sh：三份脚本共用的那一份「输出里怎么称呼 clone 的地址」。"""
    CASES = [
        ("https://example.invalid/owner/repo.git", "https://example.invalid/owner/repo.git"),
        ("http://example.invalid/o/r", "http://example.invalid/o/r"),
        ("git://example.invalid/o/r", "git://example.invalid/o/r"),
        ("git@github.com:owner/repo.git", "git@github.com:owner/repo.git"),      # scp 的写法，@ 前面是用户名
        # 带着用户名或令牌的地址：哪一种协议都一样（只守 https 的话，http、git、ssh 的会漏——审查者的变异 R02、R11 存活过）
        ("https://x-access-token:" + SECRET + "@example.invalid/o/r.git", MASKED),
        ("http://x-access-token:" + SECRET + "@example.invalid/o/r", MASKED),
        ("git://x-access-token:" + SECRET + "@example.invalid/o/r", MASKED),
        ("ssh://x-access-token:" + SECRET + "@example.invalid/o/r", MASKED),
        ("https://" + SECRET + "@example.invalid/o/r.git", MASKED),
        ("ssh://git@example.invalid/o/r.git", MASKED),                            # 只有用户名的也归到这里：分不清，宁可不写
        # 地址后面带着查询串或片段：里面可能有令牌
        ("https://example.invalid/o/r.git?token=" + SECRET, QUERY),
        ("http://example.invalid/o/r#" + SECRET, QUERY),
        ("git@github.com:owner/repo.git?token=" + SECRET, QUERY),               # scp 的写法后面带着查询串：也不写（只读复核指出以前漏了这一支）
        ("git@github.com:owner/repo.git#" + SECRET, QUERY),
        ("ssh://example.invalid/o/r.git", "ssh://example.invalid/o/r.git"),     # 不带用户名的 ssh 地址：原样
        ("/tmp/nowhere/a@b/repo", LOCAL),                                       # 路径里带 @ 的仍是路径
        ("deploy@example.invalid:owner/repo.git", LOCAL),                       # @ 前面不是 git 的 scp 写法不认识：当路径，不写
        # 路径：可能是个人目录。带着 ? 或 # 的路径也是路径
        ("/tmp/nowhere/repo", LOCAL),
        ("../some/checkout", LOCAL),
        ("file:///tmp/nowhere/repo", LOCAL),
        ("/tmp/nowhere/repo?x=1#y", LOCAL),
    ]

    def kind(self, url):
        out = subprocess.run(["bash", "-c", '. "$1"; clone_kind "$2"', "t", str(CLONE_LIB), url], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def test_it_names_each_kind_of_address(self):
        bad = []      # 一种地址没对上就记下来，最后一起报（不用 subTest：它的父测试在子项失败时仍记成通过）
        for url, kind in self.CASES:
            got = self.kind(url)
            if got != kind + "\n" or (kind != url and (url in got or SECRET in got)):
                bad.append((url, got))
        self.assertEqual(bad, [])

    def test_a_failure_note_names_the_exit_code_and_the_kind_but_not_the_address(self):
        url = "https://example.invalid/o/r.git?token=" + SECRET
        out = subprocess.run(["bash", "-c", '. "$1"; clone_failed_note 128 "$(clone_kind "$2")"', "t", str(CLONE_LIB), url],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout, "git clone 失败（rc=128）。它的报错不收：里面会带着 clone 的地址（clone 来源：%s）\n" % QUERY)
        self.assertNotIn(SECRET, out.stdout)

    def test_the_library_only_defines_functions(self):
        out = subprocess.run(["bash", str(CLONE_LIB)], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0)   # 被点进去只定义函数，不做事
        self.assertEqual(out.stdout, "")

    def test_the_three_scripts_take_the_name_from_the_library_and_keep_no_copy_of_their_own(self):
        for rel in (WALK, ACCEPT, DEMO):
            text = rel.read_text(encoding="utf-8")
            with self.subTest(script=str(rel.relative_to(ROOT))):
                self.assertIn('CLONE_KIND="$(clone_kind "$', text)
                self.assertNotIn('CLONE_KIND="本地检出"', text)            # 自己的那一份判断不能再留着
                self.assertNotIn('CLONE_KIND="$AC1_CLONE_URL"', text)
                self.assertNotIn('CLONE_KIND="$CLONE"', text)
                self.assertNotIn('CLONE_KIND="$DEMO_CLONE_URL"', text)
        # 走查和演示脚本经 ac1-lib.sh 取；取不到就不接着跑（退出码 2），不悄悄退回「地址原样写」
        lib = LIB.read_text(encoding="utf-8")
        self.assertIn('scripts/lib/clone-source.sh', lib)
        self.assertIn("declare -F clone_kind", lib)
        self.assertIn("declare -F clone_failed_note", lib)       # 三个函数都要认：失败时先问 clone_stderr_safe，再靠后一个换掉 git 的报错
        self.assertIn("declare -F clone_stderr_safe", lib)
        self.assertIn('scripts/lib/clone-source.sh', ACCEPT.read_text(encoding="utf-8"))
        self.assertIn("declare -F clone_kind", ACCEPT.read_text(encoding="utf-8"))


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
        sha = make_repo(src)
        r = self.run_walk(str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SHA=%s\n" % sha, r.stdout)           # 结论行里的 repo 就是 clone 到的那个提交
        self.assertIn("FAILS=0\n", r.stdout)
        self.assertIn("KIND=%s\n" % LOCAL, r.stdout)
        self.assertTrue((Path(self.tmp) / "ac1" / "home" / "Hivebot" / ".git").exists())   # 目录名固定叫 Hivebot（clone 本地路径时默认名字不是它）
        self.assertIn("clone 来源：%s" % LOCAL, r.stdout)
        for needle in (str(src), "被测 仓库", "repo with spaces"):       # 路径不进任何输出
            self.assertNotIn(needle, r.everything)
            self.assertNotIn(needle, read(Path(self.tmp) / "ac1" / "steps" / "00-clone.txt"))

    def test_an_address_is_written_as_itself_unless_it_carries_a_secret(self):
        cases = [(u, k) for u, k in CloneKindLib.CASES]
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

    def test_when_the_clone_fails_because_of_a_local_path_the_path_stays_out_of_the_output(self):
        # git 的报错里带着路径（fatal: repository '<路径>' does not exist）：只读审查者的探针查出来的
        src = Path(self.tmp) / "个人的 检出[1]*?"
        r = self.run_walk(str(src))
        self.assertEqual(r.returncode, 0, r.stderr)                    # 走查脚本不因为这一步退出，是记一条 FAIL
        self.assertIn("FAILS=1\n", r.stdout)
        self.assertIn("W1a git clone rc=128", r.everything)           # 真的是因为仓库不存在而失败
        clone_out = read(Path(self.tmp) / "ac1" / "steps" / "00-clone.txt")
        self.assertIn("git clone 失败（rc=128）。它的报错不收", clone_out)
        self.assertIn("clone 来源：" + LOCAL, clone_out)
        for needle in (str(src), "个人的 检出", "does not exist"):
            self.assertNotIn(needle, r.everything)

    def test_when_the_clone_fails_because_of_a_token_in_the_query_string_it_stays_out_of_the_output(self):
        url = "https://example.invalid/o/r.git?token=" + SECRET
        r = self.run_walk(url)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FAILS=1\n", r.stdout)
        self.assertIn("W1a git clone rc=128", r.everything)
        self.assertIn("KIND=%s\n" % QUERY, r.stdout)
        clone_out = read(Path(self.tmp) / "ac1" / "steps" / "00-clone.txt")
        self.assertIn("git clone 失败（rc=128）。它的报错不收", clone_out)
        self.assertIn("clone 来源：" + QUERY, clone_out)
        self.assertNotIn(SECRET, r.everything)
        self.assertNotIn("example.invalid", r.everything)

    def test_when_the_clone_fails_with_an_address_that_may_be_written_the_output_is_kept(self):
        # 地址本来就可以写（不带令牌的地址）：失败时 git 的报错照收，排错要靠它
        url = "https://example.invalid/o/r.git"
        r = self.run_walk(url)
        self.assertIn("FAILS=1\n", r.stdout)
        self.assertIn("W1a git clone rc=128", r.everything)
        clone_out = read(Path(self.tmp) / "ac1" / "steps" / "00-clone.txt")
        self.assertIn("unable to access", clone_out)
        self.assertIn(url, clone_out)
        self.assertNotIn("它的报错不收", clone_out)

    def test_the_conclusion_lines_say_where_the_repo_was_cloned_from(self):
        text = WALK.read_text(encoding="utf-8")
        for first in ('mark "RESULT: PASS on DS-Bot ', 'mark "RESULT: FAIL ($FAILS) on DS-Bot '):
            L = [l for l in text.splitlines() if first in l]      # PASS 那一行前面还有 if，不在行首
            self.assertEqual(len(L), 1, first)
            self.assertIn("（repo $REPO_SHA；$os；运行目录 $AC1；clone 来源：$CLONE_KIND）", L[0])


class DemoCloneSource(Tmp):
    def test_by_default_it_still_clones_the_public_repo_that_the_readme_names(self):
        text = DEMO.read_text(encoding="utf-8")
        m = re.search(r'^DEMO_CLONE_URL="\$\{DEMO_CLONE_URL:-([^}]*)\}"', text, re.M)
        self.assertIsNotNone(m, "没有带默认值的 DEMO_CLONE_URL 这一行")
        self.assertEqual(m.group(1), PUBLIC)
        others = [l for l in text.splitlines() if PUBLIC in l and not l.startswith("#") and not l.startswith('DEMO_CLONE_URL="')]
        self.assertEqual(others, [])

    def test_it_names_the_checkout_it_is_pointed_at_without_its_path(self):
        src = Path(self.tmp) / "被测 仓库" / "demo repo"
        sha = make_repo(src)
        r = self.run_demo(str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SHA=%s\n" % sha, r.stdout)
        self.assertIn("D1 取仓库：git clone（%s；各遍共用）" % LOCAL, r.everything)   # 以前这一行原样写地址
        self.assertIn("clone 好了", r.everything)
        self.assertNotIn("ABORTED", r.everything)
        self.assertNotIn("  FAIL ", r.everything)
        for needle in (str(src), "被测 仓库", "demo repo"):
            self.assertNotIn(needle, r.everything)

    def test_an_address_is_written_as_itself_unless_it_may_carry_a_secret(self):
        bad = []
        for i, (url, kind) in enumerate(CloneKindLib.CASES):
            if kind == url or kind == LOCAL or not url.startswith(("http://", "https://")):
                continue      # 这两类的成功和失败各有专门的用例；只有 http、https 走得通「指向一个没有服务的口」（git://、ssh:// 不走 http 代理，会去等网络）
            r = self.run_demo(url)
            if "KIND=%s\n" % kind not in r.stdout or "D1 取仓库：git clone（%s；各遍共用）" % kind not in r.everything:
                bad.append((url, "输出里写的来源不对", [l for l in r.everything.splitlines() if "D1 取仓库" in l or l.startswith("KIND=")]))
            if url in r.everything or SECRET in r.everything:
                bad.append((url, "不该写的地址或令牌写进了输出", ""))
        self.assertEqual(bad, [])

    def test_the_conclusion_line_does_not_write_the_address(self):
        # 只读复核的变异：演示脚本的结论行（verdict_label）里写地址。演示脚本的结论行在测试里跑不到（测试只接了 clone 那一段），只能静态守。
        # 地址只在四处用到：定义那一行、交给 clone_kind 那一行、交给 git clone 那一行（当位置参数）、失败时那一行的比较。
        text = DEMO.read_text(encoding="utf-8")
        L = [l for l in text.splitlines() if l.startswith('verdict_label "DS-Bot ')]
        self.assertEqual(len(L), 1, L)
        self.assertIn("（repo $REPO_SHA；", L[0])
        self.assertNotIn("CLONE", L[0])
        defs = [l for l in text.splitlines() if l.startswith('DEMO_CLONE_URL="')]
        self.assertEqual(len(defs), 1)      # 定义那一行：默认还是教程写的公开地址
        self.assertTrue(defs[0].startswith('DEMO_CLONE_URL="${DEMO_CLONE_URL:-%s}"' % PUBLIC), defs[0])
        users = [l for l in text.splitlines() if "$DEMO_CLONE_URL" in l and not l.lstrip().startswith("#")]
        self.assertEqual([l.split()[0] for l in users], ['CLONE_KIND="$(clone_kind', "user", "["], users)
        # 清单的汇总头、走查和演示的 D1 行、结论行：写的都是 CLONE_KIND，不是地址
        for first in ('mark "RESULT: PASS on DS-Bot ', 'mark "RESULT: FAIL ($FAILS) on DS-Bot '):
            line = [l for l in WALK.read_text(encoding="utf-8").splitlines() if first in l][0]
            self.assertIn("clone 来源：$CLONE_KIND）", line)

    def test_when_the_clone_fails_because_of_a_local_path_the_path_stays_out_of_the_output(self):
        src = Path(self.tmp) / "个人的 检出[1]*?"
        r = self.run_demo(str(src))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("KIND=%s\n" % LOCAL, r.stdout)
        self.assertIn("clone 失败 rc=128", r.everything)
        self.assertIn("ABORTED", r.everything)
        self.assertIn("git clone 失败（rc=128）。它的报错不收", r.everything)
        for needle in (str(src), "个人的 检出", "does not exist"):
            self.assertNotIn(needle, r.everything)

    def test_when_the_clone_fails_with_an_address_that_may_be_written_the_output_is_kept(self):
        # 地址本来就可以写（不带令牌的地址）：失败时 git 的报错照收，结论里那一行引得到它，排错要靠它
        url = "https://example.invalid/o/r.git"
        r = self.run_demo(url)
        self.assertRegex(r.everything, r"(?m)^  FAIL clone 失败 rc=128：[^\\n]*unable to access")
        self.assertIn(url, r.everything)
        self.assertNotIn("它的报错不收", r.everything)

    def test_when_the_clone_fails_because_of_a_token_in_the_query_string_it_stays_out_of_the_output(self):
        url = "https://example.invalid/o/r.git?token=" + SECRET
        r = self.run_demo(url)
        self.assertIn("KIND=%s\n" % QUERY, r.stdout)
        self.assertIn("clone 失败 rc=128", r.everything)
        self.assertNotIn(SECRET, r.everything)
        self.assertNotIn("example.invalid", r.everything)


class ChecklistCloneSource(Tmp):
    def setUp(self):
        super().setUp()
        repo = Path(self.tmp) / "被测的 检出"       # 路径带空格：传参数的时候不能被切碎
        self.repo = repo
        make_repo(repo)
        (repo / "scripts/lib").mkdir(parents=True)
        shutil.copy(CLONE_LIB, repo / "scripts/lib/clone-source.sh")
        w = repo / FAKE_WALK
        w.parent.mkdir(parents=True)
        # 假的走查脚本：先打一行更早的 RESULT（repo 2222222），再打这一步自己的结论行——清单要读的是最后一行
        w.write_text('#!/usr/bin/env bash\n'
                     'printf "walk saw AC1_CLONE_URL=[${AC1_CLONE_URL-<unset>}]\\n"\n'
                     '[ "${FAKE_WALK_RESULT-}" = fail ] && { printf "[%s] RESULT: FAIL (3) on DS-Bot x（repo %s；测试机）\\n" "$(date +%T)" "${FAKE_WALK_SHA:-$(git rev-parse --short=7 HEAD)}"; exit 1; }\n'
                     '[ "${FAKE_WALK_RESULT-}" = none ] || { printf "[%s] RESULT: PASS on DS-Bot x（repo 2222222；测试机）\\n" "$(date +%T)"; '
                     'printf "[%s] RESULT: PASS on DS-Bot x（repo %s；测试机）\\n" "$(date +%T)" '
                     '"${FAKE_WALK_SHA:-$(git rev-parse --short=7 HEAD)}"; }\n', encoding="utf-8")
        d = repo / FAKE_DEMO
        d.parent.mkdir(parents=True)
        d.write_text('#!/usr/bin/env bash\n'
                     'printf "demo saw DEMO_CLONE_URL=[${DEMO_CLONE_URL-<unset>}]\\n"\n'
                     '[ "${FAKE_DEMO_RESULT-}" = none ] || { printf "[%s] RESULT: PASS on DS-Bot x × 1（repo 1111111；测试机）\\n" "$(date +%T)"; '
                     'printf "[%s] RESULT: PASS on DS-Bot x × 1（repo %s；测试机）\\n" "$(date +%T)" '
                     '"${FAKE_DEMO_SHA:-$(git rev-parse --short=7 HEAD)}"; }\n', encoding="utf-8")
        text = ACCEPT.read_text(encoding="utf-8")
        self.parts = [
            span(text, '. "$REPO/scripts/lib/clone-source.sh"', lambda l: True),      # 清单自己取库的那一行：取不到就退出 2
            span(text, 'CLONE="${ACCEPT_CLONE_URL:-', lambda l: l.startswith('CLONE_KIND="$(clone_kind "$CLONE")"')),
            span(text, 'CLONE_KIND="$(clone_kind "$CLONE")"', lambda l: l.rstrip().endswith('tee -a "$SUMMARY"')),
            span(text, "step() {", lambda l: l == "}"),
            span(text, "step 11-clean-install-walk ", lambda l: True),
            span(text, "step 12-demo ", lambda l: True),
            cut(text, "# 第 11、12 步克隆到的提交", lambda l: l.startswith("X1=$(xvfb_n)")),
        ]
        self.last = span(text, '[ "$FAIL_N" = 0 ] && [ "$X1" -le "$X0" ]', lambda l: True)      # 清单的最后一行：退出码

    def run_checklist(self, url=..., **fake):
        script = textwrap.dedent('''
            set -u
            cd "$1"
            REPO="$1"; E="$REPO/work/p10-product-polish/evidence"; R="$2"; OUT="$R/out"; SUMMARY="$R/summary.txt"; APPIMAGE=dummy-appimage
            mkdir -p "$OUT"; : > "$SUMMARY"; PASS_N=0; FAIL_N=0; X0=0; X1=0
        ''') + "\n".join(self.parts) + '\necho "PASS_N=$PASS_N FAIL_N=$FAIL_N"\n' + self.last + "\n"
        env = dict(os.environ)
        env.pop("ACCEPT_CLONE_URL", None)
        env.update(fake)
        if url is not ...:
            env["ACCEPT_CLONE_URL"] = url
        r = Path(self.tmp) / "r"
        out = subprocess.run(["bash", "-c", script, "t", str(self.repo), str(r)], env=env, capture_output=True, text=True, timeout=60)
        out.summary = (r / "summary.txt").read_text(encoding="utf-8")
        out.steps = {n: (r / "out" / (n + ".txt")).read_text(encoding="utf-8") for n in ("11-clean-install-walk", "12-demo")}   # step() 把每一步的输出写进文件，不在标准输出里
        out.everything = out.stdout + out.stderr + out.summary
        return out

    def head(self):
        return subprocess.run(["git", "-C", str(self.repo), "rev-parse", "--short=8", "HEAD"], capture_output=True, text=True).stdout.strip()

    def test_by_default_both_steps_clone_the_checkout_under_test(self):
        out = self.run_checklist()
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % self.repo, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % self.repo, out.steps["12-demo"])
        self.assertIn("PASS_N=2 FAIL_N=0", out.stdout)
        for step in ("11-clean-install-walk", "12-demo"):
            self.assertEqual(len([l for l in out.summary.splitlines() if l.startswith(step) and "一致" in l and "rc=0" in l]), 1, step)
        self.assertIn("clone 自：" + LOCAL, out.summary)
        for step in ("11-clean-install-walk", "12-demo"):      # 清单自己核对：这一步克隆到的提交就是被测的提交（缩写长短可以不一样）
            m = re.search(r"第 %s 步克隆到的提交：([0-9a-f]+)；被测的提交：([0-9a-f]+)；一致$" % step, out.summary, re.M)
            self.assertIsNotNone(m, out.summary)
            self.assertEqual(m.group(2), self.head())
            self.assertTrue(self.head().startswith(m.group(1)), (m.group(1), self.head()))
        for needle in (str(self.repo), PUBLIC):
            self.assertNotIn(needle, out.everything)      # 汇总里只说「本地检出」，不写本地的路径

    def test_an_address_given_to_the_checklist_reaches_both_steps_and_is_not_compared(self):
        out = self.run_checklist(PUBLIC)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % PUBLIC, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % PUBLIC, out.steps["12-demo"])
        self.assertIn("clone 自：%s" % PUBLIC, out.summary)
        for step in ("11-clean-install-walk", "12-demo"):
            self.assertNotIn("第 %s 步克隆到的提交" % step, out.summary)      # 设了 ACCEPT_CLONE_URL：那是冲着别的仓库去的，不比

    def test_an_scp_style_address_is_written_as_itself(self):
        url = "git@github.com:owner/repo.git"          # scp 的写法：@ 前面是用户名，不是令牌
        out = self.run_checklist(url)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % url, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % url, out.steps["12-demo"])
        self.assertIn("clone 自：%s" % url, out.summary)

    def test_an_address_with_a_secret_reaches_the_steps_but_not_the_summary(self):
        url = "http://x-access-token:" + SECRET + "@example.invalid/o/r"     # http：以前只守 https 的会漏
        out = self.run_checklist(url)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % url, out.steps["11-clean-install-walk"])
        self.assertIn("demo saw DEMO_CLONE_URL=[%s]" % url, out.steps["12-demo"])
        self.assertIn("clone 自：%s" % MASKED, out.summary)
        self.assertNotIn(SECRET, out.everything)

    def test_an_address_with_a_query_string_reaches_the_steps_but_not_the_summary(self):
        url = "https://example.invalid/o/r.git?token=" + SECRET
        out = self.run_checklist(url)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("walk saw AC1_CLONE_URL=[%s]" % url, out.steps["11-clean-install-walk"])
        self.assertIn("clone 自：%s" % QUERY, out.summary)
        self.assertNotIn(SECRET, out.everything)
        self.assertNotIn("example.invalid", out.everything)

    def test_a_step_that_tested_another_commit_is_reported_and_counted(self):
        # 这就是 K-075 的样子：这一步走完了、rc=0，可它测的不是被测的提交。以前只有人读输出才看得出来。
        out = self.run_checklist(FAKE_WALK_SHA="0000000")
        self.assertEqual(out.returncode, 1, out.stderr)      # 多算的那一步不一致也进退出码（最后一行）
        self.assertIn("PASS_N=2 FAIL_N=1", out.stdout)      # rc 都对（PASS_N=2）；克隆到的提交对不上的那一步多算一步不一致
        self.assertRegex(out.summary, r"(?m)^第 11-clean-install-walk 步克隆到的提交：0000000；被测的提交：%s；不一致$" % self.head())
        self.assertRegex(out.summary, r"(?m)^第 12-demo 步克隆到的提交：[0-9a-f]+；被测的提交：%s；一致$" % self.head())

    def test_a_failed_walk_line_is_read_too(self):
        # 只读复核指出：走查不过的那一行是「RESULT: FAIL (N) on DS-Bot …」，旧模式读不到，汇总里写成「没读到」——其实走到了。
        # 这一步 rc 不对，已经算过一遍不一致；克隆到的提交读得到，是对的就说一致（不会多算）。
        out = self.run_checklist(FAKE_WALK_RESULT="fail")
        self.assertEqual(out.returncode, 1, out.stderr)
        self.assertIn("PASS_N=1 FAIL_N=1", out.stdout)
        self.assertIn("第 11-clean-install-walk 步克隆到的提交：%s；被测的提交：%s；一致" % (self.head()[:7], self.head()), out.summary)
        self.assertNotIn("没读到", out.summary)

    def test_a_longer_abbreviation_on_the_cloned_side_is_still_the_same_commit(self):
        # 只读复核的变异：缩写的比较只留一个方向。克隆下来的那份是 40 位、被测的这份是 8 位：也要认成同一个提交
        full = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        self.assertEqual(len(full), 40)
        out = self.run_checklist(FAKE_WALK_SHA=full)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("第 11-clean-install-walk 步克隆到的提交：%s；被测的提交：%s；一致" % (full, self.head()), out.summary)

    def test_when_the_commit_under_test_cannot_be_read_nothing_is_claimed(self):
        # 只读复核指出：读不到被测的提交（HEAD_SHA 为空）时，后半个比较恒真、会写「一致」。要明说没有核对，不说一致。
        out = self.run_checklist(GIT_DIR="/nonexistent-git-dir")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("读不到被测的提交", out.summary)
        self.assertEqual([l for l in out.summary.splitlines() if "步克隆到的提交" in l and l.rstrip().endswith("一致")], [])

    def test_those_lines_come_before_the_last_two_lines_of_the_summary(self):
        # 读汇总的脚本取的是最后两行（「结束时」「和期望一致的步骤」）：核对的这几行加在它们前面
        text = ACCEPT.read_text(encoding="utf-8")
        self.assertLess(text.index("# 第 11、12 步克隆到的提交"), text.index("X1=$(xvfb_n)"))
        self.assertLess(text.index("X1=$(xvfb_n)"), text.index('echo "结束时：'))

    def test_a_step_that_never_reached_its_conclusion_line_is_only_reported(self):
        out = self.run_checklist(FAKE_WALK_RESULT="none")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("PASS_N=2 FAIL_N=0", out.stdout)      # 没读到不重复算（那一步 rc 对不对已经算过一遍了）
        self.assertIn("第 11-clean-install-walk 步克隆到的提交：无；被测的提交：%s；没读到" % self.head(), out.summary)
        self.assertIn("第 12-demo 步克隆到的提交：", out.summary)


if __name__ == "__main__":
    unittest.main()


class CloneFailureOutput(Tmp):
    """K-085（第 40 轮）：clone 失败时 git 的报错收不收，只看报错本身里有没有不该写的地址。
    用的报错是第 39 轮 K-079 实测留下的原样输出（m28 的 k079/）：那一次地址本身带着查询串里的令牌，被 clone_kind 挡住了；
    地址本身不带令牌、服务器把它重定向到带令牌的地址之后又失败的，以前没有防护——报错里带着重定向后的地址，会原样收进输出。"""
    REDIRECT = K079 / "http-redirect" / "stderr.txt"       # 报错两行都带着令牌（「asked for」「redirect」）
    NOT_FOUND = K079 / "http-404" / "stderr.txt"           # 普通的失败：仓库不存在，报错里只有不带令牌的地址
    WRONG_TOKEN = K079 / "https-userinfo-wrong" / "stderr.txt"   # 口令不对：git 自己把用户名和令牌去掉了
    FRAGMENT = K079 / "http-fragment" / "stderr.txt"       # 地址里带着片段：片段原样打印
    PLAIN = "https://example.invalid/o/r.git"              # 地址本身可以写（不带令牌）

    def lib_says(self, text):
        f = Path(self.tmp) / "stderr.txt"
        f.write_text(text, encoding="utf-8")
        r = subprocess.run(["bash", "-c", '. "$1"; clone_stderr_safe "$2" && echo SAFE || echo UNSAFE', "t", str(CLONE_LIB), str(f)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        return r.stdout.strip()

    def test_a_report_that_names_a_redirected_address_with_a_token_is_not_kept(self):
        self.assertEqual(self.lib_says(self.REDIRECT.read_text(encoding="utf-8")), "UNSAFE")

    def test_a_report_that_names_an_address_with_a_username_or_a_fragment_is_not_kept(self):
        self.assertEqual(self.lib_says(self.FRAGMENT.read_text(encoding="utf-8")), "UNSAFE")
        self.assertEqual(self.lib_says("Cloning into 'clone'...\nfatal: unable to access 'https://user:" + SECRET
                                       + "@example.invalid/o/r.git/': The requested URL returned error: 403\n"), "UNSAFE")

    def test_an_ordinary_failure_is_still_kept(self):
        # 排错要靠 git 的报错：仓库不存在、口令不对这两种，报错里的地址不带令牌（用户名和令牌 git 自己去掉了）
        for f in (self.NOT_FOUND, self.WRONG_TOKEN):
            with self.subTest(which=f.parent.name):
                text = f.read_text(encoding="utf-8")
                self.assertNotIn(K079_TOKEN, text)
                self.assertEqual(self.lib_says(text), "SAFE")

    def test_it_fails_closed_when_the_report_cannot_be_read(self):
        r = subprocess.run(["bash", "-c", '. "$1"; clone_stderr_safe "$2/no-such-file.txt" && echo SAFE || echo UNSAFE', "t", str(CLONE_LIB), str(Path(self.tmp))],
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "UNSAFE")

    def test_a_directory_is_not_safe_either(self):
        # 只读审查的不阻塞第 6 条：grep 自己出错（比如传进来的是目录）时，以前那一行取反之后当成「没有不安全的地址」
        r = subprocess.run(["bash", "-c", '. "$1"; clone_stderr_safe "$2" && echo SAFE || echo UNSAFE', "t", str(CLONE_LIB), str(Path(self.tmp))],
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "UNSAFE")

    def test_the_walk_and_the_demo_ask_before_keeping_a_failed_clone_output(self):
        for rel in (WALK, DEMO):
            with self.subTest(script=str(rel.relative_to(ROOT))):
                self.assertEqual(rel.read_text(encoding="utf-8").count("clone_stderr_safe"), 1)


class WalkRedirectLeak(Tmp):
    def clone_out(self):
        return read(Path(self.tmp) / "ac1" / "steps" / "00-clone.txt")

    def test_when_the_report_names_a_redirected_address_with_a_token_the_token_stays_out(self):
        err = (K079 / "http-redirect" / "stderr.txt").read_text(encoding="utf-8")
        r = self.run_walk("https://example.invalid/o/r.git", fail_with=err)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("FAILS=1\n", r.stdout)
        self.assertIn("W1a git clone rc=128", r.everything)           # 是因为 clone 失败，不是别的
        self.assertIn("KIND=https://example.invalid/o/r.git\n", r.stdout)   # 地址本身可以写，输出里照写
        self.assertIn("git clone 失败（rc=128）。它的报错不收", self.clone_out())
        self.assertNotIn(K079_TOKEN, r.everything)
        self.assertNotIn("redirect:", r.everything)

    def test_when_the_report_carries_no_secret_it_is_still_kept(self):
        err = (K079 / "http-404" / "stderr.txt").read_text(encoding="utf-8")
        r = self.run_walk("https://example.invalid/o/r.git", fail_with=err)
        self.assertIn("W1a git clone rc=128", r.everything)
        self.assertIn("not found", self.clone_out())
        self.assertNotIn("它的报错不收", self.clone_out())


class DemoRedirectLeak(Tmp):
    def clone_out(self):
        return read(Path(self.tmp) / "steps" / "00-clone.txt")

    def test_when_the_report_names_a_redirected_address_with_a_token_the_token_stays_out(self):
        err = (K079 / "http-redirect" / "stderr.txt").read_text(encoding="utf-8")
        r = self.run_demo("https://example.invalid/o/r.git", fail_with=err)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("KIND=https://example.invalid/o/r.git\n", r.stdout)
        self.assertRegex(r.everything, r"(?m)^  FAIL clone 失败 rc=128：git clone 失败")
        self.assertIn("ABORTED", r.everything)
        self.assertNotIn(K079_TOKEN, r.everything)
        self.assertNotIn("redirect:", r.everything)

    def test_when_the_report_carries_no_secret_it_is_still_kept(self):
        err = (K079 / "http-404" / "stderr.txt").read_text(encoding="utf-8")
        r = self.run_demo("https://example.invalid/o/r.git", fail_with=err)
        self.assertRegex(r.everything, r"(?m)^  FAIL clone 失败 rc=128：[^\n]*not found")
        self.assertNotIn("它的报错不收", r.everything)
