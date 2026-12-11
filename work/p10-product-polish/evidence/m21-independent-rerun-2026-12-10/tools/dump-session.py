#!/usr/bin/env python3
# dump-session.py —— 验收子代理自己用的只读仪器：把一个 home 里指定标题的会话事件按时间打出来（看第 1 遍 Chief 为什么没收尾）。
# 不从检出里 import 任何东西；只读会话文件。
import glob, json, sys, os, time
import zstandard

home = sys.argv[1]
want = sys.argv[2:]
since = sys.argv[3] if False else None

def load(path):
    with open(path, "rb") as fh:
        data = zstandard.ZstdDecompressor().stream_reader(fh).read()
    evs = []
    lines = [l for l in data.decode("utf-8", errors="replace").splitlines() if l.strip()]
    for i, l in enumerate(lines):
        try:
            evs.append(json.loads(l))
        except ValueError:
            if i != len(lines) - 1:
                raise
    return evs

def title(evs):
    t = ""
    for ev in evs:
        if ev.get("type") == "session/title":
            x = (ev.get("data") or {}).get("title")
            if isinstance(x, str):
                t = x
    return t

def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
    return ""

def snip(ev):
    d = ev.get("data") or {}
    t = ev.get("type")
    if t == "user/message":
        src = d.get("source") if isinstance(d.get("source"), dict) else {}
        m = d.get("message") or {}
        return "src=%s/%s id=%s | %s" % (src.get("kind"), src.get("form"), str(d.get("id", ""))[:28], text_of(m.get("content") or d.get("content") or ""))
    if t == "assistant/message":
        m = d.get("message") or {}
        return "%s | %s" % (m.get("role") or "assistant", text_of(m.get("content") or d.get("content") or ""))
    if t == "tool/call":
        a = d.get("arguments")
        a = a if isinstance(a, str) else json.dumps(a, ensure_ascii=False)
        return "name=%s args=%s" % (d.get("name"), a)
    if t == "tool/result":
        m = d.get("message") or {}
        c = m.get("content") or d.get("content") or ""
        return "isError=%s | %s" % (m.get("isError"), text_of(c) if not isinstance(c, str) else c)
    if t == "system/message":
        m = d.get("message") or {}
        return text_of(m.get("content") or "")
    if t == "request/header":
        return "tools=%d" % len(((d.get("header") or {}).get("tools")) or [])
    return json.dumps(d, ensure_ascii=False)[:120] if d else ""

files = sorted(glob.glob(home + "/.ds-bot/sessions/**/session-*/session.v4.jsonl.zstd", recursive=True))
for f in files:
    evs = load(f)
    ti = title(evs)
    if want and ti not in want:
        print("## [略] 标题=%r 事件数=%d" % (ti, len(evs)))
        continue
    print("## 标题=%r 文件=%s 事件数=%d" % (ti, f.replace(home, "<home>"), len(evs)))
    for ev in evs:
        t = ev.get("type")
        if t in ("session/title",):
            continue
        tm = ev.get("time", 0)
        ts = time.strftime("%H:%M:%S", time.localtime(tm / 1000)) if isinstance(tm, (int, float)) and tm > 1e12 else str(tm)
        line = "%s %-16s %s" % (ts, t, snip(ev))
        print("   " + line.replace("\n", " ⏎ ")[:330])
