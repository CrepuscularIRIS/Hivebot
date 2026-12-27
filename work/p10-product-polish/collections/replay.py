"""Drive DS-Bot collections in an isolated desktop. No external model or login."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, tab

dark = "dark" in sys.argv[3:]
title = "Prepare release"
label = "Delivery"
saved = "Release checklist"


def dialog(p):
    return p.locator(".hv-pages")


def press(p, name):
    button = dialog(p).get_by_role("button", name=name, exact=True)
    expect(button).to_be_visible(timeout=9000)
    button.click(trial=True)
    click(p, button)


def desk(p, label):
    tab(p, "Computer")
    click(p, p.locator(".hv-desk").get_by_text(label, exact=True))


def viewer(p):
    outer = dialog(p).locator(".hv-kit-frame")
    expect(outer).to_be_visible(timeout=12000)
    inner = outer.content_frame.locator("#preview")
    expect(inner).to_be_visible(timeout=10000)
    return inner.content_frame


def rows(p):
    return api(p, "reply-pages", op="collections", action="list")


def first(p, root):
    h.choose(p, mode="Dark" if dark else "Light")
    desk(p, "Collections")
    press(p, "New list")
    dialog(p).get_by_placeholder("List name").fill(label)
    h.shot(p, "create")
    press(p, "Create list")
    box = viewer(p)
    add = box.get_by_role("button", name="Add", exact=True)
    expect(add).to_be_visible(timeout=13000)
    click(p, add)
    form = box.locator(".rk-form")
    expect(form).to_be_visible()
    form.locator("input").first.fill(title)
    form.locator('input[type="date"]').fill(box.locator("body").evaluate("()=>new Date().toLocaleDateString('en-CA')"))
    form.locator("input").last.fill("Check screenshots")
    h.shot(p, "form")
    click(p, form.locator(".rk-form-end button"))
    expect(form).to_have_count(0)
    expect(box.get_by_text(title, exact=True)).to_be_visible()
    assert rows(p)[0]["size"] == 1
    h.shot(p, "table")
    print("PASS new list, real form saved a record and returned it to the table")
    search = box.get_by_placeholder("Search records")
    search.fill("missing")
    expect(box.get_by_text(title, exact=True)).to_have_count(0)
    search.fill("SCREENSHOTS")
    expect(box.get_by_text(title, exact=True)).to_be_visible()
    search.fill("")
    click(p, box.get_by_text("Board", exact=True))
    card = box.locator(".rk-board-card").filter(has_text=title)
    expect(card).to_be_visible()
    done = box.locator(".rk-board-column").filter(has_text="Done")
    box.locator("body").evaluate("""el=>{
      el.drag=[]
      for (const type of ['dragstart','dragenter','drop','dragend']) {
        el.addEventListener(type,e=>el.drag.push([type,e.isTrusted,e.target.className,
          e.dataTransfer.getData('text/plain').length]),true)
      }
    }""")
    click(p, card, drag_to=done.locator(".rk-board-head"))
    print("Board drag", box.locator("body").evaluate("el=>el.drag.slice(-9)"))
    print("Alerts", box.get_by_role("alert").all_inner_texts())
    expect(done).to_contain_text(title)
    h.shot(p, "board")
    print("PASS real drag from unassigned to Done")
    click(p, card)
    expect(form).to_be_visible()
    expect(form.locator("select")).to_have_value("done")
    form.locator("input").first.fill("Ready to ship")
    click(p, form.get_by_role("button", name="Save", exact=True))
    expect(box.locator(".rk-board-card")).to_contain_text("Ready to ship")
    if (h.APP / "resources/app/node_modules/ds-bot/src/host/collection-calendar.mjs").exists():
        press(p, "Calendar")
        expect(dialog(p).locator(".hv-event")).to_contain_text("Ready to ship")
        h.shot(p, "calendar")
        press(p, "Back to list")
        box = viewer(p)
        expect(box.get_by_text("List", exact=True)).to_be_visible(timeout=10000)
    else:
        click(p, box.get_by_text("Calendar", exact=True))
        expect(box.locator(".rk-cal-chip")).to_contain_text("Ready to ship")
        h.shot(p, "calendar")
    click(p, box.get_by_text("List", exact=True))
    expect(box.get_by_text("Ready to ship", exact=True)).to_be_visible()
    print("PASS search, board card edit, calendar date and compact list")
    press(p, "Pin")
    press(p, "Copy read-only page")
    expect(dialog(p)).to_contain_text("Copied")
    press(p, "Close")
    desk(p, "Pages")
    press(p, "New page")
    dialog(p).get_by_placeholder("Page title").fill(saved)
    field = dialog(p).get_by_placeholder("Page content")
    field.press("Control+v")
    assert 'useCollection("items")' in field.input_value()
    press(p, "Save page")
    expect(dialog(p)).to_contain_text("Allow this page")
    expect(dialog(p).locator("iframe")).to_have_count(0)
    h.shot(p, "consent")
    press(p, "Read only")
    box = viewer(p)
    expect(box.get_by_text("Ready to ship", exact=True)).to_be_visible(timeout=9000)
    expect(box.get_by_role("button", name="Add", exact=True)).to_have_count(0)
    h.shot(p, "reader")
    # A second desktop channel client updates the same record. The visible page
    # must update through follow, without re-opening it or reloading the frame.
    row = rows(p)[0]
    args = dict(pageId=row["id"], expected=row["version"], version=row["version"])
    session = api(p, "reply-pages", op="collection-view", **args)
    args.update(ticket=session["ticket"], source="items")
    try:
        read = api(p, "reply-pages", op="lists-read", **args)
        record = read["records"][0]
        assert record["values"]["status"] == "done"
        api(p, "reply-pages", op="lists-write", **args, change=dict(
            kind="update", recordId=record["id"], values={"notes": "Follow received"}))
        expect(box.get_by_text("Follow received", exact=True)).to_be_visible(timeout=8500)
        h.shot(p, "live")
        print("PASS second host client edit followed on the open read-only page")
    finally:
        api(p, "reply-pages", op="lists-close", **args)
    press(p, "Disconnect")
    expect(dialog(p).locator("iframe")).to_have_count(0)
    print("PASS clipboard template, grant before first read, no write button, immediate disconnect")
    press(p, "Close")
    assert not cu.errors


def again(p, root):
    tab(p, "Chats")
    pin = p.locator(".hv-page-pins button").filter(has_text=label)
    expect(pin).to_be_visible(timeout=9000)
    click(p, pin)
    box = viewer(p)
    expect(box.get_by_text("Ready to ship", exact=True)).to_be_visible(timeout=9000)
    h.shot(p, "restart")
    click(p, box.get_by_text("Ready to ship", exact=True))
    click(p, box.locator(".rk-delete"))
    undo = box.locator(".rk-undo button").first
    expect(undo).to_be_visible()
    assert rows(p)[0]["size"] == 0
    h.shot(p, "undo")
    click(p, undo)
    expect(box.get_by_text("Ready to ship", exact=True)).to_be_visible()
    assert rows(p)[0]["size"] == 1
    print("PASS restart, sidebar pin, record deletion and undo")
    press(p, "Rename")
    dialog(p).get_by_placeholder("List name").fill("Release days")
    press(p, "Save")
    press(p, "Archive")
    press(p, "Archive list")
    expect(pin).to_have_count(0)
    assert rows(p)[0]["archived"]
    press(p, "Archived")
    click(p, dialog(p).get_by_text("Release days", exact=True))
    press(p, "Restore list")
    click(p, dialog(p).get_by_text("Release days", exact=True))
    expect(viewer(p).get_by_text("Ready to ship", exact=True)).to_be_visible(timeout=9000)
    print("PASS rename, archive, pin removal, restore with contents")
    press(p, "Close")
    desk(p, "Pages")
    click(p, dialog(p).get_by_text(saved, exact=True))
    expect(dialog(p)).to_contain_text("Allow this page")
    expect(dialog(p).locator("iframe")).to_have_count(0)
    print("PASS no access retained after close and restart")
    assert not cu.errors


cu.Model = h.Replay
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
