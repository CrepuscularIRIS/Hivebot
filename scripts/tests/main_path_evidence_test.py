#!/usr/bin/env python3
"""AC-1 主路径判据（mp_evidence.judge）的回归：正例一个，反例每个判据一个——判据抓不住的反例就是假通过。"""
import contextlib
import copy
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import fresh_boot_evidence as evidence  # noqa: E402

sys.path.insert(0, str(ROOT / "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts"))
import mp_evidence  # noqa: E402

NL = chr(10)
NATIVE_PROMPT = "You are an AI agent." + NL + "## How your Bot team works" + NL + "- Call list_bots whenever you need to know who exists."
MARKER = "classroom-A.txt"
GROUP = "You, Chief, Recorder-A"
MAIN = "h/.ds-bot/sessions/--ws--/session-chief/session.v4.jsonl.zstd"
CHIEF_G = "h/.ds-bot/sessions/--ws--/session-c1/session.v4.jsonl.zstd"
REC_G = "h/.ds-bot/sessions/--ws--/session-r1/session.v4.jsonl.zstd"
MAIN_IDS = {"session-chief"}


def title(text):
    return {"type": "session/title", "data": {"title": text}}


def assistant(text):
    return {"type": "assistant/message", "data": {"message": {"content": [{"type": "text", "text": text}]}}}


def relay(text, role="room"):
    return {"type": "user/message", "data": {"content": [{"type": "text", "text": text}],
                                             "source": {"kind": "bot", "form": "relay", "role": role}}}


def post(text):
    # 人发进群的那条，转投给 Bot 时的样子：首行是 [Group chat "<群>" · new message in the group]
    return relay('[Group chat "' + GROUP + '" · new message in the group]' + NL + text)


def finished(text):
    return relay('[Group chat "' + GROUP + '" · Recorder-A finished the work you asked for]' + NL + text)


def tool_call(name, arguments):
    return {"type": "tool/call", "data": {"name": name, "arguments": arguments}}


def tool_result(is_error=False):
    return {"type": "tool/result", "data": {"message": {"role": "tool", "isError": is_error, "content": []}}}


def system_message(text, at):
    return {"type": "system/message", "time": at, "data": {"message": {"role": "system", "content": [{"type": "text", "text": text}]}}}


def native_main():
    return [title("Chief"), system_message(NATIVE_PROMPT, 1),
            {"type": "request/header", "time": 2, "data": {"header": {"tools": [{"name": n} for n in ("bash", "write", "web_search")]}}},
            assistant("Hi! I'm Chief.")]


def scene():
    """正例：人在群里 @Chief 派活 → Chief 调 delegate_work → Recorder-A 写文件并在群里回文件名 → Chief 收尾。"""
    task = "@Chief 请派 Recorder-A 在团队工作区创建 " + MARKER + "，文件只写一行 HIVEBOT-A-OK。"
    return {
        MAIN: native_main(),
        # 群自己还有一段会话，标题就是群名（0.4.7 实测）——不给群名时要靠它认出群
        "h/.ds-bot/sessions/--ws--/session-g/session.v4.jsonl.zstd": [title(GROUP), {"type": "turn/start", "data": {"turn": 1}}],
        CHIEF_G: [title("Chief · " + GROUP), post(task),
                  assistant("收到，我来把任务派给 Recorder-A。"),
                  tool_call("delegate_work", {"goal": "创建 " + MARKER, "assignee": "Recorder-A"}), tool_result(),
                  finished("已完成：" + MARKER),
                  tool_call("read", {"file_path": "/ws/" + MARKER}), tool_result(),
                  assistant("Recorder-A 已完成：" + MARKER + " 创建成功。")],
        REC_G: [title("Recorder-A · " + GROUP),
                relay('[Group chat "' + GROUP + '" · Chief delegated a task to you]' + NL + "创建 " + MARKER),
                assistant("我来创建文件并回报。"),
                tool_call("write", {"file_path": "/ws/" + MARKER, "content": "HIVEBOT-A-OK"}), tool_result(),
                tool_call("post_to_group", {"group": GROUP, "message": "已完成：" + MARKER}), tool_result(),
                assistant("已完成，文件已创建：" + MARKER)],
    }


