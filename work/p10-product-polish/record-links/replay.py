"""Two API fixtures, then exercise real links in an isolated Electron desktop."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, tab

dark = "dark" in sys.argv[3:]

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


def seed(p, name, title):
    key = api(p, "reply-pages", op="collections", action="create", name=name, status=False)["id"]
    args = dict(pageId=key, expected=1, version=1)
    session = api(p, "reply-pages", op="collection-view", **args)
    args.update(ticket=session["ticket"], source="items")
    api(p, "reply-pages", op="lists-write", **args, change=dict(
        kind="create", values={"title": title}, clientNonce="entry-" + title))
    api(p, "reply-pages", op="lists-close", **args)


def launch(p):
    desk(p, "Collections")
    entry = dialog(p).get_by_text("Launch", exact=True)
    expect(entry).to_be_visible()
    click(p, entry)
    box = viewer(p)
    expect(box.get_by_text("Prepare", exact=True)).to_be_visible(timeout=10000)
    return box


def details(p, box):
    click(p, box.get_by_text("Prepare", exact=True))
    btn = box.locator(".rk-form").get_by_role("button", name="Record details", exact=True)
    expect(btn).to_be_enabled()
    click(p, btn)
    pane = dialog(p).locator(".hv-record")
    expect(pane.locator("h3")).to_have_text("Prepare")
    return pane


def first(p, root):
    h.choose(p, mode="Dark" if dark else "Light")
    seed(p, "Launch", "Prepare")
    seed(p, "People", "Robin")
    launch(p)
    press(p, "Linked lists")
    select = dialog(p).get_by_label("Target list")
    if "People" not in select.inner_text():
        click(p, select)
        click(p, p.get_by_text("People", exact=True).last)
    dialog(p).get_by_label("Field name").fill("Owner")
    h.shot(p, "field")
    press(p, "Add link field")
    box = viewer(p)
    item = box.get_by_text("Prepare", exact=True)
    expect(item).to_be_visible(timeout=9000)
    click(p, item)
    form = box.locator(".rk-form")
    form.locator(".rk-choices select").select_option(label="Robin", timeout=9000)
    expect(form.locator(".rk-chip")).to_have_text("Robin")
    expect(form.get_by_role("button", name="Record details")).to_be_disabled()
    h.shot(p, "choose")
    click(p, form.get_by_role("button", name="Save", exact=True))
    expect(form).to_have_count(0)
    print("PASS native list selector, Page Kit relation, details disabled with unsaved edits")
    pane = details(p, box)
    button = pane.locator(".hv-linked button")
    expect(button).to_contain_text("Robin")
    expect(button).to_contain_text("To People")
    expect(pane.locator("ol li span")).to_have_text(["Edited", "Created"])
    h.shot(p, "outgoing")
    click(p, button)
    expect(pane.locator("h3")).to_have_text("Robin")
    expect(button).to_contain_text("From Launch")
    expect(button).to_contain_text("Prepare")
    h.shot(p, "incoming")
    press(p, "Edit")
    pane.get_by_label("Title").fill("Robin 2")
    press(p, "Save changes")
    expect(pane.locator("h3")).to_have_text("Robin 2")
    press(p, "Delete record")
    expect(pane).to_contain_text("Delete this record?")
    press(p, "Cancel")
    press(p, "Back")
    expect(button).to_contain_text("Robin 2")
    press(p, "Back to list")
    expect(box.get_by_text("Robin 2", exact=True)).to_be_visible(timeout=9500)
    print("PASS outgoing, activity, incoming, edit target, cancel delete, back with updated title")
    assert not cu.errors


def again(p, root):
    box = launch(p)
    pane = details(p, box)
    expect(pane.locator(".hv-linked button")).to_contain_text("Robin 2")
    expect(pane.locator("ol li")).to_have_count(2)
    press(p, "Back to list")
    press(p, "Linked lists")
    press(p, "Remove")
    h.shot(p, "remove")
    press(p, "Remove links")
    pane = details(p, viewer(p))
    expect(pane.locator(".hv-linked button")).to_have_count(0)
    assert [row["size"] for row in rows(p)] == [1, 1]
    print("PASS restart preserves linked title and activity, confirmed unlink leaves both records")
    assert not cu.errors


cu.Model = h.Replay
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
