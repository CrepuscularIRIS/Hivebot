"""Drive the real Linux desktop with an isolated, deterministic model endpoint."""

import json
from pathlib import Path
import re
import sys
import time
from threading import Lock

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / x) for x in ("quiet-replay", "recovery")]
from guard import verify

verify()
from recover import api, crash, ready, driver, h, expect, engine

lock = Lock()
events = []
errors = []
pending = {}
count = int(sys.argv[3]) if len(sys.argv) > 3 else 20
assert 1 <= count <= 20
if not __debug__:
    raise SystemExit("Assertions required")
welcome = "我是 Chief，可以开始派工了。"


def decide(req):
    tools = {t["function"]["name"]: t["function"] for t in req.get("tools", [])}
    if not tools:
        return None, '{"changes":[]}'
    msgs = req["messages"]
    last = msgs[-1]
    content = str(last.get("content"))
    system = str(msgs[0]["content"])
    user = next(
        (
            str(x["content"])
            for x in reversed(msgs)
            if x["role"] == "user"
            and (
                "新建成员 Finch" in str(x["content"])
                or "请交付 Proof" in str(x["content"])
            )
        ),
        "",
    )
    name = re.search(r"新建成员 (Finch\d+) 和群聊", user)
    assign = re.search(r"请交付 (Proof\d+) 的核对结果", user)
    if not name and not assign:
        return None, welcome if "create_bot" in tools else "成员已就绪。"
    n = (name or assign)[1][-2:]
    worker, room, file = "Finch" + n, "Lab" + n, "Proof" + n + ".md"
    prev = pending.pop(last.get("tool_call_id"), None)
    if prev:
        assert prev[0] == n
    if name:
        assert "create_bot" in tools
        if not prev:
            return "create_bot", dict(
                name=worker, role="QA", instructions="Check release notes."
            )
        if prev[1] == "create_bot":
            assert "Created " + worker in content, content
            return "create_group", dict(name=room, members=[worker])
        assert prev[1] == "create_group" and 'Created group "' + room + '"' in content
        return None, room + " 已建好。"
    assert (
        "You are " + worker + ", a Bot" in system
        and 'Group chat "' + room + '"' in user
    )
    if not prev:
        return "write", dict(
            file_path=file, content="# Release " + n + "\n\n由 " + worker + " 核对。\n"
        )
    if prev[1] == "write":
        return "present", dict(files=[dict(path=file, description="核对记录 " + n)])
    assert prev[1] == "present" and "Presented " in content
    return None, "第 " + n + " 份已交付。"


class Model(h.Replay):
    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock:
            try:
                op, arg = decide(req)
                delta = {"role": "assistant"}
                if op:
                    assert op in [t["function"]["name"] for t in req["tools"]]
                    key = "call_" + str(time.time_ns())
                    n = re.search(r"\d\d", json.dumps(arg))[0]
                    assert (n, op) not in events
                    events.append((n, op))
                    pending[key] = (n, op)
                    delta["tool_calls"] = [
                        dict(
                            index=0,
                            id=key,
                            type="function",
                            function=dict(name=op, arguments=json.dumps(arg)),
                        )
                    ]
                else:
                    delta["content"] = arg
            except Exception as e:
                print("FAIL", repr(e))
                errors.append(e)
                op, delta = None, dict(role="assistant", content="Model fixture error")
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for item, reason in [(delta, None), ({}, "tool_calls" if op else "stop")]:
            chunk = dict(
                id="chatcmpl-soak",
                model="ui-replay",
                object="chat.completion.chunk",
                created=int(time.time()),
                choices=[dict(index=0, delta=item, finish_reason=reason)],
            )
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def send(p, text, answer):
    field = p.locator(".dsb-composer textarea")
    field.fill(text)
    field.press("Enter")
    expect(p.get_by_text(answer, exact=True).first).to_be_visible(timeout=17500)
    expect(p.locator(".bt-typing")).to_have_count(0, timeout=12000)
    assert not errors


rounds = {}
parts = []
started = time.monotonic()


