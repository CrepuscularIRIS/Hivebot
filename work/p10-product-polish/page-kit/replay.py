"""Real Page Kit rendering inside an isolated DS-Bot desktop. Only model replies are scripted."""
import importlib.util
import json
from pathlib import Path
import time

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cards", here.parent / "chat-pages" / "replay.py")
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)
cu, h, expect, click = cards.cu, cards.h, cards.expect, cards.click
press, dialog, stage = cards.press, cards.dialog, cards.stage
original = cards.respond
cards.question = "Which day is the release?"
cards.title = "Delivery"
source = (here / "release.jsx").read_text()
note = "local-reader-437"
answer = "The release is Friday."


def respond(body):
    assert note not in json.dumps(body), "reader state reached the model"
    key = body["messages"][-1].get("tool_call_id")
    if key in cards.pending and cards.pending[key] == "quote":
        assert "Release report" in str(body["messages"][-1]["content"])
        cards.pending.pop(key)
        stage.append("quote")
        time.sleep(1.8)
        return None, answer
    op, data = original(body)
    if op == "edit":
        data["source"] = source
    return op, data


def viewer(p):
    outer = dialog(p).locator("iframe.hv-kit-frame")
    expect(outer).to_have_attribute("sandbox", "allow-scripts", timeout=11000)
    inner = outer.content_frame.locator("#preview")
    expect(inner).to_be_visible(timeout=10000)
    box = inner.content_frame
    expect(box.get_by_text("Release report", exact=True)).to_be_visible(timeout=12000)
    assert box.locator("body").evaluate("""() => {
        let blocked = false
        try { void window.top.document.title } catch { blocked = true }
        return blocked && self.origin === 'null' && !window.dsBotApp && !window.require &&
               !window.process && !window.opener
    }""")
    return box


def first(p, root):
    def failed(req):
        from urllib.parse import urlparse

        # No credentials, random tickets or private payloads in the replay log.
        path = urlparse(req.url).path
        print("Request ended", req.resource_type, path.split("/")[:3], req.failure)

    p.on("requestfailed", failed)
    p.on("console", lambda msg: print("Renderer console", msg.text[:130]) if msg.type == "error" else None)
    card = cards.setup(p, root)
    click(p, card)
    box = viewer(p)
    print("PASS opaque nested viewer, no access to parent document, Electron or Node")
    expect(box.get_by_text("43", exact=True)).to_be_visible()
    h.shot(p, "initial")
    click(p, box.get_by_text("Month", exact=True))
    expect(box.get_by_text("156", exact=True)).to_be_visible()
    inputs = box.locator("input")
    expect(inputs).to_have_count(2)
    inputs.first.fill(note)
    inputs.last.fill(cards.question)
    p.wait_for_timeout(1100)
    expect(dialog(p)).to_contain_text("Saved locally")
    h.shot(p, "form")
    btn = box.get_by_role("button", name="Ask about release", exact=True)
    # A synthetic click has no activation. It must not open the consent UI.
    p.wait_for_timeout(1300)
    btn.evaluate("(el)=>el.click()")
    expect(box.get_by_text("Not sent", exact=True)).to_be_visible()
    expect(dialog(p).locator(".hv-ask")).to_have_count(0)
    print("PASS no user gesture cannot initiate a question")
    click(p, btn)
    expect(dialog(p)).to_contain_text(cards.question)
    expect(dialog(p)).to_contain_text("The page will receive this reply.")
    h.shot(p, "consent")
    press(p, "Cancel")
    expect(box.get_by_text("Not sent", exact=True)).to_be_visible()
    assert "quote" not in stage
    print("PASS consent cancellation rejected the page promise without sending")
    click(p, btn)
    press(p, "Send to chat")
    expect(dialog(p)).to_contain_text("Waiting for the bot")
    h.shot(p, "working")
    expect(box.get_by_text(answer, exact=True)).to_be_visible(timeout=29000)
    h.shot(p, "answer")
    expect(inputs.first).to_have_value(note)
    press(p, "Close")
    cards.drain(p)
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=cards.question)).to_have_count(1)
    expect(p.locator("[data-bt-message-role=response]").filter(has_text=answer)).to_have_count(1)
    assert stage == ["create", "list", "read", "edit", "quote"]
    print("PASS dynamic askBot callback received one answer, reader note stayed off the model path")


def again(p, root):
    click(p, cards.row(p, cards.chat))
    click(p, p.locator(".hv-page-card"))
    box = viewer(p)
    expect(box.get_by_text("156", exact=True)).to_be_visible()
    expect(box.locator("input").first).to_have_value(note)
    expect(box.locator("input").last).to_have_value(cards.question)
    expect(box.get_by_text(answer, exact=True)).to_have_count(0)
    h.shot(p, "restart")
    print("PASS restart restored only usePageState fields, no replay of in-memory answer")
    copy = box.get_by_role("button", name="Copy date", exact=True)
    click(p, copy)
    expect(box.get_by_text("Copied date", exact=True)).to_be_visible()
    print("PASS explicit clipboard copy in isolated Xvfb only")
    press(p, "Close")
    field = p.locator(".dsb-composer textarea")
    field.fill("Keep my draft. ")
    click(p, p.locator(".hv-page-card"))
    box = viewer(p)
    draft = box.get_by_role("button", name="Draft reply", exact=True)
    click(p, draft)
    expect(dialog(p)).to_have_count(0)
    expect(p.locator(".dsb-quote-pill")).to_contain_text(cards.title)
    assert "Keep my draft." in field.input_value() and "Please review the release." in field.input_value()
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text="Please review the release.")).to_have_count(0)
    cards.drain(p)
    h.shot(p, "draft")
    print("PASS quoted page in original chat, existing draft preserved, no automatic send")


cards.respond = respond
cu.Model = cards.Model
cu.exercise = cards.checked(first)
cu.restart = cards.checked(again)
cu.main()
