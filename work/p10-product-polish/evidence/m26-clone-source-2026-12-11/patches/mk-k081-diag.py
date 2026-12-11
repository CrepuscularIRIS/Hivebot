#!/usr/bin/env python3
"""K-081 的诊断材料（都从第 4 遍那一套试验目录里现读，不入库原件）：协调库里的委派和等待（不过的第 4 遍 vs 过的第 3 遍）、
Chief 和 worker 会话在出问题那几分钟里的事件（每行截短）、DS-Bot 0.4.7 里拒掉 New part 的那几行。
用法：python3 mk-k081-diag.py  → /tmp/r38-run/k081-diag/"""
import datetime, io, json, os, sqlite3, subprocess
O = "/tmp/r38-run/k081-diag"; os.makedirs(O, exist_ok=True)
T = {"第 4 遍（b9abbf4e，第 5 步不过）": "/tmp/bot-r38l-accept", "第 3 遍（fa85326b，第 5 步过）": "/tmp/bot-r38k-accept"}
f = lambda v: datetime.datetime.fromtimestamp(v / 1000).strftime("%H:%M:%S") if v else "-"


def dumps():
    out = []
    for tag, acc in T.items():
        src = acc + "/trial/home-fresh/.ds-bot/bot/coordination.sqlite"
        out.append("== " + tag + "  " + src)
        con = sqlite3.connect("file:" + src + "?mode=ro", uri=True)
        for r in con.execute("select work_ref, kind, status, created_at, updated_at, finished_at from works order by created_at"):
            out.append("  委派 %s | %s | %s | 建立 %s | 最后更新 %s | 结束 %s" % (r[0] or "（前台）", r[1], r[2], f(r[3]), f(r[4]), f(r[5])))
        for r in con.execute("select wait_id, kind, required, status, created_at, resolved_at from waits order by created_at"):
            out.append("  等待 %s | %s | 必需=%s | %s | 建立 %s | 了结 %s" % (r[0][:46], r[1], r[2], r[3], f(r[4]), f(r[5])))
        con.close()
    return out


def events(jsonl, lo, hi, skip=()):
    out = []
    for i, line in enumerate(io.open(jsonl, encoding="utf-8")):
        try:
            ev = json.loads(line)
        except Exception:
            continue
        t = ev.get("time")
        if not t:
            continue
        ts = datetime.datetime.fromtimestamp(t / 1000).strftime("%H:%M:%S.%f")[:-3]
        if not (lo <= ts[:8] <= hi):
            continue
        typ = ev.get("type")
        if typ in skip:
            continue
        out.append("  %3d %s %s %s" % (i, ts, typ, json.dumps(ev.get("data") or {}, ensure_ascii=False)[:230]))
    return out


head = ["K-081 的诊断材料（作者；2026-12-11 第 38 轮）。原件在第 4 遍那套试验目录里（/tmp/bot-r38l-accept，不入库），这里是从原件读出来的文字。",
        "结论：第 5 步 C8 不过不是崩溃恢复的问题，是第 2 步留下的状态——worker 在问候那一轮用 ask_user 提了「Where should I start?」，没人回答；",
"标记文件一出现第 2 步就停了引擎（两次），worker 做 W1 的那一轮被切断，W1 一直停在 waiting；下一次启动因为有没回答的提问不续跑；",
"Chief 名下这件没做完的委派有一个打开的必需等待，DS-Bot 把它当作「还有活动」，手动 New part 被拒，提示语说的是「等当前这一轮结束」。", ""]
io.open(O + "/coordination-works-and-waits.txt", "w", encoding="utf-8").write("\n".join(head + dumps()) + "\n")
S = "/tmp/bot-r38l-accept/trial/home-fresh/.ds-bot/sessions/--tmp-bot-r38l-accept-trial-home-fresh-.ds-bot-bot-workspace--"
subprocess.run(["zstd", "-dc", S + "/session-eefb54bb-6ec7-44b0-8efa-04e892081b65/session.v4.jsonl.zstd"], stdout=open("/tmp/r38-run/chief-r38l.jsonl", "wb"), check=True)
subprocess.run(["zstd", "-dc", S + "/session-92eb9f89-b322-40ee-88b9-2ce06c243913/session.v4.jsonl.zstd"], stdout=open("/tmp/r38-run/worker-r38l.jsonl", "wb"), check=True)
skip = ("request/header", "request/context", "permission/preset", "sandbox/mode", "approval/policy")
io.open(O + "/chief-session-window.txt", "w", encoding="utf-8").write("\n".join(head[:1] + [
    "Chief 会话（session-eefb54bb…），15:18:39–15:20:23：第 6 轮汇报 W2 完成，第 7 轮回答探针的问题（15:18:44.56–15:18:54.74，10 秒），",
    "之后到 15:20:16 之间没有任何新一轮——New part 被拒的那 60 秒里 Chief 是空着的。"] + events("/tmp/r38-run/chief-r38l.jsonl", "15:18:39", "15:20:23", skip)) + "\n")
io.open(O + "/worker-session-window.txt", "w", encoding="utf-8").write("\n".join(head[:1] + [
    "worker 会话（session-92eb9f89…）。15:12:40–15:14:00（第 2 步）：第 1 轮是问候，15:13:35 用 ask_user 提问（卡留在界面上，没人回答）；",
    "W1 在 15:12:42 到了收件箱，第 2 轮写完文件（15:13:42.58）0.3 秒后就被停引擎切断（disposed）；重启后的第 3 轮读完文件又被切断（15:14:00.57）。",
    "之后到 15:17:02（第 5 步的 W2）之间 worker 没有再跑过：W1 没有被续跑。"] + events("/tmp/r38-run/worker-r38l.jsonl", "15:12:40", "15:14:00", skip)
    + ["", "15:17:02–15:18:39（第 5 步）：第 4 轮做 W2 时引擎被杀，第 5 轮续跑做完（W2 在 15:18:39 了结）。"]
    + events("/tmp/r38-run/worker-r38l.jsonl", "15:17:02", "15:18:39", skip)) + "\n")
# DS-Bot 0.4.7 里拒掉 New part 的那几行（只引关键行，带行号）
P = "/tmp/bot-r38l-accept/trial/squashfs-root/resources/app/node_modules/ds-bot/src/host/parts.js"
L = io.open(P, encoding="utf-8").read().split("\n")
keep = []
for n in (2064, 2066, 2069, 2070, 2071, 2072, 2073, 2803, 6420, 6455, 6456):
    keep.append("  %d: %s" % (n, L[n - 1].strip()[:200]))
io.open(O + "/refusal-code.txt", "w", encoding="utf-8").write("\n".join(head[:1] + [
    "DS-Bot 0.4.7（node_modules/ds-bot/src/host/parts.js）里手动 New part 被拒的两处，和「还有活动」的判定（只引关键行）："] + keep) + "\n")
for name in sorted(os.listdir(O)):
    t = io.open(O + "/" + name, encoding="utf-8").read()
    print(name, len(t.splitlines()), "行", "个人路径" if "/home/lingxufeng" in t else "")
