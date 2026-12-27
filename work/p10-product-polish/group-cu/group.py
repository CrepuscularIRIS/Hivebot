"""Linux group handoff, using the isolated DS host and built-in DSH tools."""

import json
from pathlib import Path
import re
import sys
import time
from threading import Event

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent-cu"))
import agent as cu
from agent import api, expect, h

ROOM = "Launch lab"
WORKER = "小禾"
SIBLING = "小禾二号"
REQUEST = "在 Hive Desk 新建 Ship demo，导出 Markdown 并交到群里。"
cu.PROMPTS = {"create": REQUEST}
extra = {}
calls = []
PAIR = "Review lab"
BOTH = "两位各读自己的校验文件，再分别交付。"
codes = {WORKER: "Blue", SIBLING: "Green"}
pair_calls = []
joined = set()
both = Event()


def pair_response(body):
    # Identify the speaker from DS-Bot's model-facing role, not request order.
    who = [
        name
        for name in codes
        if "You are " + name + ", a Bot" in str(body["messages"][0])
    ]
    assert len(who) == 1, "Missing or ambiguous DS role"
    member = who[0]
    code = codes[member]
    path = code + "/brief.md"
    msg = body["messages"][-1]
    key = msg.get("tool_call_id")
    if key not in extra:
        assert member not in joined, "duplicate wake"
        joined.add(member)
        print("arrived", code)
        if len(joined) == 2:
            both.set()
        assert both.wait(12), "No concurrent second model call"
        if member == WORKER:
            time.sleep(1.9)
        return "read", dict(file_path=path), None
    tool, request = extra.pop(key)
    if tool == "read":
        assert request["file_path"] == path
        assert "Check " + code in str(msg["content"])
        return (
            "present",
            dict(files=[dict(path=path, description="Review · " + code)]),
            None,
        )
    assert tool == "present" and request["files"][0]["path"] == path
    assert "Presented " in str(msg["content"])
    print("presented", code)
    pair_calls.append(code)
    return "", {}, code + " 核对完成。"


def open_pair(p, root, bots, lead):
    folder = root.parent / "Review"
    folder.mkdir()
    for code in codes.values():
        (folder / code).mkdir()
        (folder / code / "brief.md").write_text(
            "# Check " + code + "\n\nOnly " + code + "\n"
        )
    api(
        p,
        "create-room",
        name=PAIR,
        members=[b["id"] for b in bots],
        admin=lead,
        greet=False,
        workDir=str(folder),
    )
    p.locator(".bt-row-title").filter(has_text=PAIR).first.click()
    p.wait_for_timeout(500)
    entry = p.locator(".dsb-composer textarea")
    entry.fill("@" + WORKER + " @" + SIBLING + " " + BOTH)
    entry.press("Enter")
    try:
        expect(p.locator(".dsb-deliverable-link")).to_have_count(2, timeout=24000)
    except Exception:
        print("pair", cu.errors, p.locator("body").inner_text()[-300:])
        h.shot(p, "pair-failed")
        raise
    pair_check(p, bots, "pair")


def pair_check(p, bots, name):
    group = next(r for r in api(p, "state", since=0)["rooms"] if r["name"] == PAIR)
    ids = {b["name"]: b["id"] for b in bots if b["name"] in codes}
    assert set(group["memberSessions"]) == set(ids.values())
    expect(p.locator(".dsb-deliverable-link")).to_have_count(2)
    for actor, code in codes.items():
        msg = p.locator('.bt-group-msg[data-bot-id="' + ids[actor] + '"]')
        expect(msg).to_have_count(1)
        expect(msg).to_contain_text(code + " 核对完成。")
        expect(msg.locator(".dsb-deliverable-desc")).to_have_text("Review · " + code)
        expect(msg.locator(".dsb-deliverable-link")).to_have_text("brief.md")
    h.shot(p, name)
    order = p.locator(".dsb-deliverable-desc").all_text_contents()
    print("pair visible order", order)
    assert pair_calls == ["Green", "Blue"] and order == [
        "Review · " + c for c in pair_calls
    ]
    for actor, code in codes.items():
        p.locator(
            '.bt-group-msg[data-bot-id="' + ids[actor] + '"] .dsb-deliverable-link'
        ).click()
        expect(p.get_by_text("Check " + code, exact=True).first).to_be_visible()
        h.shot(p, name + "-" + code)
        print("PASS", name, code, "distinct document displayed")