def verdicts(sessions, group=GROUP):
    return mp_evidence.judge(sessions, MAIN_IDS, MARKER, "Recorder-A", group)


def bad_names(sessions, group=GROUP):
    return sorted(name for name, (ok, _) in verdicts(sessions, group).items() if not ok)


class MainPathHappyPath(unittest.TestCase):
    def test_full_scene_passes_all_eight(self):
        out = verdicts(scene())
        self.assertEqual([n for n, (ok, _) in out.items() if not ok], [])
        self.assertEqual(set(out), set(mp_evidence.CHECKS))

    def test_results_relay_with_the_filename_is_not_a_second_human_message(self):
        # 「Recorder-A finished the work you asked for」那条转投里也有文件名，不能算成人又发了一次
        self.assertTrue(verdicts(scene())["human"][0])

    def test_group_is_found_from_titles_when_not_given(self):
        out = mp_evidence.judge(scene(), MAIN_IDS, MARKER, "Recorder-A")
        self.assertTrue(out["delegated"][0])

    def test_a_name_that_is_not_a_group_title_is_replaced_by_the_real_group(self):
        # 走查脚本建群后窗口标题还没切过来，读到的是成员自己的名字（第 35 轮第二次重跑，K-068）——不能拿它当群名
        self.assertEqual(verdicts(scene(), "Recorder-A"), verdicts(scene()))



class MainPathCounterexamples(unittest.TestCase):
    def assert_only(self, sessions, *names):
        self.assertEqual(bad_names(sessions), sorted(names))

    def test_chief_wrote_the_file_itself(self):
        s = scene()
        s[CHIEF_G].insert(4, tool_call("write", {"file_path": "/ws/" + MARKER, "content": "HIVEBOT-A-OK"}))
        self.assert_only(s, "writer")

    def test_member_never_wrote_the_file(self):
        s = scene()
        s[REC_G] = [ev for ev in s[REC_G] if not (ev["type"] == "tool/call" and ev["data"]["name"] == "write")]
        self.assert_only(s, "writer")

    def test_file_written_by_someone_outside_the_group(self):
        s = scene()
        s["h/.ds-bot/sessions/--ws--/session-x/session.v4.jsonl.zstd"] = [
            title("Other · You, Chief, Someone"), tool_call("write", {"file_path": "/ws/" + MARKER, "content": "x"})]
        s[REC_G] = [ev for ev in s[REC_G] if not (ev["type"] == "tool/call" and ev["data"]["name"] == "write")]
        self.assert_only(s, "writer")

    def test_no_delegation_from_chief(self):
        s = scene()
        s[CHIEF_G] = [ev for ev in s[CHIEF_G] if not (ev["type"] == "tool/call" and ev["data"]["name"] == "delegate_work")]
        self.assert_only(s, "delegated")

    def test_delegation_to_someone_else(self):
        s = scene()
        s[CHIEF_G][3] = tool_call("delegate_work", {"goal": "创建 " + MARKER, "assignee": "Recorder-B"})
        self.assertEqual(s[CHIEF_G][3]["data"]["arguments"]["assignee"], "Recorder-B")
        self.assert_only(s, "delegated")

    def test_member_did_not_report_the_filename(self):
        s = scene()
        kept = []
        for ev in s[REC_G]:
            is_text_with_marker = ev["type"] == "assistant/message" and MARKER in ev["data"]["message"]["content"][0]["text"]
            is_post = ev["type"] == "tool/call" and ev["data"]["name"] == "post_to_group"
            # 写文件那次调用（参数里也有文件名）必须留着：留着还不报，才说明「回复」没被写文件冒充
            if not is_text_with_marker and not is_post:
                kept.append(ev)
        kept.append(assistant("已完成。"))
        s[REC_G] = kept
        self.assert_only(s, "reported")

    def test_plugin_dropped_a_message_into_any_session(self):
        s = scene()
        s[REC_G].append({"type": "user/message", "data": {"id": "dsh-superagent:1", "content": [{"type": "text", "text": "card"}]}})
        self.assert_only(s, "plugin")

    def test_human_message_duplicated_in_chief_session(self):
        s = scene()
        s[CHIEF_G].insert(2, copy.deepcopy(s[CHIEF_G][1]))
        self.assert_only(s, "human")

    def test_human_message_missing(self):
        s = scene()
        del s[CHIEF_G][1]
        self.assert_only(s, "human")

    def test_tool_error_in_the_group(self):
        s = scene()
        s[REC_G].insert(5, tool_result(True))
        self.assert_only(s, "toolerr")

    def test_plugin_took_over_the_chief_session(self):
        s = scene()
        s[MAIN].insert(3, system_message("[dsh-superagent prompt revision 0]" + NL + "orchestrator", 3))
        s[MAIN].insert(4, {"type": "request/header", "time": 4, "data": {"header": {"tools": [{"name": "orchestrator_ticket"}]}}})
        self.assert_only(s, "native")

    def test_wrong_group_name_fails_loudly_without_raising(self):
        self.assertEqual(bad_names(scene(), "You, Chief, Nobody"), ["delegated", "human", "reported", "wrapup", "writer"])


