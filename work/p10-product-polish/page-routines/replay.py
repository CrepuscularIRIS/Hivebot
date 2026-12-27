"""Real DSH save_page, editor, sandbox, desktop confirmation and task delivery."""
from pathlib import Path
import importlib.util
import json
import sys

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("cards", here.parent / "chat-pages/replay.py")
cards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cards)
cu, h, expect, click = cards.cu, cards.h, cards.expect, cards.click
api, press, dialog = cards.api, cards.press, cards.dialog
original = cards.respond
cards.title = "Weekly handover"
title = "Prepare summary"
marker = "HIVE PLAN COMPLETE"
prompt = "Return exactly HIVE PLAN COMPLETE"
page = 'export default function App(){return <Page title="Weekly handover"><Text>Prepare a short status report.</Text></Page>}'
state = {"turns": 0}


def respond(body):
    if "reminder_prompt_json" in str(body.get("messages")) and prompt in str(body["messages"]):
        state["turns"] += 1
        return None, marker
    op, data = original(body)
    if op == "edit":
        data["source"] = page
    return op, data


def frame(p):
    outer = dialog(p).locator("iframe.hv-kit-frame")
    expect(outer).to_be_visible(timeout=13000)
    inner = outer.content_frame.locator("#preview").content_frame
    expect(inner.get_by_text("Prepare a short status report.")).to_be_visible(timeout=12000)
    return inner


def job_button(p):
    item = frame(p).get_by_role("button", name=title, exact=True)
    expect(item).to_be_enabled()
    return item


def history(p):
    return api(p, "hive-routine", action="history", **state["key"])["records"]


def received(request):
    if request.method != "POST" or not request.url.endswith("/api/bot"):
        return
    data = request.post_data_json
    args = data.get("payload", {})
    if data.get("endpoint") == "reply-pages" and args.get("op") == "routine-run":
        state["request"] = args


def first(p, root):
    p.on("request", received)
    card = cards.setup(p, root)
    bot = cards.ids["target"]["botId"]
    lead = next(b["id"] for b in api(p, "state", since=0)["bots"] if b["name"] == "Lead")
    def create(target, name):
        tasks = api(p, "schedule-create", title=name, prompt=prompt, target=target,
                    when=dict(kind="daily", time="01:18", timeZone="UTC"))["tasks"]
        return next(t for t in tasks if t["title"] == name)
    other = create(lead, "Hidden task")
    task = create(bot, title)
    state["key"] = dict(id=task["id"], sessionId=task["sessionId"])
    state["due"] = task["scheduledAt"]
    if "dark" in sys.argv[3:]:
        h.choose(p, mode="Dark")
        click(p, cards.row(p, cards.chat))
    click(p, card)
    frame(p)
    press(p, "Edit")
    add = dialog(p).get_by_label("Add task button", exact=True)
    expect(add).to_be_visible()
    click(p, add)
    choice = p.get_by_text(title, exact=True).last
    expect(choice).to_be_visible()
    expect(p.get_by_text("Hidden task", exact=True)).to_have_count(0)
    h.shot(p, "picker")
    click(p, choice)
    source = dialog(p).locator("textarea").input_value()
    assert task["id"] in source and prompt not in source and other["id"] not in source
    press(p, "Save page")
    btn = job_button(p)
    h.shot(p, "page")
    print("PASS native picker lists the same private bot only, inserts a real RunRoutineButton without prompt text")
    p.wait_for_timeout(1400)
    btn.evaluate("(el)=>el.click()")
    p.wait_for_timeout(400)
    expect(dialog(p).locator(".hv-page-run")).to_have_count(0)
    assert not history(p)
    print("PASS synthetic activation cannot open a review or run a task")
    click(p, btn)
    review = dialog(p).locator(".hv-page-run")
    expect(review).to_contain_text(prompt)
    expect(review).to_contain_text("Nova")
    h.shot(p, "confirm")
    press(p, "Cancel")
    assert not history(p)
    click(p, job_button(p))
    expect(review).to_contain_text(prompt)
    api(p, "hive-routine", action="edit", **state["key"], updatedAt=task["updatedAt"], title="Revised summary")
    press(p, "Run task")
    expect(review).to_contain_text("changed")
    assert not history(p) and state["turns"] == 0
    h.shot(p, "changed")
    print("PASS cancellation and stale confirmation send nothing")
    press(p, "Back to page")
    click(p, job_button(p))
    expect(review).to_contain_text("Revised summary")
    damaged = "damaged" in sys.argv[3:]
    retry = damaged or "lost" in sys.argv[3:]
    dropped = []
    def disconnect(route):
        data = route.request.post_data_json if route.request.method == "POST" else {}
        if not dropped and data.get("endpoint") == "reply-pages" and data["payload"].get("op") == "routine-run":
            result = route.fetch()
            assert result.json()["value"]["delivered"]
            dropped.append(data["payload"])
            if damaged:
                route.fulfill(status=200, content_type="application/json", body='{"ok":')
            else:
                route.abort("connectionclosed")
        else:
            route.continue_()
    if retry:
        p.route("**/api/bot", disconnect)
    press(p, "Run task")
    if retry:
        expect(review).to_contain_text("Try again", timeout=14000)
        assert len(dropped) == 1 and len(history(p)) == 1
        h.shot(p, "retry")
        p.unroute("**/api/bot", disconnect)
        press(p, "Try again")
    expect(review).to_contain_text("Delivered to Nova", timeout=17000)
    if retry:
        assert state["request"] == dropped[0]
        fault = "truncated JSON" if damaged else "connection loss"
        print("PASS", fault, "after DSH delivery, retry used identical nonce, revision and target")
    h.shot(p, "delivered")
    assert api(p, "reply-pages", **state["request"])["delivered"]
    press(p, "Open chat")
    expect(p.locator("[data-bt-message-role=response]").filter(has_text=marker)).to_be_visible(timeout=14000)
    cards.drain(p)
    assert state["turns"] == 1 and len(history(p)) == 1
    assert history(p)[0]["state"] == "completed"
    state["receipt"] = history(p)[0]["messageId"]
    h.shot(p, "reply")
    print("PASS preview uses current task name, one real DSH request, duplicate acknowledgement returns same delivery")
    assert not cu.errors


def again(p, root):
    assert api(p, "reply-pages", **state["request"])["delivered"]
    assert len(history(p)) == 1 and history(p)[0]["messageId"] == state["receipt"]
    task = next(t for t in api(p, "schedules")["tasks"] if t["id"] == state["key"]["id"])
    assert task["scheduledAt"] == state["due"]
    click(p, cards.row(p, cards.chat))
    expect(p.locator("[data-bt-message-role=response]").filter(has_text=marker)).to_have_count(1)
    click(p, p.locator(".hv-page-card"))
    job_button(p)
    h.shot(p, "restart")
    cards.drain(p)
    assert state["turns"] == 1
    print("PASS restart keeps the page, receipt and next schedule, same request cannot redeliver")


cards.respond = respond
cu.Model = cards.Model
cu.exercise = cards.checked(first)
cu.restart = cards.checked(again)
cu.main()