def decide(body):
    last = body["messages"][-1]
    names = [x["function"]["name"] for x in body.get("tools", [])]
    if not names:
        return "", {}, '{"changes":[]}'
    if any(
        BOTH in str(x["content"]) and 'Group chat "' + PAIR in str(x["content"])
        for x in body["messages"]
        if x["role"] == "user"
    ):
        return pair_response(body)
    if (
        cu.PREFIX + "list_windows" not in calls
        and "present" in names
        and "cua_driver_native__list_windows" in names
    ):
        assert "You are " + WORKER + ", a Bot" in str(body["messages"][0])
        assert any(
            'Group chat "' + ROOM in str(x.get("content"))
            and REQUEST in str(x.get("content"))
            for x in body["messages"]
        )
        assert {"glob", "read", "present"}.issubset(names)
        return cu.PREFIX + "list_windows", {}, None
    key = last.get("tool_call_id")
    if key in extra:
        name, target = extra.pop(key)
        text = str(last["content"])
        print("group tool result", name)
        if name == "glob":
            files = re.findall(r"Hive-[\w-]+\.md", text)
            assert len(files) == 1
            return "read", {"file_path": files[0]}, None
        if name == "read":
            assert "- [ ] Ship demo" in text
            return (
                "present",
                {
                    "files": [
                        {
                            "path": target["file_path"],
                            "description": "Ship demo · 交付清单",
                        }
                    ]
                },
                None,
            )
        assert name == "present" and "Presented " in text
        return "", {}, "已导出 Ship demo，请在群里查收。"
    step = cu.decide(body)
    if step:
        _, name, args = step
        return cu.PREFIX + name, args, None
    if (
        cu.RESULTS.get("create")
        and cu.RESULTS["create"][-1][0] == "hotkey"
        and last["role"] == "tool"
    ):
        time.sleep(0.45)
        return "glob", {"pattern": "Hive-*.md"}, None
    return "", {}, "[PASS]"


class GroupModel(cu.Model):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            name, args, content = decide(body)
        except Exception as exc:
            cu.errors.append(exc)
            print("error", exc)
            name, args, content = "", {}, "Check failed."
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        delta = {"role": "assistant"}
        if name:
            assert name in {x["function"]["name"] for x in body["tools"]}
            key = "call_" + str(time.time_ns())
            if name.startswith(cu.PREFIX):
                cu.PENDING[key] = ("create", name[len(cu.PREFIX) :], args)
            else:
                extra[key] = name, args
            calls.append(name)
            delta["tool_calls"] = [
                dict(
                    index=0,
                    id=key,
                    type="function",
                    function={"name": name, "arguments": json.dumps(args)},
                )
            ]
        else:
            delta["content"] = content
        for data, reason in [(delta, None), ({}, "tool_calls" if name else "stop")]:
            chunk = {
                "id": "chatcmpl-group",
                "model": "ui-replay",
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "choices": [{"index": 0, "delta": data, "finish_reason": reason}],
            }
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def motion(p):
    # Watch the compositor without replacing or slowing animations.
    tabs = p.locator(".hv-tabs")

    def measure(label, reduce):
        p.emulate_media(reduced_motion="reduce" if reduce else "no-preference")
        p.evaluate("""() => {
            window.groupGlide = null
            const start = performance.now()
            const watch = () => {
                const anim = document.getAnimations().find(a => a.animationName === 'hv-in')
                if (anim) {
                    const t = anim.effect.getTiming()
                    window.groupGlide = [t.duration, anim.effect.getKeyframes()[0].easing, t.easing]
                } else if (performance.now() - start < 1000) requestAnimationFrame(watch)
            }
            requestAnimationFrame(watch)
        }""")
        tab = tabs.get_by_text(label, exact=True)
        tab.click()
        expect(tab).to_have_attribute("aria-pressed", "true")
        p.wait_for_timeout(1120)
        return p.evaluate("window.groupGlide")

    active = measure("Activity", False)
    print("sidebar transition", active)
    assert active and active[0] > 0 and any("linear(" in value for value in active[1:])
    assert measure("Chats", True) is None
    p.emulate_media(reduced_motion="no-preference")
    print("PASS native glide, no list animation under reduced motion")


