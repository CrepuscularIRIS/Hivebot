#!/usr/bin/env python3
"""fresh-boot A3/A4 断言判据（纠错轮五抽出：4b922fde 复测 #5——判据不可测=反例防不住）。

单一真源：fresh-boot.sh 调 main()（文件层证据），单元测试调 judge_sessions()（合成事件）。
判词语义见 fresh-boot.sh 内注释；此处只维护判定逻辑本身。
"""
import glob
import json
import os
import re
import sqlite3
import sys

INJECTED_PREFIXES = ("[Bot team setup]", "[Message from Chief]", "<system-reminder>",
                     "Current runtime context", "Time sampled while preparing")
WRITE_TOOLS = ("write", "edit", "bash", "pwsh")
WS_MARKERS = ("boot-check.txt", "bot/workspace/boot-check")
ORCHESTRATION_TOOLS = ("create_bot", "message_bot", "list_bots")
PERSONA = "chief of staff"  # 人格开场锚（大小写不敏感：实测 Chief 会写成小写 "chief of staff"）


def _user_text(ev):
    for part in ev.get("data", {}).get("content", []):
        if isinstance(part, dict) and part.get("type") == "text":
            return part.get("text", "")
    return ""


def _is_human_user(ev):
    """人类消息 = user/message 且 source.kind == "user"（会话文件实测）。

    带 source 的一律按来源判：bot（kickoff / handoff / reply 转投）、runtime-context、
    dsh-superagent 等都是注入，不是人说的；不带 source 的合成事件回退到文本前缀规则。
    """
    if ev.get("type") != "user/message":
        return False
    source = (ev.get("data") or {}).get("source")
    if isinstance(source, dict):
        return source.get("kind") == "user"
    return not _user_text(ev).lstrip().startswith(INJECTED_PREFIXES)


def _is_kickoff_relay(ev):
    """DS-Bot bot 的 kickoff 注入（会话文件实测：source.kind=bot, form=relay, role=kickoff）。

    主 bot 与 worker 的 kickoff 同形——worker 由 create_bot 建成时也有自己的 kickoff
    （"[Bot team setup] Chief just created you…"）。所以 kickoff 本身不认身份，
    A3 只对 main_bot_ids() 认定的主 bot 会话判定。
    """
    if ev.get("type") != "user/message":
        return False
    source = (ev.get("data") or {}).get("source")
    return isinstance(source, dict) and source.get("kind") == "bot" and source.get("role") == "kickoff"


