"""Drive the actual desktop. Only setup and a short timer seed bypass the UI."""

import json
from pathlib import Path
import sys
import time
import re
import subprocess
import os

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent-cu"))
import agent as cu
from agent import api, expect, h

ids = {}
target_home = None


def row(p, name):
    return p.locator(".bt-side .bt-row").filter(
        has=p.locator(".bt-row-title").filter(has_text=re.compile("^" + name + "$"))
    )


def click(p, target, button="left", drag_to=None):
    target.scroll_into_view_if_needed()
    p.wait_for_timeout(340)
    box = target.bounding_box()
    x, y = (
        str(round(box[axis] + box[dim] / 2))
        for axis, dim in (("x", "width"), ("y", "height"))
    )
    end = []
    if drag_to:
        dest = drag_to.bounding_box()
        end = [str(round(dest["x"] + dest["width"] / 2)), str(round(dest["y"] + 6))]
    home = target_home
    subprocess.run(
        [
            h.APP / "resources/primary-runtime/dependencies/node/bin/node",
            Path(__file__).with_name("action.mjs"),
            h.APP,
            home,
            button,
            x,
            y,
            *end,
        ],
        check=True,
        timeout=20,
        env={k: os.environ[k] for k in (
            "DISPLAY", "XAUTHORITY", "INNER", "NO_AT_BRIDGE", "GSETTINGS_BACKEND",
            "XDG_RUNTIME_DIR", "PULSE_SERVER", "DBUS_SESSION_BUS_ADDRESS",
        )}
        | {"HOME": str(home), "PATH": "/usr/bin:/bin"},
    )
    p.wait_for_timeout(410)


def menu(p, name, action):
    click(p, row(p, name).first, "right")
    panel = p.locator(".bt-menu").filter(has_text=re.compile("Mark as (?:Unread|Read)"))
    if action == "Snooze…" and name == "Nova":
        h.shot(p, "context")
    click(p, panel.get_by_text(action, exact=True).first)
    p.wait_for_timeout(470)


def tab(p, name):
    p.locator(".hv-tabs").get_by_text(name, exact=True).click()
    p.wait_for_timeout(550)


def records(root):
    return json.loads((root.parents[1] / "chat-shelf.json").read_text())


def collect(p, name):
    group = p.locator(".hv-collection").filter(has_text=name)
    group.locator(".bt-sec-head").click()
    p.wait_for_timeout(400)
    return group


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
    p.wait_for_timeout(800)
    menu(p, "Nova", "Pin")
    titles = p.locator(".bt-side .bt-row-title")
    expect(titles.nth(0)).to_have_text("Nova")
    h.shot(p, "pin")
    print("PASS pinned above recent chats, following Chief")
    menu(p, "Nova", "Snooze…")
    picker = p.locator(".hv-later")
    expect(picker.locator(".bt-row")).to_have_count(4)
    h.shot(p, "choices")
    p.keyboard.press("Escape")
    expect(picker).to_have_count(0)
    expect(row(p, "Nova")).to_be_visible()
    menu(p, "Nova", "Snooze…")
    start = int(time.time() * 1000)
    click(p, picker.get_by_text("3 hours", exact=True))
    expect(p.locator(".hv-collection")).to_have_count(1)
    p.wait_for_timeout(600)
    wake = records(root)[ids["Nova"]]
    assert start + 10800000 <= wake <= time.time() * 1000 + 10800000
    tab(p, "Activity")
    expect(row(p, "Nova")).to_have_count(0)
    tab(p, "Chats")
    snoozed = collect(p, "Snoozed")
    expect(snoozed).to_contain_text("Nova")
    row(p, "Nova").click()
    expect(row(p, "Nova")).to_be_visible()
    assert records(root)[ids["Nova"]] == wake
    print("PASS 3 hours from click, reading early kept the deadline, no activity leak")
    menu(p, "Launch", "Snooze…")
    picker.get_by_text("Tomorrow", exact=True).click()
    expect(snoozed).to_contain_text("Launch")
    menu(p, "Atlas", "Archive locally")
    archive = collect(p, "Local archive")
    expect(archive).to_contain_text("Atlas")
    h.shot(p, "shelves")
    assert records(root)[ids["Atlas"]] == "archive"
    print("PASS group snoozed, local archive persisted")
    p.locator(".bt-side .bt-tile").filter(has_text="Lead").click()
    p.locator(".bt-side-top").get_by_role("button", name="Search", exact=True).click()
    p.locator(".bt-palette input").fill("Nova")
    hit = p.locator(".bt-palette-row").filter(has_text="Nova").first
    expect(hit).to_be_visible()
    h.shot(p, "find-held")
    hit.click()
    expect(p.locator(".bt-pill").first).to_contain_text("Nova")
    assert records(root)[ids["Nova"]] == wake
    p.locator(".bt-side .bt-tile").filter(has_text="Lead").click()
    print("PASS searching a snoozed name opens the chat without clearing its wake time")
    p.wait_for_timeout(450)


