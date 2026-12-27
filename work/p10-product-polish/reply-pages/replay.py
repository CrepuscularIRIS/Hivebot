"""Use the installed DS-Bot renderer and host. Only the model and roster setup are fixtures."""

import http.client
import re
from urllib.parse import urlsplit
from pathlib import Path
import sys
from threading import Lock
from time import monotonic

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, row, tab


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


plot = """Weekly signups
```chart
{"spec":{"title":"Launch report","marks":[{"type":"barY","options":{"x":"day","y":"total"}}]},"data":[{"day":"Mon","total":18},{"day":"Tue","total":27},{"day":"Wed","total":43}]}
```
Next review on Friday."""
private = "Internal request 427"
group = "group" in sys.argv[3:]
dark = "dark" in sys.argv[3:]


def dialog(p):
    return p.locator(".hv-pages")


def button(p, title):
    return dialog(p).get_by_role("button", name=title, exact=True)


def press(p, title):
    target = button(p, title)
    expect(target).to_be_visible(timeout=7000)
    target.click(trial=True)
    p.wait_for_timeout(260)
    click(p, target)


def menu(p):
    reply = p.locator("[data-bt-message-role=response][data-bt-message-id]").last
    reply.locator(".bt-bubble").last.hover()
    click(p, reply.get_by_label("More message actions", exact=True).last)
    item = p.get_by_role("menu", name="Message actions").get_by_text(
        "Create private page", exact=True
    )
    expect(item).to_be_visible()
    h.shot(p, "menu")
    click(p, item)
    expect(dialog(p)).to_contain_text("Create a private page?")


def read_link(url, status):
    assert re.fullmatch(r"http://127\.0\.0\.1:\d+/p/[\w-]{43}", url)
    u = urlsplit(url)
    conn = http.client.HTTPConnection("127.0.0.1", u.port, timeout=4)
    try:
        conn.request("GET", u.path)
        res = conn.getresponse()
        assert res.status == status
        html = res.read().decode()
        assert res.getheader("Cache-Control") == "no-store"
        if status == 200:
            assert "Launch report" in html and "Friday" in html and "<meter" in html
        assert private not in html and "<script" not in html
    finally:
        conn.close()


def first(p, root):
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
    p.wait_for_timeout(1400)
    if group:
        bots = api(p, "state", since=0)["bots"]
        api(
            p,
            "create-room",
            name="Launch",
            members=[b["id"] for b in bots],
            admin=lead,
            greet=False,
            workDir=str(root),
        )
    h.choose(p, mode="Dark" if dark else "Light")
    row(p, "Launch" if group else "Nova").click()
    field = p.locator(".dsb-composer textarea")
    field.fill(private)
    field.press("Enter")
    expect(p.locator("[data-bt-message-role=response]").last).to_contain_text(
        "Friday", timeout=20000
    )
    drain(p)
    menu(p)
    h.shot(p, "confirm")
    press(p, "Cancel")
    expect(dialog(p)).to_have_count(0)
    assert api(p, "reply-pages", op="list") == []
    menu(p)
    press(p, "Create page")
    expect(dialog(p)).to_contain_text("Launch report")
    expect(dialog(p)).not_to_contain_text(private)
    expect(dialog(p).locator("meter")).to_have_count(3)
    expect(button(p, "Enable local link")).to_be_visible()
    h.shot(p, "private")
    print(
        "PASS",
        "group" if group else "private",
        "cancel, visible reply, private v1 with three bars, no prompt",
    )
    press(p, "Enable local link")
    link = dialog(p).locator("input[readonly]")
    expect(link).to_be_visible()
    first_url = link.input_value()
    read_link(first_url, 200)
    press(p, "Copy link")
    expect(button(p, "Copied")).to_be_visible()
    press(p, "Revoke link")
    read_link(first_url, 404)
    press(p, "Enable local link")
    second = link.input_value()
    assert second != first_url
    read_link(second, 200)
    read_link(first_url, 404)
    print(
        "PASS consent, local GET 200, copied, revoked 404, new link, old link remains 404"
    )
    press(p, "Done")
    press(p, "Pin")
    expect(button(p, "Unpin")).to_be_visible()
    press(p, "Edit")
    dialog(p).get_by_placeholder("Page title").fill("Launch notes")
    dialog(p).get_by_placeholder("Page content").fill("Revised Wednesday total: 49")
    p.keyboard.press("Escape")
    expect(dialog(p)).to_contain_text("Discard changes?")
    press(p, "Cancel")
    expect(dialog(p).get_by_placeholder("Page title")).to_have_value("Launch notes")
    press(p, "Save page")
    expect(dialog(p)).to_contain_text("Revised Wednesday")
    read_link(second, 404)
    h.shot(p, "edited")
    print("PASS pinned, draft guard, edit to v2 revoked live link")
    press(p, "Close")
    expect(p.locator(".hv-page-pins")).to_contain_text("Launch notes")
    drain(p)
    assert not cu.errors