def _assistant_texts(ev):
    content = (ev.get("data") or {}).get("message", {}).get("content", [])
    return [p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text"]


def _writes_marker(ev):

    """落盘调用与 marker 的因果绑定：write/edit 只认 path 类参数；bash/pwsh 认写入形态（重定向/tee/heredoc）。"""
    name = ev.get("data", {}).get("name", "")
    if name in ("write", "edit"):
        args_obj = ev.get("data", {}).get("arguments") or {}
        if isinstance(args_obj, str):
            try:
                args_obj = json.loads(args_obj)
            except ValueError:
                args_obj = {}
        items = args_obj.items() if isinstance(args_obj, dict) else []
        path_args = " ".join(str(v) for k, v in items
                             if isinstance(v, str) and ("path" in k.lower() or k.lower() in ("file", "file_path", "target")))
        return any(mk in path_args for mk in WS_MARKERS)
    if name in ("bash", "pwsh"):
        # 审查 F3：重定向/tee 的**目标**才是写入处——"grep x /ws/boot-check.txt > /tmp/out"
        # 是读取（marker 只出现在源位置），不得计为 worker 落盘。
        # 二轮：先剥 json.dumps 的 \" 转义（否则捕获会在转义引号处截断成单个反斜杠而漏判），
        # 再做目标绑定；tee 加 \b 词边界防 "sometee" 子串误配。
        args = json.dumps(ev.get("data", {}).get("arguments", "")).replace("\\", "")
        targets = re.findall(r'(?:>>?|\btee(?:\s+-a)?)\s*["\']?([^\s"\'|;&]+)', args)
        return any(any(mk in t for mk in WS_MARKERS) for t in targets)
    return False


def main_bot_ids(state):
    """DS-Bot 认定的主 bot（state.json mainBotIds[0]）及其全部聊天段的会话 id。

    镜像 DS-Bot store.js chatOf：当前段 = 条目 sessionId（空白则仍是 bot id）；openParts[] 及
    各自 segments[]、条目自己的 segments[] 也都是这个 bot 的聊天段。读不到（无 state / 无
    mainBotIds / 类型不符）回空集——空集 = 主 bot 身份未解析，调用方不得据此判 A3。
    """
    mains = state.get("mainBotIds") if isinstance(state, dict) else None
    bot_id = mains[0] if isinstance(mains, list) and mains else None
    if not isinstance(bot_id, str) or not bot_id.strip():
        return set()
    ids = {bot_id}
    entry = (state.get("bots") or {}).get(bot_id)
    if not isinstance(entry, dict):
        return ids

    def index(part):
        sid = part.get("sessionId")
        if isinstance(sid, str) and sid.strip():
            ids.add(sid)
        for seg in part.get("segments") or []:
            if isinstance(seg, dict) and isinstance(seg.get("sessionId"), str) and seg["sessionId"]:
                ids.add(seg["sessionId"])

    index(entry)
    for part in entry.get("openParts") or []:
        if isinstance(part, dict):
            index(part)
    return ids


def _is_main_session(key, main_ids):
    """会话标识可能是会话文件路径：按路径分量拆开，任一分量精确等于主 bot 的某个会话 id。"""
    return bool(main_ids) and any(part in main_ids for part in re.split(r"[/\\]+", str(key)))


def judge_a3(evs):
    """单个主 bot 会话的 A3：PASS | FAIL | SKIP。"""
    first_human = next((i for i, e in enumerate(evs) if _is_human_user(e)), None)
    # Chief 在首条人类消息之前有没有真的开口：有文字的一条 assistant 消息才算（只带工具调用、没有文字的不算）。
    first_open = next((i for i, e in enumerate(evs)
                       if e.get("type") == "assistant/message" and any(x.strip() for x in _assistant_texts(e))), None)
    opened_before_human = first_open is not None and (first_human is None or first_open < first_human)
    for i, ev in enumerate(evs):
        if ev.get("type") != "assistant/message":
            continue
        if any(PERSONA in x.lower() for x in _assistant_texts(ev)):
            if first_human is None or i < first_human:
                return "PASS"
            # 人格字样出现在首条人类消息之后，而 Chief 在那之前已经开过场：这一句是人问话之后的回答
            # （实测 2026-12-11：开场是中文「首席管家」，剧本重启后用英语问「who are you」，它答 "Chief of Staff Bot"），
            # 不是迟到的开场——不在这里判 FAIL，交给下面「kickoff relay 之后先于人开口」的第二锚。
            # 首条人类消息之前没有开过场的，带人格字样的这一句才是迟到的开场：FAIL。
            if not opened_before_human:
                return "FAIL"
    if any(_is_kickoff_relay(e) for e in evs):
        # 开场没有 "chief of staff" 字样时的第二锚：kickoff relay 之后 Chief 先于首条人类消息开口。
        # 只把 SKIP 升为 PASS，绝不升为 FAIL——有 relay 但 Chief 没在首条人类消息前开口的仍是 SKIP（成因由 A3-reason 报）。
        first_assistant = next((i for i, e in enumerate(evs) if e.get("type") == "assistant/message"), None)
        if first_assistant is not None and (first_human is None or first_assistant < first_human):
            return "PASS"
    return "SKIP"


def judge_sessions(sessions, main_ids=None):
    """sessions: {会话标识: [事件dict, ...]} → {"A3": PASS|FAIL|SKIP, "A3-reason": str, "A4-worker": bool, "A4-chief": bool}。

    "A3-reason" 把 SKIP 的成因分开报（顾问复核 F0：同一个 SKIP 既可能是「kickoff 投了但 Chief 没先开口」，
    也可能是「主 bot 身份根本没解析到」，只看 A3=… 会把后者当正常放行）：
      judged               A3 是 PASS 或 FAIL（至少一个主 bot 会话判定完成）；
      main-bot-unresolved  读不到主 bot 身份（state.json 缺失 / 无 mainBotIds）——A3 没有被判定；
      main-session-missing 身份已解析，但没有任何会话文件属于主 bot——A3 没有被判定；
      kickoff-not-released 主 bot 会话在场，有 kickoff relay（roster.js sendKickoff 已投递）、但 Chief 在首条
                            人类消息之前没有开口（用户先写了话、开场白后来才投递，就落到这一种）；
      no-opening-evidence  主 bot 会话在场，却连 kickoff relay 都没有——roster 根本没把开场白投进来
                            （clean home 首启的主 bot 还没选模型时就是这样：greeting 存在 bot.kickoff，
                            releaseKickoff 要等它有模型）。不是「投了没开口」，不得混同。
                            这里只报成因、不决定放行：fresh-boot.sh 的 A3 只有 PASS 算过，四种 SKIP 成因一律 RC=1。

    main_ids: 主 bot 的会话 id 集合（main_bot_ids()）。A3 只对这些会话判定——worker 也有自己的
        kickoff 开场（事件形状与主 bot同形），不认身份就会被 worker 的开场顶成假 PASS；
        身份未解析（None/空集）时 A3 恒 SKIP，不报 FAIL。
    A3: 人格开场（'chief of staff'，大小写不敏感）必须出现在首条人类 user 消息之前（真 kickoff），
        否则该会话 FAIL——除非 Chief 在首条人类消息之前已经开过场：那一句带人格字样的是人问话后的回答，
        不是迟到的开场（实测：开场写「首席管家」，之后用英语问「who are you」才出现 "Chief of Staff"）；
        无开场时若有 kickoff relay 且 Chief 先于首条人类消息开口也算 PASS；
        其余=SKIP（不掩盖，也不替剧本判死）。多会话聚合：任一 FAIL 即 FAIL（最严，
        审查 F3：不允许后遍历会话的结果覆盖先前的 FAIL）。
    A4-worker: 某会话写了 marker（路径级因果）且全程无编排工具 = 真委派落盘（看全部会话）。
    A4-chief: 某会话有编排工具 = Chief 派活。
    """
    a3_results = []
    a4w = a4c = False
    for key, evs in sessions.items():
        if _is_main_session(key, main_ids):
            a3_results.append(judge_a3(evs))
        calls = [e.get("data", {}).get("name", "") for e in evs if e.get("type") == "tool/call"]
        if any(_writes_marker(e) for e in evs if e.get("type") == "tool/call") \
                and not any(c in ORCHESTRATION_TOOLS for c in calls):
            a4w = True
        if any(c in ORCHESTRATION_TOOLS for c in calls):
            a4c = True
    if "FAIL" in a3_results:
        a3, reason = "FAIL", "judged"
    elif "PASS" in a3_results:
        a3, reason = "PASS", "judged"
    elif not main_ids:
        a3, reason = "SKIP", "main-bot-unresolved"
    elif not a3_results:
        a3, reason = "SKIP", "main-session-missing"
    elif any(_is_kickoff_relay(e) for key, evs in sessions.items() if _is_main_session(key, main_ids) for e in evs):
        a3, reason = "SKIP", "kickoff-not-released"
    else:
        a3, reason = "SKIP", "no-opening-evidence"
    return {"A3": a3, "A3-reason": reason, "A4-worker": a4w, "A4-chief": a4c}


def a4_trace(sessions, main_ids=None):
    """K-019 诊断：A4-worker 不是 PASS 时，逐会话说清「谁提到了结果文件、这次写入认不认得出、为什么没算数」。

    只读，不参与判定（判定只在 judge_sessions）。每个有过工具调用的会话出一行：
      session / main（是不是主 bot 的会话）/ tools（工具名→次数）/ writes_marker（_writes_marker 认出了写入）
      / orchestration（这个会话调过的编排工具）/ marker_calls（参数里提到结果文件的每一次调用：工具名、认没认出、参数开头）
      / reason：
        counted                   写了结果文件且没调编排工具——judge_sessions 就是靠它判 A4-worker 的；
        orchestration-in-session  提到了结果文件，但同一个会话里调过编排工具（Chief 自己写就是这一种；
                                  worker 顺手调了 list_bots 也是这一种——那是判据过严，不是产品问题）；
        not-recognized            提到了结果文件，但没有一次写入被 _writes_marker 认出（判据漏认了写入方式：
                                  cp / mv / python / node 等）；
        no-marker-call            这个会话的工具调用都没提到结果文件。
    一个都没有 counted 而 A4-worker=FAIL：看上面三种原因里出现了哪一种。
    """
    out = []
    for key, evs in sessions.items():
        calls = [e for e in evs if e.get("type") == "tool/call"]
        if not calls:
            continue
        tools, marker_calls, orch = {}, [], set()
        for e in calls:
            name = e.get("data", {}).get("name", "")
            tools[name] = tools.get(name, 0) + 1
            raw = json.dumps(e.get("data", {}).get("arguments", ""), ensure_ascii=False)
            if any(mk in raw for mk in WS_MARKERS):
                marker_calls.append({"name": name, "recognized": bool(_writes_marker(e)), "args_head": raw[:200]})
            if name in ORCHESTRATION_TOOLS:
                orch.add(name)
        writes = any(c["recognized"] for c in marker_calls)
        if not marker_calls:
            reason = "no-marker-call"
        elif orch:
            reason = "orchestration-in-session"
        elif not writes:
            reason = "not-recognized"
        else:
            reason = "counted"
        out.append({"session": str(key), "main": _is_main_session(key, main_ids), "tools": tools,
                    "writes_marker": writes, "orchestration": sorted(orch), "marker_calls": marker_calls,
                    "reason": reason})
    return out


def trace_lines(entries):
    """a4_trace 的结果压成一行一个 JSON 对象（键序固定），给 fresh-boot.sh 原样打印。"""
    return [json.dumps(e, ensure_ascii=False, sort_keys=True) for e in entries]


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _load_events(path):
    """读一个会话文件的全部事件；引擎还在追加时最后一行可能只写了一半——只丢这半行，并在 stderr 报一声。

    实测（r21 主会话 38553 字节，逐个截断点试 3777 次）：截断落在最后一行中间时 json.loads 抛
    JSONDecodeError（7/3777）。--opening 每 3s 轮询，撞上就是判据自己崩溃而不是「还没开场」；
    终局证据那一次撞上，bash 侧拿到的就是空串、整轮没有证据地 RC=1。只容最后一行：
    中间的行坏了是真损坏，照样抛。
    """
    import zstandard
    dec = zstandard.ZstdDecompressor()
    with open(path, "rb") as fh:
        data = dec.stream_reader(fh).read()
    lines = [line for line in data.decode("utf-8", errors="replace").splitlines() if line.strip()]
    events = []
    for i, line in enumerate(lines):
        try:
            events.append(json.loads(line))
        except ValueError:
            if i != len(lines) - 1:
                raise
            print("torn tail dropped (file still being written): {}".format(path), file=sys.stderr)
    return events


def load_evidence(fresh):
    """读 fresh home 的主 bot 身份与全部会话事件（A3/A4 判定与 --opening 等待共用）。"""
    main_ids = main_bot_ids(_read_json(fresh + "/.ds-bot/bot/state.json"))
    files = sorted(glob.glob(fresh + "/.ds-bot/sessions/**/session-*/session.v4.jsonl.zstd", recursive=True))
    sessions = {}
    for f in files:
        sessions[f] = _load_events(f)
    return sessions, main_ids


def opening(fresh):
    """主 bot 是否已经在首条人类消息之前开场（A3 的 PASS 条件，单独拿来当等待条件）。

    剧本必须等到它成立才发首条编排，否则首条人类消息会抢在 kickoff 前面，A3 永远判不了。
    身份未解析 / 主会话缺失时返回 False（等不到 = 剧本失败，不猜）。
    """
    sessions, main_ids = load_evidence(fresh)
    verdicts = [judge_a3(evs) for key, evs in sessions.items() if _is_main_session(key, main_ids)]
    return "PASS" in verdicts


# ---- p10（2026-12-08，M1 / AC-2）：Chief 会话归 DS-Bot 和用户管，插件只监听它 ----
PLUGIN_SOURCE = "dsh-superagent"
PLUGIN_ID_PREFIX = "dsh-superagent:"
PLUGIN_PROMPT_HEAD = "[dsh-superagent prompt revision"
# DS-Bot 0.4.7 写在主 bot 系统提示里的小节标题：实测首启 19.8K 字的原生提示里有，被插件接管后的 41.9K 字提示里没有。
NATIVE_PROMPT_MARKERS = ("How your Bot team works",)
# 被插件接管后会被 tools.restrict 收走的原生工具（实测 bash / write / web_search 不在了）。
NATIVE_TOOLS = ("bash", "write", "web_search")
PLUGIN_TOOL_PREFIX = "orchestrator_"


def _plugin_message(ev):
    """插件投进会话的 user/message：来源标 dsh-superagent，或消息 id 带 dsh-superagent: 前缀（两种写法都算）。"""
    if ev.get("type") != "user/message":
        return False
    data = ev.get("data") or {}
    source = data.get("source") if isinstance(data.get("source"), dict) else {}
    return source.get("kind") == PLUGIN_SOURCE or str(data.get("id", "")).startswith(PLUGIN_ID_PREFIX)


def chief_view(sessions, main_ids):
    """主 bot 全部聊天段合起来的读数。

    requests：request/header 事件数（每问模型一次记一次）；plugin_ids：插件投进来的消息 id（去重）；
    latest：最新一次请求实际用的系统提示（同一步的 system/message）和工具清单。主 bot 身份未解析时都是空的。
    """
    requests = 0
    plugin_ids = set()
    latest = None
    for key, evs in sessions.items():
        if not _is_main_session(key, main_ids):
            continue
        prompts = {}
        for ev in evs:
            kind = ev.get("type")
            if kind == "system/message":
                content = ((ev.get("data") or {}).get("message") or {}).get("content") or []
                prompts[ev.get("time", 0)] = " ".join(c.get("text", "") for c in content if c.get("type") == "text")
            elif kind == "request/header":
                requests += 1
                at = ev.get("time", 0)
                earlier = [t for t in prompts if t <= at]
                tools = [t.get("name") for t in (((ev.get("data") or {}).get("header") or {}).get("tools") or []) if t.get("name")]
                if latest is None or at >= latest["time"]:
                    latest = {"time": at, "prompt": prompts[max(earlier)] if earlier else "", "tools": tools}
            elif _plugin_message(ev):
                plugin_ids.add(str((ev.get("data") or {}).get("id")))
    return {"requests": requests, "plugin_ids": sorted(plugin_ids), "latest": latest}


def judge_native(view):
    """主 bot 最新一次请求是不是原生的：系统提示是 DS-Bot 的（不是插件的 orchestrator 提示）、原生工具还在、没挂插件的工具。

    返回 ("ok" | "fail", 问题列表)；还没有请求时返回 ("pending", [...])。
    """
    latest = view["latest"]
    if latest is None:
        return "pending", ["no request yet"]
    problems = []
    prompt = latest["prompt"]
    if prompt.startswith(PLUGIN_PROMPT_HEAD):
        problems.append("plugin prompt replaced the native one")
    for marker in NATIVE_PROMPT_MARKERS:
        if marker not in prompt:
            problems.append("native prompt marker missing: " + marker)
    for name in NATIVE_TOOLS:
        if name not in latest["tools"]:
            problems.append("native tool missing: " + name)
    plugin_tools = [name for name in latest["tools"] if name.startswith(PLUGIN_TOOL_PREFIX)]
    if plugin_tools:
        problems.append("plugin tools on the main session: " + ",".join(plugin_tools))
    return ("ok", []) if not problems else ("fail", problems)


def judge_store(state_dir, main_ids):
    """插件自己的库（orchestrator.sqlite）里，主会话用户消息的记账结果。

    过的条件：主会话的消息记了 trigger；每条 trigger 恰好一个判定，且是 ignore / watchOnly；没有工单；没有排队等着投给
    主会话的卡片（effect 表为空）。读不到库按不过处理。
    """
    db = os.path.join(state_dir or "", "orchestrator.sqlite")
    if not state_dir or not os.path.exists(db):
        return {"state": "fail", "problems": ["plugin store not found: " + db], "triggers": 0, "tickets": 0, "effects": 0}
    import sqlite3
    con = sqlite3.connect("file:" + db + "?mode=ro", uri=True)
    try:
        prefixes = tuple("local:" + sid + ":" for sid in main_ids)
        triggers = [i for (i,) in con.execute("select id from trigger") if isinstance(i, str) and i.startswith(prefixes)]
        decided = {}
        for (value,) in con.execute("select value from decision"):
            try:
                decision = json.loads(value)
            except ValueError:
                continue
            if isinstance(decision, dict):
                for tid in decision.get("triggerIds") or []:
                    decided.setdefault(tid, []).append(decision)
        tickets = con.execute("select count(*) from ticket").fetchone()[0]
        effects = con.execute("select count(*) from effect").fetchone()[0]
    finally:
        con.close()
    problems = []
    for tid in triggers:
        decisions = decided.get(tid, [])
        if len(decisions) != 1:
            problems.append("trigger %s… has %d decisions" % (tid[:40], len(decisions)))
        for decision in decisions:
            codes = [r.get("code") for r in decision.get("reason") or [] if isinstance(r, dict) and r.get("triggerId") in (None, tid)]
            if decision.get("kind") != "ignore" or codes != ["watchOnly"]:
                problems.append("trigger %s… decided %s %s" % (tid[:40], decision.get("kind"), codes))
    if tickets:
        problems.append("%d ticket(s) opened" % tickets)
    if effects:
        problems.append("%d effect(s) queued for the main session" % effects)
    if not triggers:
        problems.append("no trigger recorded for the main session")
    return {"state": "ok" if not problems else "fail", "problems": problems, "triggers": len(triggers), "tickets": tickets, "effects": effects}


# ---- p10（2026-12-09，K-040 / AC-6）：接入 DS-Bot 时，插件不自建「兜底主会话」 ----
def fallback_residue(fresh, state_dir):
    """插件在 DS-Bot 里自己建的主会话留下的东西（K-040）。接入 DS-Bot 时应为空。

    两处：会话库 sessions/*/<orchestrator-…>/（插件兜底会话的目录，放在以它的工作区——插件状态目录——命名的分区下）；
    工作区登记 storages/workspace.json 里 path 指向插件状态目录的那条。DS-Bot 自己的会话叫 session-<uuid>，不会命中。
    返回相对 <fresh>/.ds-bot 的路径清单（去重排序）；空 = 干净。state_dir 为空时只查会话库。
    """
    base = os.path.join(fresh, ".ds-bot")
    found = [os.path.relpath(path, base) for path in sorted(glob.glob(os.path.join(base, "sessions", "*", "orchestrator-*")))]
    if state_dir:
        want = os.path.realpath(state_dir)

        def registered(node):
            if isinstance(node, dict):
                if isinstance(node.get("path"), str):
                    yield node["path"]
                for value in node.values():
                    yield from registered(value)
            elif isinstance(node, list):
                for value in node:
                    yield from registered(value)

        for path in registered(_read_json(os.path.join(base, "storages", "workspace.json"))):
            if os.path.realpath(path) == want:
                found.append("storages/workspace.json: workspace " + path)
    return sorted(set(found))

WORK_FINISHED = ("done", "failed", "stopped")


def work_status(fresh, ref):
    """K-081：读 DS-Bot 的协调库，看某一件委派（work_ref，worker 接的第一件是 W1）现在是什么状态。
    返回 (状态, None)；读不到时返回 (None, 原因)。只读打开（mode=ro）：引擎正开着这个库。"""
    db = os.path.join(fresh, ".ds-bot", "bot", "coordination.sqlite")
    if not os.path.isfile(db):
        return None, "no-coordination-db（{} 不存在）".format(db)
    con = None
    try:
        con = sqlite3.connect("file:{}?mode=ro".format(db), uri=True, timeout=5)   # 连接本身出错也算读不到（退出码 4），不是 traceback
        rows = con.execute("select status from works where work_ref = ?", (ref,)).fetchall()
    except sqlite3.Error as e:
        return None, "coordination-db-error（{}）".format(str(e).strip())
    finally:
        if con is not None:
            con.close()
    if not rows:
        return None, "no-such-work（协调库里没有 {} 这件委派）".format(ref)
    return rows[0][0], None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    fresh = os.environ.get("DSBOT_TRIAL", "/tmp/dsbot-trial") + "/home-fresh"
    if argv[:1] == ["--opening"]:
        # 剧本轮询用：退出码 0 = 主 bot 已开场，3 = 还没有（与「判据自身出错」的其它非零码区分）。
        opened = opening(fresh)
        print("opening={}".format("yes" if opened else "no"))
        return 0 if opened else 3
    # p10：Chief 会话原生 + 不回灌（fresh-boot.sh 的 A6 / A7）。退出码：0 过；3 还没到（轮询用）；4 / 5 不过。
    if argv[:1] == ["--chief-native"]:
        view = chief_view(*load_evidence(fresh))
        state, problems = judge_native(view)
        latest = view["latest"] or {}
        print("chief-native={} problems=[{}] requests={} prompt_chars={} tools={}".format(
            state, "; ".join(problems), view["requests"], len(latest.get("prompt", "")), len(latest.get("tools", []))))
        return {"ok": 0, "pending": 3}.get(state, 4)
    if argv[:1] == ["--wait-request"]:
        # 轮询用：主会话的请求数超过 N 才算 0（重启后发了新消息，等它真的问了一次模型）。
        need = int(argv[1]) if len(argv) > 1 and argv[1].isdigit() else 0
        view = chief_view(*load_evidence(fresh))
        print("requests={}".format(view["requests"]))
        return 0 if view["requests"] > need else 3
    if argv[:1] == ["--work-status"]:
        # K-081（fresh-boot.sh 的 A4.1，轮询用）：worker 接的第一件委派做完没有。
        # 退出码：0 做完了（done / failed / stopped）；3 还没有；4 读不到（库不在、没有这件委派）。
        ref = argv[1] if len(argv) > 1 else "W1"
        status, why = work_status(fresh, ref)
        print("{}={}".format(ref, status) if status is not None else "work-status=unknown reason={}".format(why))
        if status is None:
            return 4
        return 0 if status in WORK_FINISHED else 3
    if argv[:1] == ["--a4-trace"]:
        # K-019：A4-worker 不是 PASS 时打印逐会话诊断（见 a4_trace）。退出码恒 0——它只是说明，不是判据。
        for line in trace_lines(a4_trace(*load_evidence(fresh))):
            print(line)
        return 0
    if argv[:1] == ["--fallback-residue"]:
        # K-040（fresh-boot.sh 的 A9）：接入 DS-Bot 时插件没有自建主会话。退出码：0 干净；5 有残留（见 paths）。
        state_dir = os.environ.get("DSBOT_STATE", os.path.join(os.path.dirname(fresh.rstrip("/")), "sa-state-fresh"))
        found = fallback_residue(fresh, state_dir)
        print("fallback-residue={} paths=[{}]".format("ok" if not found else "fail", "; ".join(found[:6]) + (" …" if len(found) > 6 else "")))
        return 0 if not found else 5
    if argv[:1] == ["--no-echo"]:
        sessions, main_ids = load_evidence(fresh)
        view = chief_view(sessions, main_ids)
        store = judge_store(os.environ.get("DSBOT_STATE", os.path.join(os.path.dirname(fresh.rstrip("/")), "sa-state-fresh")), main_ids)
        problems = (["{} plugin message(s) delivered into the main session: {}".format(len(view["plugin_ids"]), " ".join(v[:40] for v in view["plugin_ids"][:3]))]
                    if view["plugin_ids"] else []) + store["problems"]
        print("no-echo={} plugin_messages={} triggers={} tickets={} effects={} problems=[{}]".format(
            "ok" if not problems else "fail", len(view["plugin_ids"]), store["triggers"], store["tickets"], store["effects"], "; ".join(problems)))
        return 0 if not problems else 5
    sessions, main_ids = load_evidence(fresh)
    v = judge_sessions(sessions, main_ids)
    # 一行、机器可读：fresh-boot.sh 用它区分「SKIP 可接受」与「A3 根本没被判定」。
    print("A3={} A3-reason={} A4-worker={} A4-chief={}".format(
        v["A3"], v["A3-reason"], "PASS" if v["A4-worker"] else "FAIL", "PASS" if v["A4-chief"] else "FAIL"))


if __name__ == "__main__":
    sys.exit(main())