def again(p, root):
    saved = records(root)
    assert len(saved) == 3
    folder = collect(p, "Snoozed")
    collect(p, "Local archive")
    h.shot(p, "reopened")
    for n in ("Nova", "Launch", "Atlas"):
        expect(row(p, n)).to_have_count(1)
        expect(row(p, n)).to_be_visible()
    # Test only our temporary profile. Never edit a real user's shelf.
    path = root.parents[1] / "chat-shelf.json"
    original = path.read_bytes()
    path.write_bytes(b"{")
    p.get_by_role("button", name="Restore Atlas", exact=True).click()
    alert = p.locator(".bt-side [role=alert]").filter(
        has_text="Chat list could not sync"
    )
    expect(alert).to_be_visible()
    assert path.read_bytes() == b"{"
    expect(p.locator(".hv-collection")).to_have_count(2)
    h.shot(p, "retry")
    path.write_bytes(original)
    alert.get_by_text("Retry", exact=True).click()
    expect(alert).to_have_count(0)
    expect(p.locator(".hv-collection")).to_have_count(2)
    folder = p.locator(".hv-collection").filter(has_text="Snoozed")
    archive = p.locator(".hv-collection").filter(has_text="Local archive")
    if archive.locator(".bt-sec-head").get_attribute("aria-expanded") == "false":
        collect(p, "Local archive")
    print(
        "PASS corrupt file did not get overwritten, last good list restored, Retry reloaded it"
    )
    p.get_by_role("button", name="Restore Atlas", exact=True).click()
    p.get_by_role("button", name="Unsnooze Launch", exact=True).click()
    expect(p.locator(".hv-collection")).to_have_count(1)
    expect(row(p, "Launch")).to_be_visible()
    expect(row(p, "Atlas")).to_be_visible()
    p.wait_for_timeout(500)
    assert records(root) == {ids["Nova"]: saved[ids["Nova"]]}
    print("PASS restart, restore archive and unsnooze group independently")
    p.locator(".bt-tile").first.click()
    firstVisible = p.locator(
        ".bt-side .bt-row[data-room-id],.bt-side .bt-row[data-bot-id]"
    ).first
    expect(firstVisible).to_be_visible()
    p.keyboard.press("Control+2")
    expect(firstVisible).to_have_attribute("aria-current", "page")
    assert firstVisible.locator(".bt-row-title").inner_text() != "Nova"
    print("PASS Ctrl+2 skips held chats and opens the first visible row after Chief")
    # Only the temporary HOME. Simulate an existing deadline close to expiry.
    early = int(time.time() * 1000) + 3100
    (root.parents[1] / "chat-shelf.json").write_text(json.dumps({ids["Nova"]: early}))
    p.evaluate("window.dispatchEvent(new Event('focus'))")
    p.wait_for_timeout(500)
    expect(folder).to_be_visible()
    chip = p.locator(".hv-woke")
    expect(chip).to_have_count(0)
    expect(chip).to_be_visible(timeout=5000)
    delay = int(time.time() * 1000) - early
    assert 0 <= delay < 1500
    expect(p.locator(".bt-side .bt-row-title").nth(0)).to_have_text("Nova")
    h.shot(p, "woke")
    row(p, "Nova").click()
    expect(chip).to_have_count(0)
    p.wait_for_timeout(400)
    assert records(root) == {}
    h.shot(p, "read")
    print(
        "PASS expired chat returned pinned, wake marker persisted until opened, observed ms after deadline",
        delay,
    )

    # Native conversation search should keep the current draft.
    p.locator(".bt-tile").first.click()
    draft = "待确认的发布计划"
    compose = p.locator(".dsb-composer textarea")
    compose.fill(draft)
    p.locator(".bt-side-top").get_by_role("button", name="Search", exact=True).click()
    p.locator(".bt-palette input").fill("侧栏布局")
    hit = p.locator(".bt-palette-row").filter(has_text="侧栏布局")
    expect(hit).to_have_count(1)
    h.shot(p, "found")
    click(p, hit)
    expect(p.locator(".bt-message-jump")).to_contain_text("侧栏布局")
    expect(row(p, "Nova")).to_have_attribute("aria-current", "page")
    h.shot(p, "jump")
    p.locator(".bt-tile").first.click()
    expect(compose).to_have_value(draft)
    print("PASS cross-chat Chinese search highlighted original turn, draft preserved")
    menu(p, "Nova", "Mark as Unread")
    expect(row(p, "Nova").locator(".bt-unread")).to_be_visible()
    tab(p, "Activity")
    expect(row(p, "Nova")).to_have_count(1)
    h.shot(p, "unread")
    row(p, "Nova").click()
    expect(row(p, "Nova")).to_have_count(0)
    tab(p, "Chats")
    expect(row(p, "Nova").locator(".bt-unread")).to_have_count(0)
    print("PASS marked unread, one activity row, open to clear")
    menu(p, "Launch", "Move to new section…")
    edit = p.get_by_label("Rename section", exact=True)
    edit.fill("交付")
    edit.press("Enter")
    folder = p.locator(".bt-sec").filter(has_text="交付")
    expect(folder).to_contain_text("Launch")
    h.shot(p, "section")
    folder.locator(".bt-sec-head").click()
    expect(row(p, "Launch")).not_to_be_visible()
    folder.locator(".bt-sec-head").click()
    expect(row(p, "Launch")).to_be_visible()
    print("PASS native section create, Chinese rename, collapse and expand")
    assert not cu.errors