def again(p, root):
    pin = p.locator(".hv-page-pins button").filter(has_text="Launch notes")
    expect(pin).to_be_visible(timeout=12000)
    click(p, pin)
    expect(dialog(p)).to_contain_text("Revised Wednesday")
    click(p, dialog(p).get_by_label("Version", exact=True))
    click(p, p.get_by_text("v1", exact=True).last)
    expect(dialog(p)).to_contain_text("Launch report")
    expect(dialog(p).locator("meter")).to_have_count(3)
    h.shot(p, "history")
    press(p, "Restore as new version")
    expect(dialog(p)).to_contain_text("v3")
    press(p, "Unpin")
    press(p, "Close")
    expect(p.locator(".hv-page-pins")).to_have_count(0)
    tab(p, "Computer")
    click(p, p.locator(".hv-desk").get_by_text("Pages", exact=True))
    search = dialog(p).get_by_placeholder("Find a page")
    search.fill("unrelated")
    expect(dialog(p)).to_contain_text("No matching pages")
    search.fill("report")
    expect(dialog(p).locator(".hv-page-entry")).to_have_count(1)
    h.shot(p, "list")
    click(p, dialog(p).locator(".hv-page-entry"))
    press(p, "Delete")
    press(p, "Cancel")
    expect(dialog(p)).to_contain_text("Launch report")
    saved = api(p, "reply-pages", op="list")
    assert len(saved) == 1 and saved[0]["version"] == 3
    v2 = api(p, "reply-pages", op="get", pageId=saved[0]["id"], version=2)
    assert v2["text"] == "Revised Wednesday total: 49"
    print(
        "PASS restart, sidebar pin, restore v1 as v3, retained v2, unpin, search and cancel delete"
    )
    press(p, "Delete")
    press(p, "Delete permanently")
    expect(dialog(p)).to_contain_text("Create a page or save a reply")
    assert api(p, "reply-pages", op="list") == []
    print("PASS confirmed removal, empty library")
    press(p, "New page")
    name = dialog(p).get_by_placeholder("Page title")
    name.fill("🎨" * 201)
    expect(dialog(p).get_by_role("alert")).to_be_visible()
    name.fill("🎨" * 200)
    expect(dialog(p).get_by_role("alert")).to_have_count(0)
    print("PASS 200 emoji code points accepted, 201 rejected")
    name.fill("交付 Roadmap")
    dialog(p).get_by_placeholder("Page content").fill("Two milestones.")
    press(p, "Save page")
    expect(dialog(p)).to_contain_text("Two milestones.")
    press(p, "Close")
    expect(dialog(p)).to_have_count(0)
    p.locator(".bt-side-top").get_by_role("button", name="Search", exact=True).click()
    p.locator(".bt-palette input").fill("交付")
    hit = p.locator(".bt-palette-row").filter(has_text="交付 Roadmap")
    expect(hit).to_have_count(1)
    h.shot(p, "palette")
    click(p, hit)
    expect(dialog(p)).to_contain_text("Two milestones.")
    press(p, "Share")
    expect(button(p, "Enable local link")).to_be_visible()
    press(p, "Done")
    press(p, "Delete")
    press(p, "Delete permanently")
    expect(dialog(p)).to_contain_text("Create a page or save a reply")
    print(
        "PASS created independent page, Chinese global title search, reopening and private status"
    )
    drain(p)
    assert not cu.errors


h.REPLIES[:] = ["Welcome.", "Welcome.", plot]
cu.Model = Meter
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
