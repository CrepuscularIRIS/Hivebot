"""Check real DS-Bot cancellation, including uncooperative SSE producers."""

import json
from pathlib import Path
import sys
import time
from threading import Event

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent-cu"))
import agent as cu
from agent import api, expect, h

ROOM = "Release"
NAMES = ("Maple", "Cedar")
gates = {(case, n): Event() for case in ("ONE", "ALL") for n in NAMES}
begun = set()
ended = set()
fresh = []
cu.PROMPTS = {"cancel": "Check the desk before publishing."}


class Model(cu.Model):
    def chunk(self, data, reason=None):
        obj = {
            "id": "chatcmpl-stop",
            "model": "ui-replay",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "choices": [dict(index=0, delta=data, finish_reason=reason)],
        }
        self.wfile.write(("data: " + json.dumps(obj) + "\n\n").encode())

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        try:
            reason = self.answer(body)
            self.chunk({}, reason or "stop")
            self.wfile.write(b"data: [DONE]\n\n")
        except (BrokenPipeError, ConnectionResetError):
            print("stream disconnected")
        except Exception as e:
            cu.errors.append(e)
            print("fixture error", repr(e))
            raise

    def answer(self, body):
        if not body.get("tools"):
            return self.chunk(dict(role="assistant", content='{"changes":[]}'))
        messages = body["messages"]
        names = [n for n in NAMES if "You are " + n + ", a Bot" in str(messages[0])]
        if not names:
            return self.chunk(dict(role="assistant", content="OK"))
        (n,) = names
        msg = " ".join(str(m["content"]) for m in messages if m["role"] == "user")
        # Group prompts may contain earlier turns. Use the newest marker.
        tags = ["ONE", "ALL", "CHECK", "RETRY", "FRESH"]
        case = max(tags, key=lambda x: msg.rfind("RUN-" + x))
        if "RUN-" + case not in msg:
            return self.chunk(dict(role="assistant", content="OK"))
        if case == "FRESH":
            fresh.append(n)
            return self.chunk(dict(role="assistant", content="Verified " + n))
        if case in ("CHECK", "RETRY"):
            assert not any("data:image/" in str(m["content"]) for m in messages)
            step = (
                cu.decide(body)
                if messages[-1]["role"] == "tool"
                else (case.lower(), "list_windows", {})
            )
            if not step:
                assert case == "RETRY" and "did not allow" in cu.RESULTS["retry"][-1][1]
                return self.chunk(dict(role="assistant", content="Access declined"))
            assert n == NAMES[0]
            label, tool, args = step
            assert tool in ("list_windows", "get_window_state")
            assert cu.PREFIX + tool in [t["function"]["name"] for t in body["tools"]]
            key = "call_" + str(time.time_ns())
            cu.PENDING[key] = (label, tool, args)
            self.chunk(
                dict(
                    role="assistant",
                    tool_calls=[
                        dict(
                            index=0,
                            id=key,
                            type="function",
                            function=dict(
                                name=cu.PREFIX + tool, arguments=json.dumps(args)
                            ),
                        )
                    ],
                )
            )
            return "tool_calls"
        key = case, n
        assert key not in begun, "duplicate start"
        self.chunk(dict(role="assistant", content="Working " + case + " " + n + " "))
        begun.add(key)
        print(f"began {case} {n}")
        assert gates[key].wait(24), "stream timeout"
        content = (
            "Delivered Cedar" if key == ("ONE", "Cedar") else "STALE " + case + " " + n
        )
        try:
            self.chunk(dict(content=content))
            print("attempted " + content)
        finally:
            ended.add(key)


def until(p, test):
    for _ in range(150):
        if test():
            return
        p.wait_for_timeout(100)
    raise AssertionError("timeout")


def check(p, tag):
    body = p.locator("body")
    expect(body).not_to_contain_text("STALE")
    expect(p.locator(".bt-member-stop")).to_have_count(0)
    expect(p.locator(".bt-apv-bar")).to_have_count(0)
    expect(p.locator(".dsb-deliverable-link")).to_have_count(0)
    for txt in ("Delivered Cedar", "Verified Maple", "Verified Cedar"):
        expect(p.locator(".bt-group-msg").filter(has_text=txt)).to_have_count(1)
    assert sorted(fresh) == sorted(NAMES) and begun == ended == set(gates)
    assert not list(h.OUT.glob("*-window.png"))
    if tag == "continued":
        assert p.evaluate("window.staleOutput") is False
    state = api(p, "state", since=0)
    group = next(room for room in state["rooms"] if room["name"] == ROOM)
    ids = {bot["name"]: bot["id"] for bot in state["bots"] if bot["name"] in NAMES}
    assert len(ids) == 2 and set(group["memberSessions"]) == set(ids.values())
    for name, bot_id in ids.items():
        target = p.locator(f'.bt-group-msg[data-bot-id="{bot_id}"]')
        expect(target.filter(has_text="Verified " + name)).to_have_count(1)
    assert all(b["apps"] == {} for b in state["computer"]["bots"].values())
    assert [x[0] for x in cu.RESULTS["check"]] == ["list_windows"]
    assert [x[0] for x in cu.RESULTS["retry"]] == ["list_windows", "get_window_state"]
    assert [entry[:2] for entry in cu.PENDING.values()] == [
        ("check", "get_window_state")
    ]
    expect(p.locator(".bt-group-msg").filter(has_text="Access declined")).to_have_count(
        1
    )
    assert not cu.errors
    h.shot(p, tag)
    print(
        "PASS",
        tag,
        "no stale output, no outstanding approval, one survivor, two new replies",
    )