def index(p, size):
    data = api(p, "state", since=0)
    bots = {b["name"]: b for b in data["bots"]}
    rooms = {r["name"]: r for r in data["rooms"]}
    assert len(bots) == len(data["bots"]) == size + 1
    assert len(rooms) == len(data["rooms"]) == size
    chief = bots["Chief"]
    assert chief.get("model") == h.MODEL
    assert chief.get("permission", "workspace-write") == "workspace-write"
    access = api(p, "session-controls", sessionId=chief["sessionId"])["permission"]
    assert access["current"] == access["defaultPreset"] == "workspace-write", access[
        "current"
    ]
    return chief, bots, rooms


def ledger(p, home, size):
    chief, bots, rooms = index(p, size)
    assert chief["sessionId"] == parts[-1]
    assert set(parts[:-1]) <= set(chief["parts"])
    folder = home / "workspace"
    assert Path(api(p, "folders")["team"]) == folder
    assert sorted(x.name for x in folder.rglob("Proof*.md")) == [
        f"Proof{i:02}.md" for i in range(1, size + 1)
    ]
    for i in range(1, size + 1):
        n = f"{i:02}"
        worker, group = bots["Finch" + n], rooms["Lab" + n]
        assert group["admin"] == group["createdBy"] == chief["id"]
        assert set(group["members"]) == {chief["id"], worker["id"]}
        assert set(group["memberSessions"]) == {worker["id"]}
        assert group["seq"] == 2
        data = (folder / ("Proof" + n + ".md")).read_bytes()
        assert data == f"# Release {n}\n\n由 Finch{n} 核对。\n".encode()
        record = (worker["id"], group["id"], group["memberSessions"][worker["id"]])
        assert record == rounds.setdefault(n, record)
    assert len({r[2] for r in rounds.values()}) == size
    assert events == [
        (f"{i:02}", op)
        for i in range(1, size + 1)
        for op in ("create_bot", "create_group", "write", "present")
    ]
    assert not pending and not errors, errors


def delivery(p, n):
    expect(p.locator(".bt-ububble")).to_have_count(1)
    expect(p.locator(".bt-ububble")).to_contain_text(
        "请交付 Proof" + n + " 的核对结果。"
    )
    answer = p.locator(".bt-group-msg")
    expect(answer).to_have_count(1)
    expect(answer).to_have_attribute("data-bot-id", rounds[n][0])
    expect(answer).to_contain_text("第 " + n + " 份已交付。")
    expect(p.locator(".dsb-deliverable-link")).to_have_count(1)
    expect(answer.locator(".dsb-deliverable-link")).to_have_text("Proof" + n + ".md")
    expect(answer.locator(".dsb-deliverable-desc")).to_have_text("核对记录 " + n)
    expect(p.locator(".bt-apv-bar")).to_have_count(0)


def select(p, name):
    if name == "Chief":
        p.get_by_role("button", name=re.compile("^Chief, Chief of Staff")).click()
        p.wait_for_timeout(380)
        return
    p.locator(".bt-row-title").filter(has_text=re.compile("^" + name + "$")).click()
    if name.startswith("Lab"):
        expect(p.locator(".dsb-composer textarea")).to_have_attribute(
            "placeholder", "Message " + name
        )
    p.wait_for_timeout(380)


def rotate(p, size):
    chief, _, _ = index(p, size)
    api(
        p,
        "new-part",
        botId=chief["id"],
        sessionId=chief["sessionId"],
        manual=True,
        clean=True,
    )
    p.wait_for_timeout(1100)
    now = index(p, size)[0]
    assert now["id"] == chief["id"] and now["sessionId"] not in parts
    parts.append(now["sessionId"])
    print("PASS Chief part", len(parts), "after", size, "deliveries")


