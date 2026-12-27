"""Drive DSH's real save_page via loopback model responses and native desktop clicks."""

import json
import sys
import time
from pathlib import Path
from threading import Lock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, row

group = "group" in sys.argv[3:]
chat = "Launch" if group else "Nova"
title = "Launch metrics" if group else "Design brief"
prompt = "Please make the release dashboard."
question = "Read the quoted page and confirm the release day."
pending = {}
stage = []
ids = {}
guard = Lock()
active = 0
last_write = 0


def respond(body):
    names = {x["function"]["name"] for x in body.get("tools", [])}
    last = body["messages"][-1]
    if last["role"] == "tool" and last.get("tool_call_id") in pending:
        action = pending.pop(last["tool_call_id"])
        raw = last["content"]
        if not isinstance(raw, str):
            raw = "".join(x.get("text", "") for x in raw)
        assert len(raw) < 4000
        result = json.loads(raw)
        assert "error" not in result, result.get("error")
        stage.append(action)
        print("DSH save_page", action, "OK")
        if action == "create":
            assert result["version"] == 1 and not result["pinned"]
            ids["pageId"] = result["pageId"]
            return "list", {"list": True}
        if action == "list":
            assert [p["pageId"] for p in result["pages"]] == [ids["pageId"]]
            return "read", dict(pageId=ids["pageId"])
        if action == "read":
            assert result["source"] == "Release on Wednesday."
            return "edit", dict(
                pageId=ids["pageId"], version=1, source="Release on Friday. Total 43."
            )
        if action == "quote":
            assert result["source"] == "Release on Friday. Total 43."
            return None, "Confirmed from the page: Friday."
        assert action == "edit" and result["version"] == 2 and result["title"] == title
        return None, "Here is your dashboard. " + result["mention"]
    if not names:
        return None, '{"changes":[]}'
    if not pending and "quote" not in stage:
        for m in body["messages"]:
            if m["role"] == "user" and question in str(m["content"]):
                assert "page:" + ids["pageId"] in str(m["content"]), (
                    "Lost page reference"
                )
                return "quote", dict(pageId=ids["pageId"])
    if any(
        prompt in str(x["content"]) for x in body["messages"] if x["role"] == "user"
    ):
        assert "save_page" in names, sorted(s for s in names if "page" in s)
        if not stage and not pending:
            return "create", dict(title=title, source="Release on Wednesday.")
    return None, "Welcome." if not group or not stage else "[PASS]"


class Model(cu.Model):
    def do_POST(self):
        global active, last_write
        with guard:
            active += 1
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            try:
                op, data = respond(body)
            except Exception as exc:
                cu.errors.append(str(exc))
                print("Model error", repr(exc)[:165])
                op, data = None, "Replay failed."
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            delta = {"role": "assistant"}
            if op:
                key = "call_" + str(time.time_ns())
                pending[key] = op
                delta["tool_calls"] = [
                    dict(
                        index=0,
                        id=key,
                        type="function",
                        function=dict(name="save_page", arguments=json.dumps(data)),
                    )
                ]
            else:
                delta["content"] = data
            for item, reason in [(delta, None), ({}, "tool_calls" if op else "stop")]:
                chunk = dict(
                    id="chatcmpl-test",
                    model="ui-replay",
                    object="chat.completion.chunk",
                    created=int(time.time()),
                    choices=[dict(index=0, delta=item, finish_reason=reason)],
                )
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
        except Exception as exc:
            cu.errors.append(str(exc))
            raise
        finally:
            with guard:
                active -= 1
                last_write = time.monotonic()


def drain(p):
    for _ in range(250):
        with guard:
            if not active and time.monotonic() - last_write > 4:
                assert not pending and not cu.errors, cu.errors
                return
        p.wait_for_timeout(100)
    raise AssertionError("loopback busy")


def dialog(p):
    return p.locator(".hv-pages")


def press(p, name):
    target = dialog(p).get_by_role("button", name=name, exact=True)
    expect(target).to_be_visible()
    target.click(trial=True)
    p.wait_for_timeout(240)
    click(p, target)


