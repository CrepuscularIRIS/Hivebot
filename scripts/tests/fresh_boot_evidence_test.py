#!/usr/bin/env python3
"""A3/A4 判据回归（4b922fde 复测 #5 的两个反例 + 正例）。

反例一（Chief 自写 marker）：旧判据「有 write 调用即算 worker」会把 Chief 误判成 worker → A4 假绿。
反例二（无关会话只调无关工具）：旧判据「调过落盘类工具」这种弱信号会被无关 bash 命中 → A4 假绿。
反例三（worker 的 kickoff 冒充主 bot 开场）：worker 由 create_bot 建成时也有同形的 kickoff 注入，
  且先于任何人类消息开口——A3 只认 state.json mainBotIds[0] 的会话，否则无 UI 流程也会假 PASS。
"""
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fresh_boot_evidence as evidence  # noqa: E402
from fresh_boot_evidence import (a4_trace, chief_view, fallback_residue, judge_native, judge_sessions,  # noqa: E402
                                 judge_store, main_bot_ids, trace_lines)


def assistant(text):
    return {"type": "assistant/message", "data": {"message": {"content": [{"type": "text", "text": text}]}}}


def human(text):
    return {"type": "user/message", "data": {"content": [{"type": "text", "text": text}],
                                           "source": {"kind": "user"}}}


def relay(text, role):
    # DS-Bot 转投进会话的 bot 消息（kickoff/handoff/reply 同形：source.kind=bot）
    return {"type": "user/message", "data": {"content": [{"type": "text", "text": text}],
                                             "source": {"kind": "bot", "form": "relay", "role": role}}}


def tool_call(name, arguments):
    return {"type": "tool/call", "data": {"name": name, "arguments": arguments}}


MARKER_WRITE = lambda: tool_call("write", {"file_path": "/ws/boot-check.txt", "content": "ok"})  # noqa: E731
DELEGATE = lambda: tool_call("create_bot", {"name": "w1"})  # noqa: E731


def kickoff_relay(text="[Bot team setup] greet"):
    # DS-Bot bot 的 kickoff 注入事件形状（会话文件实测：source.kind=bot, form=relay, role=kickoff）。
    # 主 bot 与 worker 的 kickoff 同形（worker 的是 "[Bot team setup] Chief just created you…"）——
    # 只有 state.json 的 mainBotIds 能区分谁是主 bot。
    return relay(text, "kickoff")


def judge(sessions, main=("chief",)):
    # A3 只对主 bot 会话判定：main = state.json 认定的主 bot 及其各聊天段的会话标识
    return judge_sessions(sessions, set(main))


class MainBotIdentity(unittest.TestCase):
    def test_main_bot_and_all_its_parts_only(self):
        raw = {"mainBotIds": ["chief"], "bots": {
            "chief": {"sessionId": "chief-part-2",
                       "openParts": [{"sessionId": "chief-part-3", "segments": [{"sessionId": "chief-part-1"}]}],
                       "segments": [{"sessionId": "chief-part-0"}]},
            "worker": {"sessionId": "w", "segments": [{"sessionId": "w-seg"}]}}}
        self.assertEqual(main_bot_ids(raw),
                         {"chief", "chief-part-2", "chief-part-3", "chief-part-1", "chief-part-0"})

    def test_blank_session_id_falls_back_to_bot_id(self):
        self.assertEqual(main_bot_ids({"mainBotIds": ["chief"], "bots": {"chief": {"sessionId": "  "}}}), {"chief"})

    def test_missing_or_broken_state_is_empty(self):
        self.assertEqual(main_bot_ids({}), set())
        self.assertEqual(main_bot_ids({"mainBotIds": []}), set())
        self.assertEqual(main_bot_ids({"mainBotIds": "chief"}), set())
        self.assertEqual(main_bot_ids(None), set())


class A4Causality(unittest.TestCase):
    def test_normal_delegation_all_pass(self):
        v = judge_sessions({
            "chief": [human("do it"), DELEGATE()],
            "worker": [MARKER_WRITE()],
        })
        self.assertTrue(v["A4-worker"])
        self.assertTrue(v["A4-chief"])

    def test_counterexample_chief_writes_marker_itself(self):
        # 复测 #5 反例：Chief 自写 marker（编排+落盘同会话）——worker 断言必须 FAIL，不得假绿
        v = judge_sessions({"chief": [human("fine, I'll do it"), DELEGATE(), MARKER_WRITE()]})
        self.assertFalse(v["A4-worker"])
        self.assertTrue(v["A4-chief"])

    def test_counterexample_unrelated_session_only_unrelated_tools(self):
        # 复测 #5 反例：另一会话只调无关工具（bash 读文件），无人真写 marker —— A4-worker 必须 FAIL
        v = judge_sessions({
            "chief": [human("go"), DELEGATE()],
            "bystander": [tool_call("bash", {"command": "grep boot-check /ws/log.txt || true"})],
        })
        self.assertFalse(v["A4-worker"])

    def test_bash_write_form_counts_grep_does_not(self):
        yes = judge_sessions({"w": [tool_call("bash", {"command": "echo ok > /ws/boot-check.txt"})]})
        no = judge_sessions({"w": [tool_call("bash", {"command": "cat /ws/boot-check.txt"})]})
        self.assertTrue(yes["A4-worker"])
        self.assertFalse(no["A4-worker"])

    def test_bash_redirect_away_from_marker_is_read_not_write(self):
        # 审查 F3：marker 只出现在读取源、重定向目标在别处——读取，不算落盘
        v = judge_sessions({"w": [tool_call("bash", {"command": "grep x /ws/boot-check.txt > /tmp/out.txt"})]})
        self.assertFalse(v["A4-worker"])

    def test_bash_tee_to_marker_counts(self):
        v = judge_sessions({"w": [tool_call("bash", {"command": "echo ok | tee /ws/boot-check.txt"})]})
        self.assertTrue(v["A4-worker"])

    def test_bash_quoted_redirect_target_counts(self):
        # 二轮：json.dumps 转义形态（\"boot-check.txt\"）不得截断目标——仍须命中 marker
        v = judge_sessions({"w": [tool_call("bash", {"command": 'echo ok > "boot-check.txt"'})]})
        self.assertTrue(v["A4-worker"])

    def test_bash_substring_tee_word_does_not_match(self):
        # 二轮：tee 无词边界时 "sometee" 子串误配——加 \\b 后不得命中
        v = judge_sessions({"w": [tool_call("bash", {"command": "sometee /ws/boot-check.txt"})]})
        self.assertFalse(v["A4-worker"])

    def test_write_content_mention_is_not_a_write(self):
        # content 里提及文件名不算——只有 path 类参数命中才绑因果
        v = judge_sessions({"w": [tool_call("write", {"file_path": "/ws/notes.md", "content": "see boot-check.txt"})]})
        self.assertFalse(v["A4-worker"])

    def test_json_string_arguments_form(self):
        # 真实事件流：arguments 常为 JSON 字符串形态
        v = judge_sessions({"w": [tool_call("write", json_string_if_needed())]})
        self.assertTrue(v["A4-worker"])


