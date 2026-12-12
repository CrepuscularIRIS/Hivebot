#!/usr/bin/env python3
"""crash-probe.mjs 的 newpart-idle（第 38 轮，K-081）：超时的时候要带上最后一次 new-part 的返回。
第 4 遍入库的验收清单第 5 步不过，输出里只有「timeout」，看不出是被什么拦下的——其实是一件没做完的委派和一个没回答的提问。
做法：把探针里这一段原样切下来，接在替身上用 node 跑（evaluate 按顺序给出返回，两次之间只等几毫秒）。"""
import json
import subprocess
import unittest
from pathlib import Path

PROBE = Path(__file__).resolve().parent.parent.parent / "work/p10-product-polish/evidence/m3-crash-recovery-2026-12-08/scripts/crash-probe.mjs"
REFUSED = '{"ok":false,"error":{"code":"bot/refused","message":"Wait for the current turn to finish before starting a new part"}}'
OK = '{"ok":true,"value":{"sessionId":"session-new"}}'


class NewpartIdle(unittest.TestCase):

    def branch(self):
        text = PROBE.read_text(encoding="utf-8")
        a = text.index("// <newpart-idle>")
        b = text.index("// </newpart-idle>")
        return text[a:b]

    def run_probe(self, answers, ms):
        prelude = (
            "let a1 = 'chief', a2 = %d, lastPollErr = '', out = null\n"
            "const NEWPART_POLL_MS = 5\n"
            "const answers = %s\n"
            "const evaluate = async () => { const t = answers.shift(); if (t === '__ERR__') throw new Error('fetch failed'); return t }\n"
            "let process = { exitCode: 0 }\n" % (ms, json.dumps(answers)))
        r = subprocess.run(["node", "--input-type=module", "-e", prelude + self.branch()
                            + "\nconsole.log(JSON.stringify({ out, code: process.exitCode }))"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_success_returns_the_ok_line_and_0(self):
        got = self.run_probe([REFUSED, OK], 5000)
        self.assertEqual(got, {"out": OK, "code": 0})

    def test_timeout_carries_the_last_answer(self):
        got = self.run_probe([REFUSED, REFUSED, REFUSED], 1)
        self.assertEqual(got["code"], 4)
        self.assertTrue(got["out"].startswith("timeout（最后一次 new-part 的返回：" + REFUSED + "）"), got["out"])

    def test_timeout_when_the_page_evaluation_keeps_failing(self):
        got = self.run_probe(["__ERR__", "__ERR__", "__ERR__"], 1)
        self.assertEqual(got["code"], 4)
        self.assertIn("最后一次页面求值出错：fetch failed", got["out"])

    def test_timeout_keeps_the_last_answer_even_if_the_last_evaluation_failed(self):
        """先被拒、后来页面求值出错：最后一次的返回和最后一次的出错都要带出来（返回不能被后一次出错清掉）。"""
        got = self.run_probe([REFUSED] + ["__ERR__"] * 60, 60)      # 答案要够用完整个期限
        self.assertEqual(got["code"], 4)
        self.assertIn("（最后一次 new-part 的返回：" + REFUSED + "）", got["out"])
        self.assertIn("（最后一次页面求值出错：fetch failed）", got["out"])

    def test_the_poll_interval_and_the_default_timeout_are_pinned(self):
        """每 3 秒试一次、默认 60 秒：这两个数写在说明里（测试里为了快自己定成 5 毫秒，所以这里对原文断言）。"""
        text = PROBE.read_text(encoding="utf-8")
        self.assertIn("const NEWPART_POLL_MS = 3000\n", text)      # 连着换行符一起比：「3000」是「30000」的子串，只比子串钉不住
        self.assertIn("Number(a2 || 60000)", text)

    def test_the_old_timeout_wording_is_gone(self):
        self.assertNotIn("out = v ?? 'timeout'; if (!v)", PROBE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