def exercise(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    p.wait_for_timeout(1150)
    for n in NAMES:
        api(
            p,
            "create-bot",
            name=n,
            role="Design",
            instructions="Be brief.",
            model=h.MODEL,
        )
        p.wait_for_timeout(1150)
    bots = api(p, "state", since=0)["bots"]
    api(
        p,
        "create-room",
        name=ROOM,
        members=[b["id"] for b in bots],
        admin=lead,
        greet=False,
        workDir=str(root),
    )
    h.choose(p)
    btn = p.locator(".hv-computer")
    btn.click()
    p.get_by_label("Let Bots use the computer", exact=True).first.click()
    expect(btn).to_contain_text("Ready", timeout=12000)
    h.close(p)
    p.locator(".bt-row-title").filter(has_text=ROOM).first.click()
    p.wait_for_timeout(700)
    entry = p.locator(".dsb-composer textarea")
    stop = p.locator(".bt-member-stop")
    if not p.locator(".bt-panel-view:visible").count():
        p.locator(".bt-pill[data-panel-opener]").filter(has_text=ROOM).first.click()
        p.wait_for_timeout(550)

    p.evaluate("""() => {
        window.staleOutput = false
        new MutationObserver(records => {
            for (const record of records) {
                if ([record.target, ...record.addedNodes].some(node => node.textContent?.includes('STALE')))
                    window.staleOutput = true
            }
        }).observe(document.body, {subtree:true, characterData:true, childList:true})
    }""")

    def send(case):
        s = (
            "@Maple @Cedar Please review the release plans RUN-"
            + case
            + " and reply here."
        )
        if case in ("CHECK", "RETRY"):
            s = "@Maple RUN-" + case + " " + cu.PROMPTS["cancel"]
        entry.fill(s)
        entry.press("Enter")

    try:
        for case in ("ONE", "ALL"):
            send(case)
            until(p, lambda: all((case, n) in begun for n in NAMES))
            expect(stop).to_have_count(2)
            p.wait_for_timeout(450)
            h.shot(p, "busy-" + case)
            if case == "ONE":
                p.get_by_role("button", name="Stop · Maple", exact=True).click()
                expect(stop).to_have_count(1)
                expect(stop).to_have_attribute("aria-label", "Stop · Cedar")
                h.shot(p, "survivor")
            else:
                p.get_by_role(
                    "button", name="Stop all work in this group", exact=True
                ).click()
                expect(stop).to_have_count(0)
            for n in NAMES:
                gates[case, n].set()
                until(p, lambda: (case, n) in ended)
            expect(
                p.locator(".bt-group-msg").filter(has_text="Delivered Cedar")
            ).to_have_count(1, timeout=10000)
            expect(stop).to_have_count(0)
            p.wait_for_timeout(700)
            expect(p.locator("body")).not_to_contain_text("STALE")
            h.shot(p, "after-" + case)
            print("PASS", case, "late chunk attempted after UI acknowledged stop")
        send("CHECK")
        bar = p.locator(".bt-apv-bar")
        expect(bar).to_be_visible(timeout=14000)
        bar.click()
        expect(p.locator(".bt-apv-panel")).to_contain_text("Hive Desk")
        h.shot(p, "pending")
        p.get_by_role("button", name="Stop · Maple", exact=True).click()
        expect(stop).to_have_count(0)
        expect(bar).to_have_count(0)
        p.wait_for_timeout(700)
        h.shot(p, "withdrawn")
        print("PASS stopped member during application permission")
        send("RETRY")
        expect(bar).to_be_visible(timeout=14000)
        if bar.get_attribute("aria-expanded") == "false":
            bar.click()
        panel = p.locator(".bt-apv-panel")
        expect(panel).to_contain_text("Hive Desk")
        h.shot(p, "retry")
        panel.get_by_role("button", name="Deny", exact=True).click()
        expect(
            p.locator(".bt-group-msg").filter(has_text="Access declined")
        ).to_have_count(1, timeout=12000)
        expect(stop).to_have_count(0)
        print(
            "PASS another request required fresh consent, denial reached the model without a window image"
        )
        send("FRESH")
        until(p, lambda: len(fresh) == 2)
        p.wait_for_timeout(950)
        assert not list(root.glob("Hive-*.md"))
        check(p, "continued")
    except Exception:
        print(p.locator("body").inner_text()[-740:])
        h.shot(p, "failure")
        raise
    finally:
        for gate in gates.values():
            gate.set()


def restart(p, root):
    p.locator(".bt-row-title").filter(has_text=ROOM).first.click()
    p.wait_for_timeout(1150)
    check(p, "restart")


cu.Model = Model
cu.exercise = exercise
cu.restart = restart
cu.main()