def checked(fn):
    def run(p, root):
        global target_home
        target_home = root.parents[1]
        p.on("pageerror", lambda err: cu.errors.append(str(err)))
        try:
            fn(p, root)
        except Exception:
            h.shot(p, "failure")
            print(cu.errors, p.locator("body").inner_text()[-420:])
            raise

    return run


def waiting(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    p.wait_for_timeout(1000)
    api(
        p,
        "create-bot",
        name="River",
        role="Design",
        instructions="Be brief.",
        model=h.MODEL,
    )
    p.wait_for_timeout(1250)
    bot = next(
        b["id"] for b in api(p, "state", since=0)["bots"] if b["name"] == "River"
    )
    h.choose(p)
    p.locator(".hv-computer").click()
    p.get_by_label("Let Bots use the computer", exact=True).first.click()
    expect(p.locator(".hv-computer")).to_contain_text("Ready", timeout=12000)
    h.close(p)
    row(p, "River").click()
    field = p.locator(".dsb-composer textarea")
    field.fill(cu.PROMPTS["deny"])
    field.press("Enter")
    trigger = p.locator(".bt-side .bt-ib-trigger")
    expect(trigger.locator(".bt-ib-badge")).to_have_text("1", timeout=15000)
    menu(p, "River", "Snooze…")
    p.locator(".hv-later").get_by_text("1 hour", exact=True).click()
    expect(p.locator(".hv-collection")).to_have_count(1)
    p.locator(".bt-tile").click()
    tab(p, "Activity")
    expect(row(p, "River")).to_have_count(0)
    expect(trigger.locator(".bt-ib-badge")).to_have_text("1")
    shortcut = p.locator(".hv-activity").get_by_role(
        "button", name="Open inbox · 1", exact=True
    )
    expect(shortcut).to_be_visible()
    h.shot(p, "quiet")
    click(p, shortcut)
    inbox = p.locator(".bt-ib-page")
    expect(inbox).to_contain_text("Hive Desk")
    h.shot(p, "approval")
    click(p, inbox.get_by_role("button", name="Deny", exact=True))
    expect(trigger.locator(".bt-ib-badge")).to_have_count(0)
    for _ in range(120):
        if len(cu.RESULTS.get("deny", [])) >= 2:
            break
        p.wait_for_timeout(100)
    assert "did not allow" in cu.RESULTS["deny"][-1][1]
    assert not (h.OUT / "deny-window.png").exists()
    assert api(p, "state", since=0)["computer"]["bots"][bot]["apps"] == {}
    tab(p, "Chats")
    p.keyboard.press("Control+2")
    p.wait_for_timeout(800)
    expect(p.locator(".bt-row[data-bot-id]")).to_have_count(0)
    assert records(root)["bot:" + bot] > int(time.time() * 1000)
    print(
        "PASS snoozed while permission pending, no Activity row, native inbox 1 to 0, denial reached DSH and snooze persisted"
    )
    p.locator(".bt-tile").first.click()
    p.wait_for_timeout(550)


def after_denial(p, root):
    collect(p, "Snoozed")
    expect(row(p, "River")).to_be_visible()
    expect(p.locator(".bt-ib-badge")).to_have_count(0)
    p.get_by_role("button", name="Unsnooze River", exact=True).click()
    expect(p.locator(".hv-collection")).to_have_count(0)
    expect(row(p, "River")).to_be_visible()
    h.shot(p, "unsnooze")
    assert not cu.errors
    print("PASS no approval replay after restart, explicit unsnooze restored River")


if __name__ == "__main__":
    if sys.argv[3:] == ["approval"]:
        cu.exercise = checked(waiting)
        cu.restart = checked(after_denial)
    else:
        cu.Model = h.Replay
        cu.exercise = checked(first)
        cu.restart = checked(again)
    cu.main()
