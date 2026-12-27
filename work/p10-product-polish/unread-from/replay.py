"""Mark private and group messages in a real Electron window, revisiting after restart."""

from pathlib import Path
import sys
from threading import Lock
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, row

dark = sys.argv[3:] == ["dark"]
ids = {}
action = "Mark as unread from here"

class Meter(h.Replay):
    active = 0
    finished = 0
    last = 0
    lock = Lock()

    def do_POST(self):
        with Meter.lock:
            Meter.active += 1
        try:
            super().do_POST()
            with Meter.lock:
                Meter.finished += 1
        finally:
            with Meter.lock:
                Meter.active -= 1
                Meter.last = monotonic()


def drain(p):
    # Wait for the loopback model to finish background work as well as the
    # displayed reply. Browser.close() during an SSE write must fail this check.
    for _ in range(250):
        with Meter.lock:
            if Meter.active == 0 and monotonic() - Meter.last > 4:
                assert Meter.finished == h.Replay.calls
                print(
                    "PASS all loopback responses finished before exit", Meter.finished
                )
                return
        p.wait_for_timeout(100)
    raise AssertionError("model still busy")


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
    h.choose(p, mode="Dark" if dark else "Light")
    marked(p, "Atlas")
    click(p, right(p, "Atlas", "Mark as Read"))
    marked(p, "Atlas", False)
    print("PASS read a background completion in place without opening Atlas")
    row(p, "Nova").click()
    for n in [1, 2]:
        send(p)
        expect(prompts(p)).to_have_count(n)
        p.wait_for_timeout(1800)
    a, b = anchor(prompts(p).first), anchor(prompts(p).last)
    assert a and b and a != b
    prompts(p).last.hover()
    click(p, prompts(p).last.get_by_label(action, exact=True))
    marked(p, "Nova")
    expect(prompts(p).last.get_by_label(action, exact=True)).to_have_count(0)
    h.shot(p, "held")
    expected = anchor(answers(p).last)
    assert expected and expected.startswith("event:")
    switch(p, "Atlas")
    marked(p, "Nova")
    switch(p, "Nova")
    divider(p, "Nova", expected)
    h.shot(p, "private")
    print("PASS equal outgoing texts at", a, b, "divider at first incoming after second", expected)
    send(p)
    expect(prompts(p)).to_have_count(3)
    expect(p.locator(".bt-new-sep")).to_have_count(0)
    p.wait_for_timeout(2200)
    mark_reply(p, "Nova", answers(p).last)
    panel = right(p, "Nova", "Mark as Read")
    h.shot(p, "clear")
    click(p, panel)
    marked(p, "Nova", False)
    click(p, right(p, "Nova", "Mark as Unread"))
    marked(p, "Nova")
    switch(p, "Atlas")
    switch(p, "Nova")
    marked(p, "Nova", False)
    expect(p.locator(".bt-new-sep")).to_have_count(0)
    print("PASS sending removed divider, explicit read and whole chat unread on active row")
    ids["direct"] = mark_reply(p, "Nova", answers(p).last)
    switch(p, "Launch")
    send(p)
    expect(answers(p).last).to_be_visible(timeout=15000)
    p.wait_for_timeout(3000)
    ids["group"] = mark_reply(p, "Launch", answers(p).last)
    assert ids["group"].startswith("line:")
    switch(p, "Atlas")
    marked(p, "Launch")
    marked(p, "Nova")
    h.shot(p, "both")
    drain(p)
    assert not cu.errors


def switch(p, name):
    click(p, row(p, name))
    expect(p.locator(".bt-pill").first).to_contain_text(name)
    p.wait_for_timeout(600)


def right(p, name, title):
    click(p, row(p, name), "right")
    item = p.locator(".bt-menu").get_by_text(title, exact=True)
    expect(item).to_be_visible()
    return item


def marked(p, name, on=True):
    dot = row(p, name).locator(".bt-unread")
    if on:
        expect(dot).to_be_visible(timeout=4500)
    else:
        expect(dot).to_have_count(0)


def mark_reply(p, name, item):
    msg = anchor(item)
    item.locator(".bt-bubble").last.hover()
    click(p, item.get_by_label("More message actions", exact=True).last)
    option = p.get_by_role("menu", name="Message actions").get_by_text(action, exact=True)
    expect(option).to_be_visible()
    if name == "Launch":
        h.shot(p, "menu")
    click(p, option)
    marked(p, name)
    return msg


def divider(p, name, msg):
    bar = p.locator(".bt-new-sep")
    expect(bar).to_have_count(1, timeout=6000)
    expect(bar).to_be_visible()
    after = bar.evaluate("""bar=>Array.from(document.querySelectorAll('[data-bt-message-id]'))
        .find(e=>bar.compareDocumentPosition(e)&Node.DOCUMENT_POSITION_FOLLOWING)?.dataset.btMessageId""")
    assert after == msg, (after, msg)
    marked(p, name, False)


def again(p, root):
    switch(p, "Launch")
    divider(p, "Launch", ids["group"])
    marked(p, "Nova")
    h.shot(p, "group")
    switch(p, "Nova")
    divider(p, "Nova", ids["direct"])
    h.shot(p, "restart")
    switch(p, "Launch")
    expect(p.locator(".bt-new-sep")).to_have_count(0)
    switch(p, "Nova")
    expect(p.locator(".bt-new-sep")).to_have_count(0)
    print("PASS restart group", ids["group"], "and private", ids["direct"], "exact anchors, one visit each")
    drain(p)
    assert not cu.errors


cu.Model = Meter
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
