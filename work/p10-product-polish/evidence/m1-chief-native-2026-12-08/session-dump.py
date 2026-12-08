#!/usr/bin/env python3
"""主 bot 会话读数（p10，2026-12-08）：每个 home 一行——插件投进来的消息数、最新一次请求的系统提示是不是 DS-Bot 原生的、
原生工具在不在、挂了几个插件工具。用法：session-dump.py <home>...   （只读；用 zstd 解会话文件）"""
import glob
import json
import subprocess
import sys

ZSTD = "/home/lingxufeng/miniconda3/bin/zstd"
NATIVE_MARKERS = ("How your Bot team works", "Chief of Staff", "Main Bot")
NATIVE_TOOLS = ("bash", "write", "edit", "grep", "web_search")


def read(path):
    raw = subprocess.run([ZSTD, "-dc", path], capture_output=True).stdout.decode("utf-8", "replace")
    for line in raw.splitlines():
        try:
            yield json.loads(line)
        except ValueError:
            continue


def main(home):
    try:
        state = json.load(open(home + "/.ds-bot/bot/state.json"))
        chief = state["mainBotIds"][0]
        files = glob.glob(home + "/.ds-bot/sessions/*/" + chief + "/session.v4.jsonl.zstd")
    except Exception as error:  # noqa: BLE001
        print(home, "skip:", error)
        return
    requests = plugin = 0
    prompt, tools = "", []
    for path in files:
        for ev in read(path):
            kind = ev.get("type")
            data = ev.get("data") or {}
            if kind == "system/message":
                prompt = " ".join(c.get("text", "") for c in data["message"]["content"] if c.get("type") == "text")
            elif kind == "request/header":
                requests += 1
                tools = [t.get("name") for t in data["header"].get("tools", [])]
            elif kind == "user/message":
                source = data.get("source") if isinstance(data.get("source"), dict) else {}
                if source.get("kind") == "dsh-superagent" or str(data.get("id", "")).startswith("dsh-superagent:"):
                    plugin += 1
    print("%s | requests=%d | plugin messages in the Chief session=%d | system prompt chars=%d | native markers=%s | plugin prompt header=%s"
          % (home, requests, plugin, len(prompt), {m: prompt.count(m) for m in NATIVE_MARKERS}, prompt.startswith("[dsh-superagent prompt revision")))
    print("    tools=%d | native tools present=%s | orchestrator_* tools=%d"
          % (len(tools), {t: t in tools for t in NATIVE_TOOLS}, sum(1 for t in tools if t.startswith("orchestrator_"))))


if __name__ == "__main__":
    for h in sys.argv[1:]:
        main(h)