def json_string_if_needed():
    import json
    return json.dumps({"file_path": "/ws/boot-check.txt", "content": "ok"})


class A4Trace(unittest.TestCase):
    """K-019：A4-worker 偶发 FAIL 时要说得清是哪种情况——逐会话列出提到结果文件的调用、认不认得出、为什么没算数。"""

    def entry(self, trace, key):
        hits = [e for e in trace if e["session"] == key]
        self.assertEqual(len(hits), 1, "trace 里应当恰有一条 {}：{}".format(key, trace))
        return hits[0]

    def test_delegation_pass_scene_is_explained(self):
        trace = a4_trace({
            "chief": [human("do it"), DELEGATE()],
            "worker": [MARKER_WRITE()],
        }, {"chief"})
        chief, worker = self.entry(trace, "chief"), self.entry(trace, "worker")
        self.assertTrue(chief["main"])
        self.assertEqual(chief["reason"], "no-marker-call")
        self.assertEqual(chief["orchestration"], ["create_bot"])
        self.assertEqual(worker["reason"], "counted")
        self.assertEqual(worker["marker_calls"][0]["name"], "write")
        self.assertTrue(worker["marker_calls"][0]["recognized"])

    def test_chief_wrote_itself_is_distinguishable(self):
        # 反例：Chief 自己写了文件（编排与落盘在同一个会话）——诊断必须把它和「worker 没写」分开说
        trace = a4_trace({"chief": [DELEGATE(), MARKER_WRITE()]}, {"chief"})
        chief = self.entry(trace, "chief")
        self.assertEqual(chief["reason"], "orchestration-in-session")
        self.assertTrue(chief["writes_marker"])
        self.assertFalse(any(e["reason"] == "counted" for e in trace))

    def test_unrecognized_write_forms_are_visible(self):
        # 判据漏认的写入方式：cp / python / mv——都没有重定向到结果文件，_writes_marker 认不出
        for command in ("echo ok > /tmp/x && cp /tmp/x boot-check.txt",
                        "python3 -c \"open('boot-check.txt','w').write('ok')\"",
                        "echo ok > /tmp/x; mv /tmp/x ./boot-check.txt"):
            trace = a4_trace({"w": [tool_call("bash", {"command": command})]}, {"chief"})
            w = self.entry(trace, "w")
            self.assertEqual(w["reason"], "not-recognized", command)
            self.assertFalse(w["marker_calls"][0]["recognized"], command)
            self.assertIn("boot-check.txt", w["marker_calls"][0]["args_head"])

    def test_worker_that_also_used_a_team_tool_is_visible(self):
        # worker 写了文件，但同一个会话里还调了团队工具——按现行判据这个会话不算数，诊断要写明原因
        trace = a4_trace({"w": [tool_call("list_bots", {}), MARKER_WRITE()]}, {"chief"})
        w = self.entry(trace, "w")
        self.assertEqual(w["reason"], "orchestration-in-session")
        self.assertEqual(w["orchestration"], ["list_bots"])
        self.assertTrue(w["writes_marker"])

    def test_sessions_without_tool_calls_are_left_out_and_counts_are_kept(self):
        trace = a4_trace({
            "quiet": [human("hello")],
            "w": [MARKER_WRITE(), tool_call("read", {"file_path": "boot-check.txt"}), MARKER_WRITE()],
        }, {"chief"})
        self.assertEqual([e["session"] for e in trace], ["w"])
        self.assertEqual(self.entry(trace, "w")["tools"], {"write": 2, "read": 1})
        self.assertEqual(len(self.entry(trace, "w")["marker_calls"]), 3)

    def test_trace_lines_are_one_json_object_per_line(self):
        lines = trace_lines(a4_trace({"chief": [DELEGATE()]}, {"chief"}))
        self.assertEqual(len(lines), 1)
        row = json.loads(lines[0])
        self.assertEqual(row["session"], "chief")
        self.assertEqual(row["reason"], "no-marker-call")
        self.assertEqual(sorted(row), ["main", "marker_calls", "orchestration", "reason", "session", "tools", "writes_marker"])


