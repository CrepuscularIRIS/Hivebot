#!/usr/bin/env python3
"""AC-1 主路径（建成员 → 建群 → 提及 Chief 派活 → 拿到结果）的文件层判据。

单一真源：main-path-walk.sh 调 main()（读 home 里的会话文件），单元测试调 judge()（合成事件）。
读数全部来自 DS-Bot 自己落盘的东西：<home>/.ds-bot/bot/state.json 和 .ds-bot/sessions/**/session.v4.jsonl.zstd。
会话标题的形状（0.4.7 实测）：主会话「Chief」；每个 Bot 在每个群里各有一段「<Bot> · <群名>」；群自己还有一段标题就是群名。

判据（全部成立才算过）：
  writer     结果文件是 <Bot> 在这个群里的那段会话用 write/edit/bash 写的，Chief 的任何会话都没写过它
  delegated  Chief 在这个群里的那段会话调过 delegate_work，参数里点到了 <Bot>
  reported   <Bot> 在这个群里的那段会话发过带文件名的回复（它自己的话，或 post_to_group 发出去的内容；写文件那次调用不算）
  wrapup     成员交活之后，Chief 在这个群里的那段会话回过话。回的话里带不带文件名只记读数：Chief 的措辞每次不一样，
             6 遍演示里有过 1 遍只回「[PASS]」（2026-12-10 第 35 轮，K-064）；在那之前要求带文件名，那一遍被判成不过
  plugin     所有会话里插件（dsh-superagent）投进来的消息数 = 0
  native     Chief 主会话最新一次请求是原生的（沿用 fresh-boot 的 A6/A7 判法）
  human      Chief 那段群会话里，人发的、含结果文件名的消息（经群转投，首行是 new message in the group）恰好 1 条，没有重复
  toolerr    Chief 与 <Bot> 的群会话、Chief 主会话里，isError 的工具结果 = 0
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("HIVEBOT_REPO") or os.path.abspath(os.path.join(HERE, "../../../../../.."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import fresh_boot_evidence as fbe  # noqa: E402

CHECKS = ("writer", "delegated", "reported", "wrapup", "plugin", "native", "human", "toolerr")


def _titles(evs):
    title = ""
    for ev in evs:
        if ev.get("type") == "session/title":
            t = (ev.get("data") or {}).get("title")
            if isinstance(t, str):
                title = t
    return title


def _tool_args_text(ev):
    args = (ev.get("data") or {}).get("arguments")
    return args if isinstance(args, str) else json.dumps(args, ensure_ascii=False)


def _tool_error(ev):
    if ev.get("type") != "tool/result":
        return False
    return bool(((ev.get("data") or {}).get("message") or {}).get("isError") is True)


def _relay_text(ev):
    """群里转投给某个 Bot 的消息（source.kind=bot, form=relay）；不是就回 None。"""
    if ev.get("type") != "user/message":
        return None
    source = (ev.get("data") or {}).get("source")
    if isinstance(source, dict) and source.get("kind") == "bot" and source.get("form") == "relay":
        return fbe._user_text(ev)
    return None


def judge(sessions, main_ids, marker, bot, group=None):
    """sessions：{会话文件路径: [事件]}；main_ids：Chief 主会话 id 集合；marker：结果文件名；bot：成员名。回 {判据: (ok, 说明)}。"""
    saved = fbe.WS_MARKERS
    fbe.WS_MARKERS = (marker,)
    try:
        titles = {key: _titles(evs) for key, evs in sessions.items()}
        # 给的群名不是群窗口标题的样子（不以「You, 」开头）就不是群名：2026-12-10 第 35 轮第二次重跑，走查脚本建群后读到的是
        # 上一个会话的标题「Recorder-A」，跟着它认群，整遍判不过（K-068）。这种照「没给群名」处理，自己认。
        if not group or not group.startswith("You, "):
            groups = sorted({t for t in titles.values() if t.startswith("You, ") and bot in t and "Chief" in t})
            group = groups[0] if groups else ""
        rec_keys = [k for k, t in titles.items() if t == bot + " · " + group]
        chief_keys = [k for k, t in titles.items() if t == "Chief · " + group]
        main_keys = [k for k in sessions if fbe._is_main_session(k, main_ids)]

        writers = sorted({titles[k] for k, evs in sessions.items() for ev in evs if fbe._writes_marker(ev)})
        rec_ok = bool(rec_keys) and all(any(fbe._writes_marker(ev) for ev in sessions[k]) for k in rec_keys)
        chief_wrote = any(t == "Chief" or t.startswith("Chief · ") for t in writers)
        out = {"writer": (rec_ok and not chief_wrote and len(writers) > 0,
                          "写它的会话=" + (", ".join(writers) or "无") + "；成员的群会话=" + str(len(rec_keys)) + " 段")}

        delegated = [ev for k in chief_keys for ev in sessions[k]
                     if ev.get("type") == "tool/call" and (ev.get("data") or {}).get("name") == "delegate_work"]
        out["delegated"] = (any(bot in _tool_args_text(ev) for ev in delegated),
                            "Chief 的 delegate_work=" + str(len(delegated)) + " 次；群=" + (group or "没找到"))

        # 「回复了文件名」只认两种：成员自己说的话里带文件名，或者它调 post_to_group 发的内容里带文件名。
        # 写文件那次工具调用的参数里也有文件名，不算回复（单测抓到过这个假通过）。
        reported = any((ev.get("type") == "assistant/message" and marker in " ".join(fbe._assistant_texts(ev)))
                       or (ev.get("type") == "tool/call" and (ev.get("data") or {}).get("name") == "post_to_group"
                           and marker in _tool_args_text(ev))
                       for k in rec_keys for ev in sessions[k])
        out["reported"] = (reported, "成员发过带文件名的回复=" + str(reported))

        # 收尾：成员交活（「… finished the work you asked for」那条转投）之后，Chief 在这个群里回过话就算。文件名成员已经发进群里了（见 reported）。
        # 按会话里的先后顺序看，不看时间戳；Chief 在交活之前提到过文件名不算收尾。
        replies = named = 0
        for k in chief_keys:
            after = False
            for ev in sessions[k]:
                r = _relay_text(ev)
                if r is not None and "finished the work you asked for" in r.split(chr(10))[0]:
                    after = True
                    continue
                if after and ev.get("type") == "assistant/message":
                    replies += 1
                    named += marker in " ".join(fbe._assistant_texts(ev))
        out["wrapup"] = (replies > 0, "成员交活之后 Chief 在群里回过话=" + str(replies) + " 条；其中带文件名的=" + str(named) + " 条")

        plugin = sum(1 for evs in sessions.values() for ev in evs if fbe._plugin_message(ev))
        out["plugin"] = (plugin == 0, "插件投进来的消息=" + str(plugin))

        state, problems = fbe.judge_native(fbe.chief_view(sessions, main_ids))
        out["native"] = (state == "ok", "Chief 主会话原生=" + state + ("；" + "；".join(problems) if problems else ""))

        relays = [_relay_text(ev) for k in chief_keys for ev in sessions[k]]
        # 人发的那条：首行是「[Group chat "…" · new message in the group]」；「… finished the work you asked for」是结果的转投，不算人发的
        hits = [r for r in relays if r is not None and marker in r and "new message in the group]" in r.split(chr(10))[0]]
        dup = len(hits) - len(set(hits))
        out["human"] = (len(hits) == 1 and dup == 0, "Chief 群会话里带文件名的转投=" + str(len(hits)) + " 条，重复=" + str(dup))

        scope = chief_keys + rec_keys + main_keys
        errs = sum(1 for k in scope for ev in sessions[k] if _tool_error(ev))
        out["toolerr"] = (errs == 0, "isError 的工具结果=" + str(errs))
        return out
    finally:
        fbe.WS_MARKERS = saved


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 3:
        print("usage: mp_evidence.py <home> <结果文件名> <成员名> [群名]", file=sys.stderr)
        return 2
    home, marker, bot = argv[:3]
    group = argv[3] if len(argv) > 3 else None
    sessions, main_ids = fbe.load_evidence(home)
    out = judge(sessions, main_ids, marker, bot, group)
    bad = 0
    for name in CHECKS:
        ok, why = out[name]
        bad += 0 if ok else 1
        print("main-path " + name + "=" + ("ok" if ok else "FAIL") + "  " + why)
    print("main-path RESULT: " + ("PASS" if bad == 0 else "FAIL (" + str(bad) + ")"))
    return 0 if bad == 0 else 5


if __name__ == "__main__":
    sys.exit(main())