def setup(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    api(
        p,
        "create-bot",
        name="Nova",
        role="Design",
        instructions="Keep replies concise.",
        model=h.MODEL,
    )
    p.wait_for_timeout(1450)
    bots = api(p, "state", since=0)["bots"]
    if group:
        api(
            p,
            "create-room",
            name=chat,
            members=[b["id"] for b in bots],
            admin=lead,
            greet=False,
            workDir=str(root),
        )
        ids["target"] = {"groupId": api(p, "state", since=0)["rooms"][0]["id"]}
    else:
        ids["target"] = {"botId": next(b["id"] for b in bots if b["name"] == "Nova")}
    api(
        p,
        "reply-pages",
        op="new",
        title="My private notes",
        text="Private page must never reach save_page.",
    )
    h.choose(p, mode="Dark" if group else "Light")
    row(p, chat).click()
    field = p.locator(".dsb-composer textarea")
    field.fill(prompt)
    field.press("Enter")
    card = p.locator(".hv-page-card")
    expect(card).to_have_count(1, timeout=32000)
    expect(card).to_contain_text(title)
    expect(card).to_contain_text("v2")
    assert stage == ["create", "list", "read", "edit"]
    drain(p)
    h.shot(p, "card")
    print("PASS DSH tool roundtrip and linked v2 card", chat)
    return card


def first(p, root):
    card = setup(p, root)
    click(p, card)
    expect(dialog(p)).to_contain_text("Release on Friday")
    press(p, "In chat")
    expect(
        p.locator(".hv-pin-trigger").get_by_label("Pinned", exact=True)
    ).to_be_visible()
    expect(p.locator(".hv-page-pins")).to_have_count(0)
    press(p, "In sidebar")
    expect(p.locator(".hv-page-pins")).to_contain_text(title)
    h.shot(p, "destinations")
    press(p, "Close")
    expect(dialog(p)).to_have_count(0)
    assert api(p, "reply-pages", op="chatPins", **ids["target"]) == [
        dict(id=ids["pageId"], title=title)
    ]
    click(p, p.locator(".hv-chat-pages"))
    expect(dialog(p).locator(".hv-page-entry")).to_have_count(1)
    expect(dialog(p)).not_to_contain_text("My private notes")
    h.shot(p, "filtered")
    press(p, "All pages")
    expect(dialog(p).locator(".hv-page-entry")).to_have_count(2)
    press(p, "Close")
    expect(dialog(p)).to_have_count(0)
    reply = p.locator("[data-bt-message-role=response]").filter(has=card).last
    reply.locator(".bt-bubble").last.hover()
    click(p, reply.get_by_label("More message actions", exact=True).last)
    click(
        p,
        p.get_by_role("menu", name="Message actions").get_by_text(
            "Pin message", exact=True
        ),
    )
    trigger = p.locator(".hv-pin-trigger").get_by_label("Pinned", exact=True)
    expect(trigger).to_have_text("2")
    click(p, trigger)
    lines = p.locator(".hv-pin-line")
    expect(lines).to_have_count(2)
    expect(lines.first).to_contain_text(title)
    expect(lines.last).not_to_contain_text("page:")
    expect(p.locator(".bt-side")).not_to_contain_text("page:")
    h.shot(p, "mixed")
    click(p, lines.first.get_by_role("button"))
    expect(dialog(p)).to_contain_text("Total 43")
    press(p, "Close")
    expect(dialog(p)).to_have_count(0)
    click(p, p.get_by_role("button", name="Reply about page", exact=True))
    pill = p.locator(".dsb-quote-pill")
    expect(pill).to_contain_text(title)
    expect(pill).not_to_contain_text("page:")
    expect(pill).to_have_attribute(
        "title", "[" + title + "](page:" + ids["pageId"] + ")"
    )
    field = p.locator(".dsb-composer textarea")
    field.fill(question)
    h.shot(p, "quote")
    field.press("Enter")
    expect(p.locator("[data-bt-message-role=response]").last).to_contain_text(
        "Confirmed from the page: Friday.", timeout=25000
    )
    expect(pill).to_have_count(0)
    expect(card).to_have_count(1)
    assert stage == ["create", "list", "read", "edit", "quote"]
    drain(p)
    print("PASS DS quote preview, stable page ID reached DSH, retrieved v2, one card")
    sent = p.locator(".dsb-uquote-text").last
    expect(sent).to_have_text(title)
    print("PASS sent quote also shows the title without the internal ID")
    h.shot(p, "answered")
    click(p, p.locator(".bt-side").get_by_text("Lead", exact=True).first)
    expect(p.locator(".hv-chat-pages,.hv-pin-trigger,.hv-page-card")).to_have_count(0)
    expect(p.locator(".hv-page-pins")).to_contain_text(title)
    print(
        "PASS dual destinations, scoped list, page before message, unrelated DM has no page in chat"
    )
    drain(p)


def again(p, root):
    pin = p.locator(".hv-page-pins button").filter(has_text=title)
    expect(pin).to_be_visible(timeout=12000)
    click(p, row(p, chat))
    expect(p.locator(".hv-page-card")).to_have_count(1)
    trigger = p.locator(".hv-pin-trigger").get_by_label("Pinned", exact=True)
    expect(trigger).to_have_text("2")
    click(p, pin)
    expect(dialog(p)).to_contain_text("Total 43")
    press(p, "In sidebar")
    expect(p.locator(".hv-page-pins")).to_have_count(0)
    expect(trigger).to_have_text("2")
    press(p, "In chat")
    expect(
        p.locator(".hv-pin-trigger").get_by_label("Pinned messages", exact=True)
    ).to_have_text("1")
    press(p, "Delete")
    press(p, "Delete permanently")
    expect(dialog(p)).to_contain_text("My private notes")
    press(p, "Close")
    expect(p.locator(".hv-page-card,.hv-chat-pages")).to_have_count(0)
    expect(
        p.locator(".hv-pin-trigger").get_by_label("Pinned messages", exact=True)
    ).to_have_text("1")
    assert not api(p, "reply-pages", op="chatPins", **ids["target"])
    print(
        "PASS restart, independent unpin, delete clears page card and keeps message pin and private page"
    )
    drain(p)


if __name__ == "__main__":
    cu.Model = Model
    cu.exercise = checked(first)
    cu.restart = checked(again)
    cu.main()