class A3Kickoff(unittest.TestCase):
    def test_kickoff_before_first_human_pass(self):
        v = judge({"chief": [assistant("I am the Chief of Staff. Pick a model."), human("hi")]})
        self.assertEqual(v["A3"], "PASS")

    def test_greeting_after_user_is_not_kickoff(self):
        v = judge({"chief": [human("hi"), assistant("Chief of Staff reporting")]})
        self.assertEqual(v["A3"], "FAIL")

    def test_no_greeting_is_skip_not_fail(self):
        v = judge({"chief": [human("hi"), DELEGATE(), MARKER_WRITE()]})
        self.assertEqual(v["A3"], "SKIP")

    def test_injected_messages_do_not_count_as_human(self):
        # [Bot team setup]/<system-reminder> 等注入前缀不算人类首条——开场在其后仍是真 kickoff
        v = judge({"chief": [relay("[Bot team setup] configured", "kickoff"), assistant("Chief of Staff here")]})
        self.assertEqual(v["A3"], "PASS")

    def test_lowercase_persona_wording_still_counts(self):
        # UI 二轮实测：开场写成 "your Bot team's chief of staff"（小写）——旧判据大小写敏感，A3 假 SKIP
        v = judge({"chief": [relay("[Bot team setup] greet", "kickoff"),
                            assistant("Hey — I'm Chief, your Bot team's chief of staff. 👋"), human("do it")]})
        self.assertEqual(v["A3"], "PASS")

    def test_released_kickoff_without_persona_phrase_passes(self):
        # kickoff 已释放（Chief 在首条人类消息前开口）但开场没有 "chief of staff" 字样：以 kickoff relay 为锚 → PASS
        v = judge({"chief": [kickoff_relay(), assistant("Hey, I'm Chief."), human("do it")]})
        self.assertEqual(v["A3"], "PASS")

    def test_persona_wording_in_a_later_answer_is_not_a_late_kickoff(self):
        # 第 38 轮返修之后重跑清单（e1de334c，12:43，第 8 步假 FAIL）：Chief 的开场是中文「你好！我是 Chief，你的首席管家 Bot」，
        # 比首条人类消息早 2 秒，里面没有 "chief of staff" 字样；剧本重启引擎后用英语问它「who are you」，它答
        # "I'm Chief, your Chief of Staff Bot"。旧判据把首条人类消息之后第一句带人格字样的消息当成迟到的开场 → FAIL。
        # 开场明明先于人：这一句是回答，不是开场 → PASS。
        v = judge({"chief": [kickoff_relay(), assistant("你好！我是 Chief，你的首席管家 Bot 🫡"),
                             human("Use one of your worker Bots to create boot-check.txt"), DELEGATE(),
                             human("In one short line: who are you?"),
                             assistant("I'm Chief, your Chief of Staff Bot — I run your Bot team")]})
        self.assertEqual(v["A3"], "PASS")
        self.assertEqual(v["A3-reason"], "judged")

    def test_an_ordinary_opening_before_the_human_and_the_persona_wording_after_it_pass(self):
        # 只读复核指出的角上的顺序：人之前 Chief 说过一句不带人格字样的话，人在前，带人格字样的那句在后。
        # 这是按第二锚的本意放宽的：人之前 Chief 已经开口（开场释放了），后面带人格字样的那句是回答——和 12:43 那一遍同形。
        v = judge({"chief": [kickoff_relay(), assistant("你好！我是 Chief，你的首席管家 Bot"),
                             human("who are you?"), assistant("I'm Chief, your Chief of Staff Bot")]})
        self.assertEqual(v["A3"], "PASS")

    def test_persona_wording_after_a_human_message_without_an_opening_is_still_fail(self):
        # 人先说话，Chief 的第一句回答才带人格字样——之前没有任何开场：仍是 FAIL（迟到的开场）。不能因为上面的改动变松。
        v = judge({"chief": [kickoff_relay(), human("who are you?"), assistant("I'm Chief, your Chief of Staff Bot")]})
        self.assertEqual(v["A3"], "FAIL")

    def test_an_empty_assistant_message_before_the_human_is_not_an_opening(self):
        # 首条人类消息之前只有一条没有文字的 assistant 消息（只带工具调用的那种）：不算开过场——之后的回答带人格字样仍是 FAIL
        v = judge({"chief": [kickoff_relay(), assistant(""), human("who are you?"), assistant("I'm Chief, your Chief of Staff Bot")]})
        self.assertEqual(v["A3"], "FAIL")

    def test_unreleased_kickoff_stays_skip(self):
        # kickoff relay 在场但 Chief 没先开口——判据层保持 SKIP（不得变 FAIL；放不放行由剧本决定）
        v = judge({"chief": [kickoff_relay()]})
        self.assertEqual(v["A3"], "SKIP")

    def test_worker_kickoff_greeting_is_not_main_opening(self):
        # UI 二轮回归（fresh-boot r16 假 PASS）：worker 由 create_bot 建成时也有自己的 kickoff relay
        # （"[Bot team setup] Chief just created you…"）且先于任何人类消息开口——与主 bot 同形。
        # 主 bot 没开场时 A3 必须保持 SKIP，不得被 worker 的开场顶成 PASS。
        v = judge({
            "chief": [human("do it"), DELEGATE()],
            "worker": [kickoff_relay("[Bot team setup] Chief just created you for the user."), assistant("On it.")],
        })
        self.assertEqual(v["A3"], "SKIP")
        self.assertTrue(v["A4-chief"])

    def test_unresolved_main_bot_is_skip(self):
        # 读不到主 bot 身份（state.json 缺失/无 mainBotIds）→ 任何会话的开场都不算 A3 证据，也不报 FAIL
        v = judge_sessions({"chief": [kickoff_relay(), assistant("Hey — I'm Chief, your Bot team's chief of staff.")]})
        self.assertEqual(v["A3"], "SKIP")
        self.assertEqual(judge_sessions({"chief": [human("hi"), assistant("Chief of Staff here")]}, set())["A3"], "SKIP")

    def test_file_path_session_key_matches_main_id(self):
        # main() 传入的会话键是会话文件路径：按路径分量精确匹配主 bot id
        key = "/fresh/.ds-bot/sessions/--tmp-ws--/session-6011852d-d358-4513-b355-f185c078bc00/session.v4.jsonl.zstd"
        v = judge_sessions({key: [assistant("Chief of Staff here"), human("hi")]}, {"session-6011852d-d358-4513-b355-f185c078bc00"})
        self.assertEqual(v["A3"], "PASS")
        self.assertEqual(judge_sessions({key: [assistant("Chief of Staff here"), human("hi")]}, {"session-other"} )["A3"], "SKIP")

    def test_rotated_part_counts_as_main_and_handoff_is_not_human(self):
        # 换段后的新段也是主 bot 会话；"[Handoff · part 2]" 是 bot 转投（source.kind=bot），不是人类消息——
        # 其后的开场仍是 kickoff（按文本前缀识别人类消息的旧判据会把它当人类首条而误判 FAIL）
        v = judge({
            "chief": [assistant("Chief of Staff here"), human("hi")],
            "chief-part-2": [relay("[Handoff · part 2] DS Bot moved your chat…", "handoff"),
                             assistant("Chief of Staff, back online."), human("status?")],
        }, main=("chief", "chief-part-2"))
        self.assertEqual(v["A3"], "PASS")

    def test_bot_reply_relay_before_any_human_is_not_fail(self):
        # worker 回复转投进 Chief 会话（"[Reply from Toolhand]"，source.kind=bot）：不是人类消息
        v = judge({"chief": [kickoff_relay(), relay("[Reply from Toolhand] done", "reply"),
                             assistant("Hey — I'm Chief, your Bot team's chief of staff.")]})
        self.assertEqual(v["A3"], "PASS")

    def test_a3_fail_in_any_main_session_is_final(self):
        # 审查 F3：后遍历会话不得覆盖先前会话的 FAIL
        v = judge({
            "good": [assistant("Chief of Staff reporting"), human("hi")],
            "bad": [human("hi"), assistant("Chief of Staff reporting")],
        }, main=("good", "bad"))
        self.assertEqual(v["A3"], "FAIL")

    def test_a3_pass_in_later_session_counts(self):
        v = judge({
            "quiet": [human("hi")],
            "good": [assistant("Chief of Staff reporting"), human("hi")],
        }, main=("quiet", "good"))
        self.assertEqual(v["A3"], "PASS")


