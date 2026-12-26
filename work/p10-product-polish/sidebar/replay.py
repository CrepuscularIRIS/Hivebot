"""Real foreground CU in the nested desktop. Seed conversations using the DS-Bot API."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, menu, row

sections = {}


def titles(p):
    return p.locator(".bt-list .bt-row-title:visible")


def head(p, name):
    return p.locator("button.bt-sec-head").filter(has_text=name)


def verify_home(p):
    state = api(p, "state", since=0)
    for bot in state["bots"]:
        if bot["name"] in sections:
            assert bot["sectionId"] == sections[bot["name"]], bot["name"]


def shortcut(p, n, name):
    p.keyboard.press(f"Control+{n}")
    expect(row(p, name)).to_have_attribute("aria-current", "page")
    p.wait_for_timeout(350)


def first(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    for name in ("Nova", "Atlas", "River", "Recent"):
        api(p, "create-bot", name=name, role="Design", instructions="Be concise.", model=h.MODEL)
        p.wait_for_timeout(1200)
    ids = {b["name"]: b["id"] for b in api(p, "state", since=0)["bots"]}
    for section, names in [("Design", ["Nova", "River"]), ("Launch", ["Atlas"])]:
        s = api(p, "section-save", name=section, items=[ids[n] for n in names])
        for n in names:
            sections[n] = s["id"]
    h.choose(p)
    p.wait_for_timeout(850)
    menu(p, "Nova", "Pin")
    expect(titles(p)).to_have_text(["Nova", "River", "Atlas", "Recent"])
    h.shot(p, "first")
    menu(p, "Atlas", "Pin")
    order = titles(p).all_text_contents()
    assert set(order[:2]) == {"Nova", "Atlas"} and order[2:] == ["River", "Recent"], order
    a, b = order[:2]
    click(p, head(p, "Design"))
    expect(row(p, "River")).not_to_be_visible()
    expect(titles(p)).to_have_text([a, b, "Recent"])
    print("PASS global pins stay visible outside a collapsed section and an empty section", a, b)
    h.shot(p, "fold")
    click(p, row(p, b), drag_to=row(p, a))
    expect(titles(p)).to_have_text([b, a, "Recent"])
    verify_home(p)
    expect(p.locator(".bt-tile").first).to_have_attribute("aria-current", "page")
    h.shot(p, "drag")
    print("PASS native CU drag between pins from different sections", b, a)
    source, dest = row(p, a).bounding_box(), row(p, b).bounding_box()
    p.mouse.move(source["x"] + 35, source["y"] + 20)
    p.mouse.down()
    try:
        p.mouse.move(dest["x"] + 35, dest["y"] + 8, steps=10)
        expect(row(p, b)).to_have_attribute("data-drop-pos", "before")
        h.shot(p, "indicator")
        p.keyboard.press("Escape")
    finally:
        p.mouse.up()
    expect(p.locator(".bt-row[data-drop-pos], .bt-row[data-dragging]")).to_have_count(0)
    expect(titles(p)).to_have_text([b, a, "Recent"])
    print("PASS visible insertion line, Escape clears the drag without moving rows")
    row(p, b).press("Alt+ArrowDown")
    expect(titles(p)).to_have_text([a, b, "Recent"])
    row(p, b).press("Alt+ArrowUp")
    expect(titles(p)).to_have_text([b, a, "Recent"])
    verify_home(p)
    click(p, row(p, b), drag_to=head(p, "Launch" if b == "Nova" else "Design"))
    verify_home(p)
    expect(titles(p)).to_have_text([b, a, "Recent"])
    print("PASS Alt+Down, Alt+Up and no reassignment on pinned drop over a section")
    shortcut(p, 2, b)
    shortcut(p, 3, a)
    shortcut(p, 4, "Recent")
    h.shot(p, "number")
    again.order = [b, a, "Recent"]
    print("PASS Ctrl+2/3/4 matches displayed order and skips the folded row")
    assert not cu.errors


def again(p, root):
    expect(titles(p)).to_have_text(again.order)
    verify_home(p)
    h.shot(p, "restart")
    shortcut(p, 2, again.order[0])
    click(p, p.locator(".bt-tile").first)
    menu(p, "Nova", "Unpin")
    expect(titles(p)).to_have_text(["Atlas", "Recent"])
    shortcut(p, 3, "Recent")
    click(p, head(p, "Design"))
    design = p.locator(".bt-sec").filter(has_text="Design")
    expect(design.locator(".bt-row-title")).to_have_count(2)
    expect(design).to_contain_text("Nova")
    verify_home(p)
    h.shot(p, "unpin")
    print("PASS restart preserved order, fold, shortcut and both origins, unpin returned Nova to Design")
    click(p, row(p, "Recent"), drag_to=head(p, "Launch"))
    launch = p.locator(".bt-sec").filter(has_text="Launch")
    expect(launch).to_contain_text("Recent")
    click(p, row(p, "Recent"), drag_to=p.locator(".bt-sec-ungrouped").first)
    expect(p.locator(".bt-sec-ungrouped")).to_contain_text("Recent")
    verify_home(p)
    assert not cu.errors
    print("PASS unpinned drag into an empty section and back to Unassigned")


cu.Model = h.Replay
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
