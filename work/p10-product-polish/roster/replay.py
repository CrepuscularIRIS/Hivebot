"""Run foreground gestures in the same isolated Electron fixture as the inbox."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, menu, row

ids = {}
initial = []
ordered = []


def team(p):
    return api(p, "state", since=0)


def room(p):
    return next(r for r in team(p)["rooms"] if r["name"] == "Launch")


def titles(p):
    return p.locator(".bt-list .bt-row-title:visible")


def check_members(p, *names):
    group = room(p)
    assert group["members"] == [ids[name] for name in names]
    assert group["admin"] == ids["Lead"] and not group.get("permission")


def hover(p, name, reason):
    a = row(p, name).bounding_box()
    b = row(p, "Launch").bounding_box()
    p.mouse.move(a["x"] + 36, a["y"] + 12)
    p.mouse.down()
    try:
        p.mouse.move(b["x"] + 36, b["y"] + 20, steps=14)
        expect(row(p, "Launch")).to_have_attribute("data-group-drop", reason)
        h.shot(p, reason)
    finally:
        p.mouse.up()
    p.wait_for_timeout(460)


def first(p, root):
    lead = team(p)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    for name in ("Nova", "Atlas", "River", "Secret"):
        api(
            p,
            "create-bot",
            name=name,
            role="Design",
            instructions="Be concise.",
            model=h.MODEL,
        )
        p.wait_for_timeout(1200)
    ids.update({b["name"]: b["id"] for b in team(p)["bots"]})
    private = root.parents[1] / "private"
    private.mkdir(mode=0o700)
    api(p, "update-bot", id=ids["Secret"], private=True, workDir=str(private))
    api(
        p,
        "create-room",
        name="Launch",
        members=[lead, ids["Atlas"]],
        admin=lead,
        greet=False,
        workDir=str(root),
    )
    h.choose(p)
    p.wait_for_timeout(950)
    expect(titles(p)).to_have_count(5)
    initial.extend(titles(p).all_text_contents())
    a, b = [name for name in initial if name != "Launch"][:2]
    ordered.extend(initial)
    ordered.remove(b)
    ordered.insert(initial.index(a), b)
    click(p, row(p, b), drag_to=row(p, a))
    expect(titles(p)).to_have_text(ordered)
    expect(p.locator(".bt-tile").first).to_have_attribute("aria-current", "page")
    h.shot(p, "sorted")
    print("PASS manual drag without sections", initial, "->", ordered)
    row(p, b).press("Alt+ArrowDown")
    expect(titles(p)).to_have_text(initial)
    row(p, b).press("Alt+ArrowUp")
    expect(titles(p)).to_have_text(ordered)
    p.keyboard.press(f"Control+{ordered.index(b) + 2}")
    expect(row(p, b)).to_have_attribute("aria-current", "page")
    p.locator(".bt-tile").first.click()
    print("PASS ordinary Alt+Down / Up and Ctrl+number")
    modal = p.locator(".hv-join")
    hover(p, "Secret", "private")
    hover(p, "Atlas", "member")
    expect(modal).to_have_count(0)
    check_members(p, "Lead", "Atlas")
    print("PASS private and existing member drops refused")
    hover(p, "Nova", "join")
    expect(modal).to_contain_text("Nova")
    expect(modal).to_contain_text("Launch")
    expect(modal).to_contain_text(str(root))
    h.shot(p, "confirm")
    p.keyboard.press("Escape")
    expect(modal).to_have_count(0)
    check_members(p, "Lead", "Atlas")
    print("PASS group destination, folder and cancel")
    click(p, row(p, "Nova"), drag_to=row(p, "Launch"))
    expect(modal).to_be_visible()
    # A second client changes the membership between the gesture and confirmation.
    api(p, "update-room", id=room(p)["id"], add=[ids["River"]])
    add = modal.get_by_role("button", name="Add member", exact=True)
    p.wait_for_timeout(1350)
    if add.is_enabled():
        add.click()
    expect(modal.get_by_role("alert")).to_be_visible()
    expect(add).to_be_disabled()
    expect(modal.locator(".bt-tag")).to_have_text("3 / 10")
    h.shot(p, "conflict")
    check_members(p, "Lead", "Atlas", "River")
    click(p, modal.get_by_role("button", name="Cancel"))
    print("PASS stale membership could not overwrite concurrent addition")
    p.wait_for_timeout(1050)
    click(p, row(p, "Nova"), drag_to=row(p, "Launch"))
    expect(add).to_be_enabled()
    click(p, add)
    expect(modal).to_have_count(0)
    check_members(p, "Lead", "Atlas", "River", "Nova")
    expect(titles(p)).to_have_text(ordered)
    menu(p, "Launch", "Group settings")
    expect(p.get_by_text("Members · 4", exact=True)).to_be_visible()
    h.shot(p, "members")
    p.locator(".bt-gs-member").last.scroll_into_view_if_needed()
    expect(p.locator(".bt-gs-member .bt-row-title")).to_have_text(
        ["Lead", "Atlas", "River", "Nova"]
    )
    h.shot(p, "list")
    p.keyboard.press("Escape")
    print(
        "PASS real CU join, four members visible in native settings, no admin or permission change"
    )
    assert not cu.errors


def again(p, root):
    expect(titles(p)).to_have_text(ordered)
    check_members(p, "Lead", "Atlas", "River", "Nova")
    h.shot(p, "restart")
    print("PASS restart kept manual position and exact membership")
    click(p, row(p, "Nova"), "right")
    reset = p.locator(".bt-menu").get_by_text("Sort this list by activity", exact=True)
    expect(reset).to_be_visible()
    h.shot(p, "reset")
    click(p, reset)
    p.wait_for_timeout(750)
    snapshot = team(p)
    assert all("hiveOrder" not in item for item in snapshot["rooms"] + snapshot["bots"])
    expect(titles(p)).to_have_text(initial)
    h.shot(p, "activity")
    print(
        "PASS reset clears saved ranks and returns to activity order",
        titles(p).all_text_contents(),
    )
    assert not cu.errors

    api(p, "section-save", name="Designers", items=[ids["Atlas"], ids["Nova"]])
    group = p.locator(".bt-sec").filter(has_text="Designers")
    visible = group.locator(".bt-row-title")
    expect(visible).to_have_count(2)
    a, b = visible.all_text_contents()
    click(p, row(p, b), drag_to=row(p, a))
    expect(visible).to_have_text([b, a])
    outside = [
        item for item in team(p)["bots"] if item["name"] not in ("Atlas", "Nova")
    ]
    assert all("hiveOrder" not in item for item in outside + [room(p)])
    h.shot(p, "section")
    print("PASS named section reorders without ranking unrelated rows")
    assert not cu.errors


boundary = ["Lead"] + ["Bot" + str(n) for n in range(1, 9)]


def limit(p, root):
    lead = team(p)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    for name in boundary[1:] + ["Scout", "Guest"]:
        api(
            p,
            "create-bot",
            name=name,
            role="Review",
            instructions="Be concise.",
            model=h.MODEL,
        )
        p.wait_for_timeout(730)
    ids.update({bot["name"]: bot["id"] for bot in team(p)["bots"]})
    api(
        p,
        "create-room",
        name="Launch",
        members=[ids[n] for n in boundary],
        admin=lead,
        greet=False,
    )
    h.choose(p)
    p.wait_for_timeout(1050)
    check_members(p, *boundary)
    menu(p, "Scout", "Pin")
    click(p, row(p, "Scout"), drag_to=row(p, "Launch"))
    modal = p.locator(".hv-join")
    expect(modal.locator(".bt-tag")).to_have_text("9 / 10")
    h.shot(p, "ninth")
    click(p, modal.get_by_role("button", name="Add member"))
    expect(modal).to_have_count(0)
    check_members(p, *boundary, "Scout")
    assert next(b for b in team(p)["bots"] if b["name"] == "Scout")["pinned"]
    print("PASS pinned Scout joined as tenth member, retained pin")
    hover(p, "Guest", "full")
    expect(modal).to_have_count(0)
    check_members(p, *boundary, "Scout")
    print("PASS eleventh member refused at drag limit")
    menu(p, "Launch", "Group settings")
    group = p.locator(".bt-gs-member")
    expect(group).to_have_count(10)
    remove = p.get_by_role("button", name="Remove Scout from the group", exact=True)
    remove.scroll_into_view_if_needed()
    h.shot(p, "ten")
    click(p, remove)
    expect(group).to_have_count(9)
    check_members(p, *boundary)
    h.shot(p, "removed")
    p.keyboard.press("Escape")
    print("PASS removed the new member in native group settings")
    assert not cu.errors


def limit_restart(p, root):
    check_members(p, *boundary)
    expect(titles(p).first).to_have_text("Scout")
    assert next(b for b in team(p)["bots"] if b["name"] == "Scout")["pinned"]
    print("PASS restart retained exactly nine members and Scout remained pinned")
    assert not cu.errors


cu.Model = h.Replay
capacity = sys.argv[3:] == ["capacity"]
cu.exercise = checked(limit if capacity else first)
cu.restart = checked(limit_restart if capacity else again)
cu.main()