class A3SkipReason(unittest.TestCase):
    """顾问复核 F0：A3=SKIP 必须带可区分的成因，身份没解析到不得和「kickoff 未释放」混为一谈。"""

    def test_unresolved_main_bot_reports_unresolved(self):
        self.assertEqual(judge_sessions({"chief": [kickoff_relay()]})["A3-reason"], "main-bot-unresolved")
        self.assertEqual(judge_sessions({"chief": [kickoff_relay()]}, set())["A3-reason"], "main-bot-unresolved")
        self.assertEqual(judge_sessions({})["A3-reason"], "main-bot-unresolved")

    def test_resolved_but_no_main_session_file_reports_missing(self):
        v = judge_sessions({"worker": [kickoff_relay(), assistant("On it.")]}, {"chief"})
        self.assertEqual((v["A3"], v["A3-reason"]), ("SKIP", "main-session-missing"))

    def test_main_session_with_kickoff_relay_unreleased_reports_not_released(self):
        # kickoff relay 已投递、Chief 还没开口（例如用户先写了话）——判据层是 SKIP，剧本不放行
        v = judge({"chief": [kickoff_relay(), human("do it"), DELEGATE()]})
        self.assertEqual((v["A3"], v["A3-reason"]), ("SKIP", "kickoff-not-released"))

    def test_main_session_without_any_kickoff_relay_reports_no_opening_evidence(self):
        # 反例（顾问复核）：主会话在、但连 kickoff relay 都没有（clean home 首启的主 bot 没选模型，
        # greeting 存在 bot.kickoff 等 releaseKickoff）。这不是「未释放」，不得混同、不得放行。
        v = judge({"chief": [human("do it"), DELEGATE()]})
        self.assertEqual((v["A3"], v["A3-reason"]), ("SKIP", "no-opening-evidence"))
        # 只有别的会话有 kickoff relay，不算主会话的
        v = judge({"chief": [human("do it")], "worker": [kickoff_relay(), assistant("On it.")]})
        self.assertEqual((v["A3"], v["A3-reason"]), ("SKIP", "no-opening-evidence"))

    def test_kickoff_relay_after_a_human_message_still_reports_not_released(self):
        # kickoff 在人类消息之后才投递（用户先写了话，releaseKickoff 才放行）：同样算未释放那一类
        v = judge({"chief": [human("hi"), kickoff_relay(), assistant("Hello!")]})
        self.assertEqual(v["A3-reason"], "kickoff-not-released")

    def test_opening_subcommand_exit_codes(self):
        # 剧本 A2.7 的等待条件：0 = 主 bot 已在首条人类消息前开场；3 = 还没有。
        import os
        import tempfile
        from unittest import mock
        import contextlib
        import io
        events = [kickoff_relay(), assistant("Hi — I am your Chief of Staff."), human("go")]
        with tempfile.TemporaryDirectory() as root:
            self.write_session(root, events)
            with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(evidence.main(["--opening"]), 0)
        with tempfile.TemporaryDirectory() as root:
            # 选了模型但开场还没落盘（只有 kickoff relay）
            self.write_session(root, [kickoff_relay()])
            with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(evidence.main(["--opening"]), 3)

    def write_session(self, root, events, torn=None, raw_text=None):
        # torn=再追加一帧只写了一半的行（真实会话文件是多次追加、每次一帧）；
        # raw_text=直接指定文件内容（造中间的坏行）。
        import json
        import os
        import zstandard
        fresh = os.path.join(root, "home-fresh")
        os.makedirs(os.path.join(fresh, ".ds-bot", "bot"))
        with open(os.path.join(fresh, ".ds-bot", "bot", "state.json"), "w", encoding="utf-8") as fh:
            json.dump({"mainBotIds": ["session-chief"], "bots": {"session-chief": {}}}, fh)
        sess = os.path.join(fresh, ".ds-bot", "sessions", "ws", "session-chief")
        os.makedirs(sess)
        blob = zstandard.ZstdCompressor().compress("\n".join(json.dumps(e) for e in events).encode())
        c = zstandard.ZstdCompressor()
        # 每行以换行结尾（jsonl）——半行才有资格自己占最后一行，不然会粘在上一条完整事件后面
        text = raw_text if raw_text is not None else "".join(json.dumps(e) + "\n" for e in events)
        blob = c.compress(text.encode())
        if torn is not None:
            blob += c.compress(json.dumps(torn).encode()[:24])
        with open(os.path.join(sess, "session.v4.jsonl.zstd"), "wb") as fh:
            fh.write(blob)

    def test_judged_pass_and_fail(self):
        self.assertEqual(judge({"chief": [assistant("Chief of Staff here")]})["A3-reason"], "judged")
        self.assertEqual(judge({"chief": [human("hi"), assistant("Chief of Staff here")]})["A3-reason"], "judged")

    def run_main(self, root, with_state):
        import contextlib
        import io
        import json
        import os
        from unittest import mock
        import zstandard
        fresh = os.path.join(root, "home-fresh")
        os.makedirs(os.path.join(fresh, ".ds-bot", "bot"))
        if with_state:
            with open(os.path.join(fresh, ".ds-bot", "bot", "state.json"), "w", encoding="utf-8") as fh:
                json.dump({"mainBotIds": ["session-chief"], "bots": {"session-chief": {}}}, fh)
        sess = os.path.join(fresh, ".ds-bot", "sessions", "ws", "session-chief")
        os.makedirs(sess)
        events = [assistant("Hi — I'm Chief, your Chief of Staff."), human("go")]
        blob = zstandard.ZstdCompressor().compress("\n".join(json.dumps(e) for e in events).encode())
        with open(os.path.join(sess, "session.v4.jsonl.zstd"), "wb") as fh:
            fh.write(blob)
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            evidence.main()
        return out.getvalue(), err.getvalue()

    def test_main_stdout_is_one_machine_readable_line(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            out, err = self.run_main(root, with_state=True)
            self.assertEqual(out, "A3=PASS A3-reason=judged A4-worker=FAIL A4-chief=FAIL\n")
            self.assertEqual(err, "")
        with tempfile.TemporaryDirectory() as root:
            out, err = self.run_main(root, with_state=False)
            self.assertEqual(out, "A3=SKIP A3-reason=main-bot-unresolved A4-worker=FAIL A4-chief=FAIL\n")
            self.assertEqual(err, "")

    # --- 判据读层对「最后一行写到一半」的容错 ---------------------------------------------
    # r21 主会话实测 3777 个截断点里 7 个会让 json.loads 抛错；--opening 每 3s 轮询撞上就是判据
    # 自己崩溃（退出码 1，不是 0/3）。只容最后一行；中间的行坏了照样抛。

    def test_torn_last_line_is_dropped_with_a_notice(self):
        import contextlib
        import io
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            self.write_session(root, [assistant("Hi — I'm your Chief of Staff."), human("go")], torn=human("torn"))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                sessions, _ = evidence.load_evidence(os.path.join(root, "home-fresh"))
            self.assertEqual(len(next(iter(sessions.values()))), 2)
            self.assertIn("torn tail dropped", err.getvalue())

    def test_corrupt_middle_line_still_raises(self):
        import json
        import os
        import tempfile
        good = json.dumps(assistant("Hi, Chief of Staff"))
        with tempfile.TemporaryDirectory() as root:
            self.write_session(root, [], raw_text=good + "\n" + '{"type": ' + "\n" + good + "\n")
            with self.assertRaises(ValueError):
                evidence.load_evidence(os.path.join(root, "home-fresh"))

    def _opening_with_torn_tail(self, root, events):
        import contextlib
        import io
        import os
        from unittest import mock
        self.write_session(root, events, torn=human("torn"))
        with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}):
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                return evidence.main(["--opening"])

    def test_opening_probe_waits_through_a_torn_tail(self):
        # 只有 kickoff relay + 半行：是「还没开场」（3），不是判据崩溃
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(self._opening_with_torn_tail(root, [kickoff_relay()]), 3)

    def test_opening_probe_passes_with_a_torn_tail(self):
        import tempfile
        with tempfile.TemporaryDirectory() as root:
            events = [kickoff_relay(), assistant("Hi — I am your Chief of Staff.")]
            self.assertEqual(self._opening_with_torn_tail(root, events), 0)

    def test_final_evidence_line_survives_a_torn_tail(self):
        # 终局证据那一次撞上半行，也必须照常打出一行机器可读结论
        import contextlib
        import io
        import os
        import tempfile
        from unittest import mock
        events = [assistant("Hi — I'm Chief, your Chief of Staff."), human("go")]
        with tempfile.TemporaryDirectory() as root:
            self.write_session(root, events, torn=human("torn"))
            out, err = io.StringIO(), io.StringIO()
            with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}):
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    evidence.main()
            self.assertEqual(out.getvalue(), "A3=PASS A3-reason=judged A4-worker=FAIL A4-chief=FAIL\n")
            self.assertIn("torn tail dropped", err.getvalue())