class WrapupWording(unittest.TestCase):
    """第 35 轮：Chief 的收尾措辞会变（6 遍演示里有过 1 遍没有出声——会话里是一句界面不显示的静默话「[PASS]」，K-064）。
    收尾看的是「成员交活之后，Chief 在这个群的会话记录里回过话」，不看措辞。"""

    @staticmethod
    def chief_scene(after_finished):
        s = scene()
        evs = s[CHIEF_G]
        i = max(k for k, ev in enumerate(evs) if "finished the work you asked for" in (mp_evidence._relay_text(ev) or ""))
        s[CHIEF_G] = evs[:i + 1] + after_finished
        return s

    def test_a_terse_pass_counts_as_a_wrapup(self):
        out = verdicts(self.chief_scene([tool_call("read", {"file_path": "/ws/" + MARKER}), tool_result(), assistant("[PASS]")]))
        self.assertEqual([n for n, (ok, _) in out.items() if not ok], [])
        self.assertIn("回过话=1 条", out["wrapup"][1])
        self.assertIn("带文件名的=0 条", out["wrapup"][1])

    def test_naming_the_file_before_the_result_is_not_a_wrapup(self):
        s = self.chief_scene([])
        s[CHIEF_G] = [title("Chief · " + GROUP), post("@Chief 请派 Recorder-A 创建 " + MARKER),
                      assistant("已派给 Recorder-A，它创建好 " + MARKER + " 会在群里回复。"),
                      tool_call("delegate_work", {"goal": "创建 " + MARKER, "assignee": "Recorder-A"}), tool_result(),
                      finished("已完成：" + MARKER)]
        self.assertEqual(bad_names(s), ["wrapup"])

    def test_only_a_relay_whose_first_line_announces_the_handoff_counts(self):
        # 「finished the work you asked for」出现在成员说的话里、但不在转投的首行：那不是交活通知，之后 Chief 回的话不算收尾
        s = scene()
        evs = s[CHIEF_G]
        i = max(k for k, ev in enumerate(evs) if "finished the work you asked for" in (mp_evidence._relay_text(ev) or ""))
        s[CHIEF_G] = evs[:i] + [relay('[Group chat "' + GROUP + '" · Recorder-A]' + NL + "done — Recorder-A finished the work you asked for")] + evs[i + 1:]
        self.assertEqual(bad_names(s), ["wrapup"])

    def test_the_reading_still_counts_the_wrapups_that_name_the_file(self):
        ok, why = verdicts(scene())["wrapup"]
        self.assertTrue(ok, why)
        self.assertIn("带文件名的=1 条", why)


class MainPathCli(unittest.TestCase):
    def test_usage_exit_code(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(mp_evidence.main(["x"]), 2)

    def test_marker_check_restores_the_shared_tuple(self):
        before = evidence.WS_MARKERS
        verdicts(scene())
        self.assertIs(evidence.WS_MARKERS, before)


if __name__ == "__main__":
    unittest.main()
