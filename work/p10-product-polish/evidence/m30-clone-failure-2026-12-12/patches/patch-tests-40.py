#!/usr/bin/env python3
import io, ast
p = '/tmp/bot-wt/r40/scripts/tests/clone_source_test.py'
s = io.open(p, encoding='utf-8').read()
def rep(o, n):
    global s
    assert s.count(o) == 1, (s.count(o), o[:60])
    s = s.replace(o, n)
rep(r'''输出里不写本地的路径（可能是个人目录），也不写带着用户名或令牌的地址。
''', r'''输出里不写本地的路径（可能是个人目录），也不写带着用户名或令牌的地址。
clone 失败时 git 的报错收不收（K-085，第 40 轮）：只看报错本身里有没有不该写的地址——同一串非空白字符里，:// 后面有 @、? 或 # 的就不收。
地址本身可以写、服务器却把它重定向到带令牌的地址之后又失败的，git 的报错里带着重定向后的地址，以前会原样收进输出。
''')
rep(r'''LOCAL = "本地检出"
''', r'''LOCAL = "本地检出"
K079 = EVID / "m28-post-merge-71-2026-12-12/k079"     # 第 39 轮 K-079 实测留下的 git 原样报错（里面是假令牌）
K079_TOKEN = "FAKE.token.for-K079"                   # 那一批实测用的假令牌：输出里出现它，就说明令牌进了输出
''')
rep(r'''    def run_walk(self, url, record=None):
        """把走查脚本里 clone 那几行原样拿出来，接在真的 ac1-lib.sh 后面跑。给了 record 就用一个只记参数的 user 代替真的。"""''',
    r'''    def run_walk(self, url, record=None, fail_with=None):
        """把走查脚本里 clone 那几行原样拿出来，接在真的 ac1-lib.sh 后面跑。给了 record 就用一个只记参数的 user 代替真的；
        给了 fail_with（一个文件的路径），第一次 user（clone）不出声地失败：把那个文件的内容打到标准错误，退出码 128。"""''')
rep(r'''            REC="$3"; if [ -n "$REC" ]; then user() { { printf -- '--\\n'; printf 'ARG=<%s>\\n' "$@"; } >> "$REC"; }; fi
''', r'''            REC="$3"; if [ -n "$REC" ]; then user() { { printf -- '--\\n'; printf 'ARG=<%s>\\n' "$@"; } >> "$REC"; }; fi
            FAIL_TEXT="$5"; DID=0; if [ -n "$FAIL_TEXT" ]; then user() { if [ "$DID" = 0 ]; then DID=1; cat "$FAIL_TEXT" >&2; fi; return 128; }; fi
''')
rep(r'''str(LIB), str(record or ""), str(proxy)], env=env,''', r'''str(LIB), str(record or ""), str(proxy), str(fail_with or "")], env=env,''')
rep(r'''    def run_demo(self, url):''', r'''    def run_demo(self, url, fail_with=None):''')
rep(r'''演示脚本会先删掉模拟机的 home 再建，所以「不让连外网」那份 git 配置由包了一层的 user() 在每条命令之前放回去（测试员的仪器）。"""''',
    r'''演示脚本会先删掉模拟机的 home 再建，所以「不让连外网」那份 git 配置由包了一层的 user() 在每条命令之前放回去（测试员的仪器）。
        给了 fail_with（一个文件的路径），第一次 user（clone）不出声地失败：把那个文件的内容打到标准错误，退出码 128。"""''')
rep(r'''APPIMAGE="$RUN/dummy-appimage"; export APPIMAGE; PROXY_FILE="$3"
''', r'''APPIMAGE="$RUN/dummy-appimage"; export APPIMAGE; PROXY_FILE="$3"; FAIL_TEXT="$4"; DID=0
''')
rep(r'''            user() { cat "$PROXY_FILE" > "$CLONE_HOME/.gitconfig" 2>/dev/null; user_real "$@"; }
''', r'''            user() { cat "$PROXY_FILE" > "$CLONE_HOME/.gitconfig" 2>/dev/null; if [ -n "$FAIL_TEXT" ] && [ "$DID" = 0 ]; then DID=1; cat "$FAIL_TEXT" >&2; return 128; fi; user_real "$@"; }
''')
rep(r'''["bash", "-c", script, "t", str(self.tmp), str(LIB), str(proxy)]''', r'''["bash", "-c", script, "t", str(self.tmp), str(LIB), str(proxy), str(fail_with or "")]''')
rep(r'''        self.assertIn("declare -F clone_failed_note", lib)       # 两个函数都要认：失败时靠后一个换掉 git 的报错
''', r'''        self.assertIn("declare -F clone_failed_note", lib)       # 三个函数都要认：失败时先问 clone_stderr_safe，再靠后一个换掉 git 的报错
        self.assertIn("declare -F clone_stderr_safe", lib)
''')
s = s.rstrip(chr(10)) + chr(10) + r'''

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
'''
ast.parse(s)
io.open(p, 'w', encoding='utf-8').write(s)
print('tests patched')