NATIVE_PROMPT = "You are an AI agent.\n## How your Bot team works\n- Call list_bots whenever you need to know who exists."
PLUGIN_PROMPT = "[dsh-superagent prompt revision 0]\nThe orchestrator decides candidates: accept new work, stop a ticket ..."
NATIVE_TOOL_LIST = ["answer_work", "bash", "create_bot", "list_bots", "web_search", "write"]


def system_message(text, at):
    return {"type": "system/message", "time": at, "data": {"message": {"role": "system", "content": [{"type": "text", "text": text}]}}}


def request_header(names, at):
    return {"type": "request/header", "time": at, "data": {"header": {"tools": [{"name": n} for n in names]}}}


def plugin_card(message_id, text, by="source"):
    data = {"id": message_id, "content": [{"type": "text", "text": text}]}
    data["source"] = {"kind": "dsh-superagent"} if by == "source" else {"kind": "plugin"}
    return {"type": "user/message", "time": 12, "data": data}


class ChiefNativeAndNoEcho(unittest.TestCase):
    """p10（2026-12-08，M1 / AC-2）：Chief 会话归 DS-Bot 管，插件只监听。

    反例取自实机会话文件：首启的 Chief 系统提示 19.8K 字、51 个工具；引擎重启后被插件接管——系统提示整段换成 41.9K 字的
    插件提示（原生小节没了）、bash / write / web_search 被收走、挂上 13 个 orchestrator_* 工具；首条人类消息还让插件往
    Chief 会话里投了一张 candidate 卡。
    """

    def test_native_request_passes(self):
        view = chief_view({"/s/chief": [system_message(NATIVE_PROMPT, 10), request_header(NATIVE_TOOL_LIST, 11)]}, {"chief"})
        self.assertEqual(judge_native(view), ("ok", []))
        self.assertEqual(view["requests"], 1)
        self.assertEqual(view["plugin_ids"], [])

    def test_taken_over_session_fails_on_prompt_tools_and_plugin_tools(self):
        tools = ["answer_work", "create_bot", "list_bots", "read", "skill", "orchestrator_route", "orchestrator_reply"]
        view = chief_view({"/s/chief": [system_message(PLUGIN_PROMPT, 10), request_header(tools, 11)]}, {"chief"})
        state, problems = judge_native(view)
        self.assertEqual(state, "fail")
        self.assertEqual(problems, [
            "plugin prompt replaced the native one",
            "native prompt marker missing: How your Bot team works",
            "native tool missing: bash", "native tool missing: write", "native tool missing: web_search",
            "plugin tools on the main session: orchestrator_route,orchestrator_reply",
        ])

    def test_plugin_header_alone_fails_even_if_native_marker_survives(self):
        prompt = PLUGIN_PROMPT + "\n" + NATIVE_PROMPT
        view = chief_view({"/s/chief": [system_message(prompt, 10), request_header(NATIVE_TOOL_LIST, 11)]}, {"chief"})
        self.assertEqual(judge_native(view)[0], "fail")

    def test_no_request_yet_is_pending_not_ok(self):
        state, problems = judge_native(chief_view({"/s/chief": [system_message(NATIVE_PROMPT, 10)]}, {"chief"}))
        self.assertEqual(state, "pending")
        self.assertEqual(problems, ["no request yet"])

    def test_latest_request_decides_not_an_earlier_native_one(self):
        evs = [system_message(NATIVE_PROMPT, 10), request_header(NATIVE_TOOL_LIST, 11),
               system_message(PLUGIN_PROMPT, 20), request_header(["read", "orchestrator_route"], 21)]
        view = chief_view({"/s/chief": evs}, {"chief"})
        self.assertEqual(view["requests"], 2)
        self.assertEqual(judge_native(view)[0], "fail")

    def test_plugin_cards_count_once_by_id_across_both_spellings(self):
        card = '{"kind":"candidate","trigger_id":"local:chief:m1"}'
        evs = [plugin_card("dsh-superagent:eval-1", card, "source"), plugin_card("dsh-superagent:eval-1", card, "id"),
               {"type": "user/message", "time": 13, "data": {"id": "m1", "content": [{"type": "text", "text": "hi"}], "source": {"kind": "user"}}},
               human("hello")]
        self.assertEqual(chief_view({"/s/chief": evs}, {"chief"})["plugin_ids"], ["dsh-superagent:eval-1"])

    def test_cards_in_other_sessions_do_not_count(self):
        view = chief_view({"/s/worker-1": [plugin_card("dsh-superagent:x", "card")], "/s/chief": [request_header(NATIVE_TOOL_LIST, 11)]},
                          {"chief", "chief-part-2"})
        self.assertEqual(view["plugin_ids"], [])
        self.assertEqual(view["requests"], 1)

    def test_unresolved_main_bot_counts_nothing(self):
        view = chief_view({"/s/chief": [request_header(NATIVE_TOOL_LIST, 11), plugin_card("dsh-superagent:x", "card")]}, set())
        self.assertEqual((view["requests"], view["plugin_ids"], view["latest"]), (0, [], None))

    def _store(self, decisions, tickets=0, effects=0, triggers=("local:chief:m1",)):
        import sqlite3
        import tempfile
        import shutil
        state_dir = tempfile.mkdtemp(prefix="no-echo-")
        self.addCleanup(shutil.rmtree, state_dir, True)
        con = sqlite3.connect(os.path.join(state_dir, "orchestrator.sqlite"))
        con.execute("create table trigger (id text, value text, at text)")
        con.execute("create table decision (id text, thread text, value text)")
        con.execute("create table ticket (id text, value text)")
        con.execute("create table effect (kind text, key text, value text)")
        con.executemany("insert into trigger values (?, '{}', 't')", [(t,) for t in triggers])
        con.executemany("insert into decision values (?, 'k', ?)", [(d["id"], json.dumps(d)) for d in decisions])
        con.executemany("insert into ticket values ('t', '{}')", [()] * tickets)
        con.executemany("insert into effect values ('notice', 'k', '{}')", [()] * effects)
        con.commit()
        con.close()
        return state_dir

    def test_store_watch_only_passes(self):
        decision = {"id": "d1", "triggerIds": ["local:chief:m1"], "kind": "ignore", "reason": [{"code": "watchOnly", "triggerId": "local:chief:m1"}]}
        self.assertEqual(judge_store(self._store([decision]), {"chief"}), {"state": "ok", "problems": [], "triggers": 1, "tickets": 0, "effects": 0})

    def test_store_without_a_decision_or_with_two_fails(self):
        self.assertEqual(judge_store(self._store([]), {"chief"})["problems"], ["trigger local:chief:m1… has 0 decisions"])
        decision = {"id": "d", "triggerIds": ["local:chief:m1"], "kind": "ignore", "reason": [{"code": "watchOnly"}]}
        two = [dict(decision, id="d1"), dict(decision, id="d2")]
        self.assertEqual(judge_store(self._store(two), {"chief"})["problems"], ["trigger local:chief:m1… has 2 decisions"])

    def test_store_with_an_eval_started_or_a_ticket_or_a_queued_card_fails(self):
        judged = {"id": "d1", "triggerIds": ["local:chief:m1"], "kind": "ignore", "reason": [{"code": "observed", "triggerId": "local:chief:m1"}]}
        problems = judge_store(self._store([judged], tickets=1, effects=2), {"chief"})["problems"]
        self.assertEqual(problems, ["trigger local:chief:m1… decided ignore ['observed']", "1 ticket(s) opened", "2 effect(s) queued for the main session"])

    def test_store_missing_fails_closed(self):
        self.assertEqual(judge_store(None, {"chief"})["state"], "fail")
        self.assertEqual(judge_store("/nonexistent-dir-for-test", {"chief"})["state"], "fail")


