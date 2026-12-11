#!/usr/bin/env python3
'''第 35 轮演示第 1 遍（不过的那一遍）：Chief 在群里那段会话说了什么。只读；用仓库自己的读取函数。'''
import sys, os, json, time
REPO = os.environ.get("HIVEBOT_REPO") or "/tmp/bot-wt/r35"
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, os.path.join(REPO, "work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts"))
import fresh_boot_evidence as fbe
import mp_evidence as mpe
home = sys.argv[1]
sessions, main_ids = fbe.load_evidence(home)
def hm(t):
    try: return time.strftime("%H:%M:%S", time.localtime(float(t) / (1000 if float(t) > 1e11 else 1)))
    except Exception: return str(t)[-8:]
for k, evs in sessions.items():
    title = mpe._titles(evs)
    if not (title.startswith("Chief · ") or title == "Chief" or title.startswith("Recorder-A · ")):
        continue
    print("==", title, "|", os.path.basename(k)[:30], "| 事件", len(evs))
    for ev in evs:
        t = ev.get("type"); d = ev.get("data") or {}
        if t == "user/message":
            src = d.get("source"); sk = src.get("kind") if isinstance(src, dict) else None
            print("  ", hm(ev.get("time", 0)), "用户[" + str(sk) + "]", fbe._user_text(ev)[:230].replace("\n", " "))
        elif t == "assistant/message":
            print("  ", hm(ev.get("time", 0)), "助手", " ".join(fbe._assistant_texts(ev))[:330].replace("\n", " "))
        elif t == "tool/call":
            print("  ", hm(ev.get("time", 0)), "调用", d.get("name"), str(d.get("arguments"))[:150].replace("\n", " "))
        elif t == "turn/end":
            print("  ", hm(ev.get("time", 0)), "turn/end", str(d.get("reason")))
