"""Run foreground gestures in the same isolated Electron fixture as the inbox."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, row

ids = {}


def first(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    for name in ("Nova", "Atlas"):
        api(
            p,
            "create-bot",
            name=name,
            role="Design",
            instructions="Keep replies concise.",
            model=h.MODEL,
        )
        p.wait_for_timeout(1350)
    bots = api(p, "state", since=0)["bots"]
    ids.update({b["name"]: "bot:" + b["id"] for b in bots})
    api(
        p,
        "create-room",
        name="Launch",
        members=[b["id"] for b in bots],
        admin=lead,
        greet=False,
        workDir=str(root),
    )
    ids["Launch"] = "room:" + api(p, "state", since=0)["rooms"][0]["id"]
    h.choose(p)
    row(p,"Nova").click()
    for n in [1, 2]:
        send(p)
        expect(prompts(p)).to_have_count(n)
        p.wait_for_timeout(1800)
    question = prompts(p).last
    ids["question"] = anchor(question)
    assert ids["question"] != anchor(prompts(p).first)
    question.hover()
    click(p, question.get_by_label("Pin message", exact=True))
    count(p, 1)
    reply = answers(p).last
    ids["reply"] = anchor(reply)
    toggle(p, reply, "Pin message")
    count(p, 2)
    panel = show(p, 2)
    expect(panel.locator(".hv-pin-line").last).to_contain_text("The same question")
    h.shot(p, "list")
    jump(p, panel, 1, ids["question"])
    h.shot(p, "match")
    print("PASS two equal prompts, only the second highlighted; reply pinned from native menu")
    actions(p, reply)
    toggle(p, reply, "Unpin message")
    count(p, 1)
    toggle(p, reply, "Pin message")
    count(p, 2)
    show(p, 2)
    p.keyboard.press("Escape")
    expect(p.locator(".hv-pin-menu")).to_have_count(0)
    row(p, "Launch").click()
    expect(p.locator(".bt-pill").first).to_contain_text("Launch")
    expect(button(p)).to_have_count(0)
    send(p)
    expect(answers(p).last).to_be_visible(timeout=15000)
    p.wait_for_timeout(2500)
    ids["group"] = anchor(answers(p).last)
    assert ids["group"].startswith("line:")
    toggle(p, answers(p).last, "Pin message")
    count(p, 1)
    panel = show(p, 1)
    h.shot(p, "group")
    jump(p, panel, 0, ids["group"])
    question = prompts(p).last
    question.hover()
    click(p, question.get_by_label("Pin message", exact=True))
    count(p, 2)
    jump(p, show(p, 2), 0, anchor(question))
    question.hover()
    click(p, question.get_by_label("Unpin message", exact=True))
    count(p, 1)
    print("PASS group prompt by session event, original, unpin independently")
    print("PASS Escape, menu unpin/repin, room separation and reply jump by line number")
    assert not cu.errors


def anchor(loc):
    return loc.get_attribute("data-bt-message-id")


def prompts(p):
    return p.locator('[data-bt-message-role=prompt]').filter(has_text="The same question")


def answers(p):
    return p.locator('[data-bt-message-role=response][data-bt-message-id]')


def send(p):
    field = p.locator(".dsb-composer textarea")
    field.fill("The same question")
    field.press("Enter")
    p.wait_for_timeout(900)


def actions(p, reply):
    bubble = reply.locator(".bt-bubble").last
    text = bubble.inner_text().strip()
    field = p.locator(".dsb-composer textarea")
    bubble.hover()
    click(p, reply.get_by_label("More message actions", exact=True).last)
    click(p, p.get_by_role("menu", name="Message actions").get_by_text("Copy", exact=True))
    field.focus()
    field.press("Control+v")
    expect(field).to_have_value(text)
    field.fill("")
    bubble.hover()
    click(p, reply.get_by_label("Add reaction", exact=True).last)
    click(p, p.locator(".bt-react-strip button").first)
    expect(reply.locator(".bt-react")).to_have_count(1)
    count(p, 2)
    bubble.hover()
    click(p, reply.get_by_label("Reply", exact=True).last)
    expect(p.locator(".dsb-quote-pill")).to_have_attribute("title", text)
    h.shot(p, "actions")
    p.locator(".dsb-quote-x").click()
    expect(p.locator(".dsb-quote-pill")).to_have_count(0)
    click(p, reply.locator(".bt-react"))
    expect(reply.locator(".bt-react")).to_have_count(0)
    print("PASS Copy -> paste, add/remove reaction and Reply -> remove quote, pins unchanged")


def toggle(p, loc, label):
    loc.locator(".bt-bubble").last.hover()
    click(p, loc.get_by_label("More message actions", exact=True).last)
    panel = p.get_by_role("menu", name="Message actions")
    expect(panel.get_by_text("Copy", exact=True)).to_be_visible()
    expect(panel.get_by_text("Download", exact=True)).to_be_visible()
    if label == "Pin message":
        h.shot(p, "menu")
    click(p, panel.get_by_text(label, exact=True))


def button(p):
    return p.get_by_role("button", name="Pinned messages", exact=True)


def count(p, n):
    expect(button(p)).to_have_text(str(n), timeout=6000)


def show(p, n):
    click(p, button(p))
    panel = p.locator(".hv-pin-menu")
    expect(panel.locator(".hv-pin-line")).to_have_count(n)
    return panel


def jump(p, panel, index, message_id):
    click(p, panel.locator(".hv-pin-line").nth(index).locator("button").first)
    expect(panel).to_have_count(0)
    expect(p.locator(".bt-message-jump")).to_have_attribute("data-bt-message-id", message_id, timeout=3500)


def again(p, root):
    row(p, "Launch").click()
    count(p, 1)
    jump(p, show(p, 1), 0, ids["group"])
    row(p, "Nova").click()
    count(p, 2)
    jump(p, show(p, 2), 0, ids["reply"])
    print("PASS restart restored private and group pins and both jumped to the saved reply")
    for n in (2, 1):
        panel = show(p, n) if n == 2 else p.locator(".hv-pin-menu")
        click(p, panel.get_by_label("Unpin message", exact=True).first)
        expect(panel.locator(".hv-pin-line")).to_have_count(n - 1)
    expect(button(p)).to_have_count(0)
    prompts(p).last.hover()
    expect(prompts(p).last.get_by_label("Pin message", exact=True)).to_be_visible()
    row(p, "Launch").click()
    count(p, 1)
    print("PASS remove all from picker, prompt reset, other room intact")
    assert not cu.errors


cu.Model = h.Replay
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