def exercise(p, home):
    data = api(p, "state", since=0)
    assert h.MODEL in [m["ref"] for m in data["models"]]
    p.get_by_text("ui-replay", exact=True).first.click()
    expect(p.get_by_text(welcome, exact=True).first).to_be_visible(timeout=20000)
    expect(p.locator(".bt-typing")).to_have_count(0)
    h.shot(p, "chief")
    h.choose(p)
    parts.append(index(p, 0)[0]["sessionId"])
    print(
        "PASS model chosen in UI, Chief opened, empty team, permission=workspace-write"
    )
    for i in range(1, count + 1):
        start = time.monotonic()
        n = f"{i:02}"
        worker, room = "Finch" + n, "Lab" + n
        if i > 1:
            select(p, "Chief")
        if i in (max(2, count // 3 + 1), max(3, 2 * count // 3 + 1)):
            rotate(p, i - 1)
        send(
            p,
            f"新建成员 {worker} 和群聊 {room}，把这名成员加入群聊。",
            room + " 已建好。",
        )
        if i == 1:
            h.shot(p, "created")
        select(p, room)
        send(p, f"@{worker} 请交付 Proof{n} 的核对结果。", "第 " + n + " 份已交付。")
        ledger(p, home, i)
        delivery(p, n)
        proc = engine(home)
        print(
            f"PASS round={n} seconds={time.monotonic() - start:.2f} hostMiB={proc.memory_info().rss / 1048576:.1f} files={i} sessions={len(rounds)} tools={len(events)} one request, reply and card"
        )
        if i in (1, count):
            h.shot(p, "delivery-" + n)
        if i == max(1, count // 2):
            context, previous = p.context, p.evaluate("performance.timeOrigin")
            stop = crash(home)
            p = ready(context, previous)
            p.on("pageerror", lambda e: errors.append(e))
            assert engine(home).pid != proc.pid
            p.wait_for_timeout(900)
            select(p, room)
            delivery(p, n)
            ledger(p, home, i)
            h.shot(p, "returned")
            print(
                f"PASS Host replaced at round {i}, history verified in {time.monotonic() - stop:.2f}s"
            )


def restart(p, home):
    ledger(p, home, count)
    for n in rounds:
        select(p, "Lab" + n)
        delivery(p, n)
    ledger(p, home, count)
    assert len(parts) == min(count, 3)
    h.shot(p, "reopened")
    p.locator(".dsb-deliverable-link").click()
    expect(p.get_by_text(f"Release {count:02}", exact=True).first).to_be_visible()
    expect(
        p.get_by_text(f"由 Finch{count:02} 核对。", exact=True).first
    ).to_be_visible()
    h.shot(p, "document")
    ledger(p, home, count)
    print(
        f"PASS relaunch, checked all {count} rooms and documents, {len(parts) - 1} part changes, {len(events)} tool calls, no replay, {time.monotonic() - started:.2f}s"
    )


def launch(pw, home, run):
    def invoke(p):
        p.on("pageerror", lambda e: errors.append(e))
        # Listen at the browser level because the Host recovery step replaces the page.
        monitor = p.context.browser.new_browser_cdp_session()
        monitor.on("Target.targetCrashed", lambda info: print(
            "FAIL renderer crash", info.get("status"), "code", info.get("errorCode"),
            "deliveries", len(rounds), "events", len(events), flush=True))
        monitor.send("Target.setDiscoverTargets", {"discover": True})
        try:
            if run in (exercise, restart):
                run(p, home)
            else:
                run(p)
        except Exception:
            # Preserve the first exception even when the renderer disappeared.
            print("FAIL replay",run.__name__,"deliveries",len(rounds),"events",len(events),flush=True)
            try:
                if not p.is_closed():
                    print(p.locator("body").inner_text(timeout=1500)[-600:])
                    h.shot(p, "failure")
            except Exception as error:
                print("Failure snapshot unavailable:",type(error).__name__)
            raise

    try:
        driver(pw, home, invoke)
    except AssertionError as error:
        if str(error) == "No isolated Electron endpoint":
            # Emit a bounded startup diagnostic without posting session URLs or raw logs.
            logs = (home / "log").read_text(errors="replace")
            for reason in (
                "No usable sandbox",
                "SUID sandbox helper",
                "Failed to move to new namespace",
                "Operation not permitted",
                "error while loading shared libraries",
                "Missing X server",
                "Failed to initialize",
                "Trace/breakpoint trap",
            ):
                if reason in logs:
                    print("Electron startup:", reason)
        raise


stamp = json.loads((h.APP / "resources/app/hive-engine.json").read_text())
assert stamp["dsh"] == "0.3.0-rc.5" and stamp["pstack"]
assert not list(h.OUT.glob("*.png"))
print(
    "Node",
    stamp["node"],
    "Pstack",
    stamp["pstack"],
    "model=loopback fixture",
    "rounds",
    count,
)
# Reuse the empty-home setup, loopback provider config and isolated launcher.
h.desktop, h.exercise, h.restart, h.Replay = launch, exercise, restart, Model
h.main()