def exercise(p, root):
    def state():
        return api(p, "state", since=0)

    p.on("pageerror", lambda e: cu.errors.append(e))
    lead = state()["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    p.wait_for_timeout(1200)
    for name in (SIBLING, WORKER):
        api(
            p,
            "create-bot",
            name=name,
            role="Design",
            instructions="Keep replies concise.",
            model=h.MODEL,
        )
        p.wait_for_timeout(1150)
    bots = state()["bots"]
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
    motion(p)
    btn = p.locator(".hv-computer")
    btn.click()
    p.get_by_label("Let Bots use the computer", exact=True).first.click()
    expect(btn).to_contain_text("Ready", timeout=12000)
    p.locator(".bt-set-row").filter(has_text=WORKER).filter(
        has_not_text=SIBLING
    ).locator(".bt-level-pick").click()
    p.get_by_text("Foreground", exact=True).last.click()
    h.close(p)
    p.locator(".bt-row").filter(has_text=ROOM).click()
    p.wait_for_timeout(600)
    group = state()["rooms"][0]
    assert group["workDir"] == str(root)
    worker = next(b["id"] for b in bots if b["name"] == WORKER)
    assert not group.get("memberSessions")
    entry = p.locator(".dsb-composer textarea")
    open_pair(p, root, bots, lead)
    p.locator(".bt-row-title").filter(has_text=ROOM).first.click()
    p.wait_for_timeout(700)
    entry.fill("请@")
    cdp = p.context.new_cdp_session(p)
    cdp.send(
        "Input.imeSetComposition", dict(text="xiao", selectionStart=4, selectionEnd=4)
    )
    expect(entry).to_have_value("请@xiao")
    cdp.send("Input.insertText", dict(text="小"))
    cdp.detach()
    expect(entry).to_have_value("请@小")
    menu = p.locator(".dsb-cmenu-title")
    expect(menu).to_have_text([SIBLING, WORKER])
    h.shot(p, "mentions")
    assert len(calls) == 4
    entry.press("ArrowDown")
    entry.press("Tab")
    expect(entry).to_have_value("请@" + WORKER + " ")
    p.keyboard.insert_text(REQUEST)
    expect(entry).to_have_value("请@" + WORKER + " " + REQUEST)
    h.shot(p, "selected")
    entry.press("Enter")
    print("PASS composed Chinese in sentence, chose second member by keyboard")
    bar = p.locator(".bt-apv-bar")
    drawer = p.locator(".bt-member-cards .hv-room-access")
    visible = p.get_by_role("button", name="This time", exact=True)
    expect(drawer).to_be_visible(timeout=15000)
    expect(visible).to_have_count(1)
    h.shot(p, "drawer")
    bar.click()
    card = p.locator(".bt-apv-panel")
    expect(card).to_contain_text("Allow " + WORKER + " to use Hive Desk?")
    expect(drawer).to_be_hidden()
    expect(visible).to_have_count(1)
    bar.click()
    expect(drawer).to_be_visible()
    expect(visible).to_have_count(1)
    bar.click()
    expect(drawer).to_be_hidden()
    expect(visible).to_have_count(1)
    print("PASS one visible approval when expanding, collapsing and reopening header")
    h.shot(p, "consent")
    card.get_by_text("View live desktop", exact=True).click()
    p.locator(".hv-screen").wait_for()
    expect(p.locator(".hv-lamp")).to_have_text("View only")
    h.shot(p, "preview")
    assert not (h.OUT / "create-window.png").exists()
    p.locator(".hv-x").click()
    p.wait_for_timeout(550)
    if bar.get_attribute("aria-expanded") == "false":
        bar.click()
    card.get_by_text("This time", exact=True).click()
    print("PASS preview left approval pending, clicked This time")
    try:
        expect(p.locator(".dsb-deliverable-link")).to_have_count(1, timeout=30000)
    except Exception:
        print(p.locator("body").inner_text()[-380:])
        print(cu.errors)
        h.shot(p, "failed")
        raise
    verify(p, root, worker, "delivery")
    p.locator(".bt-row-title").filter(has_text=re.compile("^" + SIBLING + "$")).click()
    p.wait_for_timeout(800)
    expect(p.locator(".dsb-deliverable-link")).to_have_count(0)
    print("PASS no file in sibling chat")
    p.locator(".bt-row").filter(has_text=ROOM).first.click()
    p.wait_for_timeout(600)
    preview(p, "opened")


def verify(p, root, worker, shot):
    state = api(p, "state", since=0)
    group = next(r for r in state["rooms"] if r["name"] == ROOM)
    assert set(group["memberSessions"]) == {worker}
    assert group["preview"].startswith(WORKER + "：")
    assert all(b["apps"] == {} for b in state["computer"]["bots"].values())
    assert calls[4:] == [
        cu.PREFIX + x
        for x in (
            "list_windows",
            "get_window_state",
            "click",
            "type_text",
            "press_key",
            "hotkey",
        )
    ] + ["glob", "read", "present"]
    assert (
        calls.count("present") == 3 and not extra and not cu.PENDING and not cu.errors
    )
    tasks = json.loads((root / "board.json").read_text())["tasks"]
    files = list(root.glob("Hive-*.md"))
    assert len(tasks) == 1 and tasks[0]["title"] == "Ship demo" and len(files) == 1
    delivery = p.locator(".bt-group-msg").filter(has=p.locator(".dsb-deliverable-link"))
    expect(delivery).to_have_count(1)
    expect(delivery).to_have_attribute("data-bot-id", worker)
    expect(delivery.locator(".dsb-deliverable-link")).to_have_text(files[0].name)
    expect(delivery).to_contain_text("Ship demo · 交付清单")
    expect(p.locator(".bt-apv-bar")).to_have_count(0)
    h.shot(p, shot)
    print(
        "PASS",
        shot,
        "one member session, one card, owner verified, name matches disk, no persistent grant",
    )


def preview(p, name):
    p.locator(".dsb-deliverable-link").first.click()
    expect(p.get_by_text("待办", exact=True).first).to_be_visible()
    expect(p.get_by_text("Ship demo", exact=True).first).to_be_visible()
    h.shot(p, name)
    print("PASS opened Markdown", name)


def restart(p, root):
    p.on("pageerror", lambda e: cu.errors.append(e))
    p.locator(".bt-row").filter(has_text=ROOM).first.click()
    worker = next(
        b["id"] for b in api(p, "state", since=0)["bots"] if b["name"] == WORKER
    )
    expect(p.locator(".dsb-deliverable-link")).to_have_count(1, timeout=12000)
    verify(p, root, worker, "restart")
    preview(p, "reopened")
    p.locator(".bt-row-title").filter(has_text=PAIR).first.click()
    p.wait_for_timeout(500)
    pair_check(p, api(p, "state", since=0)["bots"], "pair-restart")
    assert len(calls) == 13 and not cu.errors and not cu.PENDING and not extra
    print("PASS 13 tool calls, no duplicate work on restart")


# Reuse the pinned isolated launcher and desktop sequence in this replay process.
cu.Model = GroupModel
cu.exercise = exercise
cu.restart = restart
cu.main()
