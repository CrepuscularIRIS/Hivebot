#!/usr/bin/env python3
"""把一个 home 里的会话事件按时间排成一张表（哪一轮、谁说了什么、调了什么工具），用来解释 soak 里某一段发生了什么。

用法：soak-timeline.py <fresh home> <起 HH:MM:SS> <止 HH:MM:SS>
事件的时间取会话文件里每个事件自带的 time（毫秒）。只列 turn/start、turn/end、tool/call、user/message、assistant/message。
"""
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("HIVEBOT_REPO") or os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "scripts"))
import fresh_boot_evidence as f  # noqa: E402


def main(argv):
    fresh, lo, hi = argv[1], argv[2], argv[3]
    sessions, main_ids = f.load_evidence(fresh)
    rows = []
    for key, evs in sessions.items():
        is_main = f._is_main_session(key, main_ids)
        who = ("CHIEF " + key.split("/")[-2][9:17]) if is_main else "worker"
        for ev in evs:
            t = ev.get("time")
            if not isinstance(t, (int, float)):
                continue
            clock = datetime.datetime.fromtimestamp(t / 1000).strftime("%H:%M:%S")
            kind, d = ev.get("type"), ev.get("data") or {}
            if kind == "turn/start":
                row = "turn/start " + str(d.get("turn"))
            elif kind == "turn/end":
                row = "turn/end " + str(d.get("turn")) + " " + json.dumps(d.get("reason"), ensure_ascii=False)[:150]
            elif kind == "tool/call":
                row = "  tool " + str(d.get("name")) + " " + json.dumps(d.get("arguments"), ensure_ascii=False)[:110]
            elif kind == "user/message":
                row = "USER human=" + str(f._is_human_user(ev)) + " " + " ".join(f._user_text(ev)).replace("\n", " ")[:110]
            elif kind == "assistant/message":
                text = " ".join(f._assistant_texts(ev)).replace("\n", " ")
                row = ("CHIEF-SAYS " if is_main else "worker-says ") + text[:130]
            else:
                continue
            rows.append((t, clock, who, row))
    rows.sort(key=lambda r: r[0])
    for _, clock, who, row in rows:
        if lo <= clock <= hi:
            print(clock, who.ljust(7), row)


if __name__ == "__main__":
    main(sys.argv)