class FallbackResidue(unittest.TestCase):
    """K-040（fresh-boot.sh 的 A9）：接入 DS-Bot 时，插件不该留下自己建的主会话。

    实机（2026-12-09 01:18:59，DS-Bot 0.4.7）：引擎起来 0.3 秒后插件初始化，那时 DS-Bot 还没把 Chief 建出来（晚 1.7 秒），
    插件就按独立部署在会话库里建了一个空的 orchestrator-<摘要> 会话，工作区登记里多了一条指向插件状态目录的记录。
    Chief 出现后插件改绑过去，这个空会话一直留着，撤销接入后也在。
    """

    def home(self, fallback=False, state_registered=False):
        import shutil
        import tempfile
        trial = tempfile.mkdtemp(prefix="fallback-")
        self.addCleanup(shutil.rmtree, trial, True)
        base = os.path.join(trial, "home-fresh", ".ds-bot")
        sessions = [os.path.join(base, "sessions", "--home-fresh-.ds-bot-bot-workspace--", "session-chief", "session.v4.jsonl.zstd")]
        if fallback:
            sessions.append(os.path.join(base, "sessions", "--tmp-sa-state--", "orchestrator-16d4eddf", "session.v4.jsonl.zstd"))
        for path in sessions:
            os.makedirs(os.path.dirname(path))
            Path(path).write_bytes(b"")
        workspaces = [os.path.join(base, "bot", "workspace")] + ([os.path.join(trial, "sa-state-fresh")] if state_registered else [])
        os.makedirs(os.path.join(base, "storages"))
        Path(os.path.join(base, "storages", "workspace.json")).write_text(json.dumps(
            {"unit": "x", "global": {}, "tables": {"workspaces": [{"id": "w%d" % i, "path": p} for i, p in enumerate(workspaces)]}}))
        return trial

    def test_clean_home_lists_nothing(self):
        # 只有 DS-Bot 自己的 Chief 会话和 bot 工作区：不算残留
        trial = self.home()
        self.assertEqual(fallback_residue(os.path.join(trial, "home-fresh"), os.path.join(trial, "sa-state-fresh")), [])

    def test_the_fallback_session_is_listed_and_chief_is_not(self):
        trial = self.home(fallback=True)
        self.assertEqual(fallback_residue(os.path.join(trial, "home-fresh"), os.path.join(trial, "sa-state-fresh")),
                         ["sessions/--tmp-sa-state--/orchestrator-16d4eddf"])

    def test_a_workspace_pointing_at_the_state_dir_is_listed(self):
        trial = self.home(state_registered=True)
        self.assertEqual(fallback_residue(os.path.join(trial, "home-fresh"), os.path.join(trial, "sa-state-fresh")),
                         ["storages/workspace.json: workspace " + os.path.join(trial, "sa-state-fresh")])

    def test_both_and_the_session_only_lookup(self):
        trial = self.home(fallback=True, state_registered=True)
        fresh = os.path.join(trial, "home-fresh")
        self.assertEqual(len(fallback_residue(fresh, os.path.join(trial, "sa-state-fresh"))), 2)
        # 不知道状态目录在哪（没传）时只查会话库，不能把「没查」说成「干净」——这里至少报出会话那一条
        self.assertEqual(fallback_residue(fresh, ""), ["sessions/--tmp-sa-state--/orchestrator-16d4eddf"])

    def test_subcommand_exit_codes_and_line(self):
        import contextlib
        import io
        from unittest import mock
        for kwargs, code, word in ((dict(fallback=True, state_registered=True), 5, "fail"), (dict(), 0, "ok")):
            trial = self.home(**kwargs)
            out = io.StringIO()
            with mock.patch.dict(os.environ, {"DSBOT_TRIAL": trial, "DSBOT_STATE": os.path.join(trial, "sa-state-fresh")}), contextlib.redirect_stdout(out):
                self.assertEqual(evidence.main(["--fallback-residue"]), code)
            self.assertTrue(out.getvalue().startswith("fallback-residue=" + word + " paths=["), out.getvalue())


class WorkStatus(unittest.TestCase):
    """K-081（第 38 轮）：fresh-boot.sh 在标记文件出现之后、停引擎之前，要等 worker 接的第一件委派（W1）离开 waiting。
    第 4 遍入库的验收清单（`b9abbf4e`）：worker 在问候那一轮用 ask_user 提了一个没人回答的问题；标记一出现判据就停了引擎，
    它的那一轮被切断，这件委派之后一直停在 waiting，下一次启动也不续跑（有没回答的提问），第 5 步 Chief 的 New part 因此被拒。"""

    def trial(self, works):
        import shutil
        import sqlite3
        import tempfile
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root, True)
        home = os.path.join(root, "home-fresh", ".ds-bot", "bot")
        os.makedirs(home)
        con = sqlite3.connect(os.path.join(home, "coordination.sqlite"))
        con.execute("create table works (work_id text primary key, work_ref text, status text)")
        for i, (ref, status) in enumerate(works):
            con.execute("insert into works values (?, ?, ?)", ("w%d" % i, ref, status))
        con.commit()
        con.close()
        return root

    def run_main(self, root, ref="W1"):
        import contextlib
        import io
        from unittest import mock
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"DSBOT_TRIAL": root}), contextlib.redirect_stdout(out):
            rc = evidence.main(["--work-status", ref])
        return rc, out.getvalue().strip()

    def test_a_finished_work_is_0(self):
        for status in ("done", "failed", "stopped"):
            rc, out = self.run_main(self.trial([("W1", status)]))
            self.assertEqual((rc, out), (0, "W1=" + status))

    def test_a_work_still_waiting_is_3(self):
        rc, out = self.run_main(self.trial([("W1", "waiting")]))
        self.assertEqual((rc, out), (3, "W1=waiting"))

    def test_a_work_that_is_not_there_is_4_and_says_so(self):
        rc, out = self.run_main(self.trial([("W2", "done")]))
        self.assertEqual(rc, 4)
        self.assertIn("no-such-work", out)

    def test_a_missing_database_is_4_and_says_so(self):
        root = self.trial([])
        os.remove(os.path.join(root, "home-fresh", ".ds-bot", "bot", "coordination.sqlite"))
        rc, out = self.run_main(root)
        self.assertEqual(rc, 4)
        self.assertIn("no-coordination-db", out)

    def test_fresh_boot_waits_for_the_work_before_stopping_the_engine(self):
        text = (Path(__file__).resolve().parent.parent / "fresh-boot.sh").read_text(encoding="utf-8")
        a = text.index('echo "boot-check exit: $RC"')
        b = text.index("kill_own # 先停引擎", a)
        piece = text[a:b]
        self.assertIn("probe --work-status W1", piece)
        self.assertIn("注意（A4.1）", piece)      # 等不到只打注意，不算这一步不过：这一步判的是启动
        self.assertNotIn("RC=1", piece[piece.index("A4.1（"):])

    def run_loop(self, answers):
        import subprocess
        import tempfile
        text = (Path(__file__).resolve().parent.parent / "fresh-boot.sh").read_text(encoding="utf-8")
        a = text.index("# A4.1（")
        b = text.index("kill_own # 先停引擎", a)
        loop = text[a:b].replace("sleep 3", "true")
        with tempfile.TemporaryDirectory() as tmp:
            ans = os.path.join(tmp, "answers")
            with open(ans, "w", encoding="utf-8") as fh:
                fh.write("\n".join(answers.split()) + "\n")      # 一个返回占一行；读完了就当作还在 waiting
            fake = (
                "probe() { n=$(head -n 1 " + ans + "); sed -i '1d' " + ans + "; [ -z \"$n\" ] && n=3; "
                '[ "$n" = 3 ] && { echo "W1=waiting"; return 3; }; [ "$n" = 4 ] && { echo "work-status=unknown reason=no-such-work（协调库里没有 W1 这件委派）"; return 4; }; echo "W1=done"; return "${n:-0}"; }' + "\n")
            return subprocess.run(["bash", "-c", fake + loop], capture_output=True, text=True, env={"PATH": os.environ["PATH"]})

    def test_the_wait_loop_stops_waiting_once_the_work_is_done(self):
        r = self.run_loop("3 3 0 3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        self.assertTrue(r.stdout.startswith("A4.1 OK: W1=done"), r.stdout)

    def test_the_wait_loop_only_notes_when_the_work_never_finishes(self):
        r = self.run_loop("3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        self.assertTrue(r.stdout.startswith("注意（A4.1）：W1=waiting"), r.stdout)
        self.assertIn("K-081", r.stdout)

    def test_the_wait_loop_says_when_it_cannot_read_the_work(self):
        """读不到这件委派的状态（退出码 4）时那一行要说「读不到」并带上原因，不能说成「还没有做完」。"""
        r = self.run_loop("4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(r.stdout.splitlines()), 1, r.stdout)
        self.assertTrue(r.stdout.startswith("注意（A4.1）：读不到"), r.stdout)
        self.assertIn("no-such-work", r.stdout)
        self.assertNotIn("还没有做完", r.stdout)

    def test_the_wait_is_at_most_two_minutes(self):
        """最多 40 次、每次 3 秒（说明里写的「最多等 120 秒」）：两个数都钉住。"""
        text = (Path(__file__).resolve().parent.parent / "fresh-boot.sh").read_text(encoding="utf-8")
        a = text.index("# A4.1（")
        piece = text[a:text.index("kill_own # 先停引擎", a)]
        self.assertIn("for i in $(seq 1 40)", piece)
        self.assertIn("  sleep 3\n", piece)

    def test_a_database_that_cannot_be_opened_is_4_and_says_why(self):
        """连接本身就出错（比如 -shm 建不了）也是 4 并说出原因，不是一段 traceback、退出码 1。"""
        import sqlite3 as s3
        import types
        from unittest import mock
        root = self.trial([("W1", "done")])

        def boom(*args, **kwargs):
            raise s3.OperationalError("unable to open database file")
        stub = types.SimpleNamespace(connect=boom, Error=s3.Error)
        with mock.patch.object(evidence, "sqlite3", stub):
            rc, out = self.run_main(root)
        self.assertEqual(rc, 4)
        self.assertIn("coordination-db-error", out)
        self.assertIn("unable to open database file", out)


if __name__ == "__main__":
    unittest.main()
