"""Exercise the native desktop calendar on private displays, using real local time."""
from datetime import date, timedelta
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


def first(p, root):
    h.choose(p, mode="Dark" if dark else "Light")
    desk(p, "Calendar")
    dlg = dialog(p)
    expect(dlg.locator(".hv-month [data-day]")).to_have_count(42)
    key = dlg.locator("time[aria-current=date]").locator("..").get_attribute("data-day")
    today = date.fromisoformat(key)
    tomorrow = str(today + timedelta(days=1))
    end = str(today + timedelta(days=2))
    press(p, "Next")
    press(p, "Previous")
    press(p, "Today")
    press(p, "New entry")
    dlg.get_by_label("Title", exact=True).fill("Release window")
    dlg.get_by_label("Starts").fill(key + "T21:00")
    dlg.get_by_label("Ends").fill(key + "T20:00")
    press(p, "Create entry")
    expect(dlg.get_by_role("alert")).to_contain_text("End must not precede start")
    dlg.get_by_label("Ends").fill(end + "T00:00")
    dlg.get_by_label("Notes").fill("Verify before rollout")
    press(p, "Create entry")
    events = dlg.locator(".hv-month .hv-event")
    expect(events).to_have_count(2)
    assert events.evaluate_all("els=>els.map(el=>el.parentElement.dataset.day)") == [key, tomorrow]
    print("PASS six weeks, navigation, invalid time rejected, timed window covers two days with exclusive midnight")
    h.shot(p, "month")
    click(p, events.first)
    expect(dlg.locator(".hv-calendar-info")).to_contain_text("Verify before rollout")
    press(p, "Edit")
    click(p, dlg.get_by_label("All day"))
    dlg.get_by_label("Last day").fill(tomorrow)
    dlg.get_by_label("Title", exact=True).fill("Launch review")
    h.shot(p, "edit")
    press(p, "Save changes")
    expect(events).to_have_count(2)
    expect(events.first).to_contain_text("Launch review")
    press(p, "Agenda")
    agenda = dlg.locator(".hv-agenda .hv-event")
    expect(agenda).to_have_count(2)
    expect(agenda.first).to_contain_text("All day")
    h.shot(p, "agenda")
    press(p, "Next")
    expect(agenda).to_have_count(0)
    press(p, "Previous")
    expect(agenda).to_have_count(2)
    print("PASS all-day edit with inclusive last day, two-week agenda, seven-day navigation")
    assert not cu.errors


def again(p, root):
    desk(p, "Calendar")
    dlg = dialog(p)
    events = dlg.locator(".hv-month .hv-event")
    expect(events).to_have_count(2)
    click(p, events.first)
    expect(dlg.locator(".hv-calendar-info")).to_contain_text("Launch review")
    press(p, "Delete entry")
    press(p, "Cancel")
    press(p, "Delete entry")
    press(p, "Confirm delete")
    expect(dlg.locator(".hv-month")).to_be_visible()
    expect(events).to_have_count(0)
    assert rows(p)[0]["size"] == 0
    print("PASS restart, cancel then confirm deletion, original system list has zero active items")
    press(p, "Close")
    key = api(p, "reply-pages", op="collections", action="create", name="Reviews", date=True)["id"]
    args = dict(pageId=key, expected=1, version=1)
    session = api(p, "reply-pages", op="collection-view", **args)
    args.update(ticket=session["ticket"], source="items")
    day = p.evaluate("()=>new Date().toLocaleDateString('en-CA')")
    api(p, "reply-pages", op="lists-write", **args, change=dict(
        kind="create", values={"title": "Quality pass", "due": day}, clientNonce="seed-review"))
    api(p, "reply-pages", op="lists-close", **args)
    desk(p, "Collections")
    item = dlg.get_by_text("Reviews", exact=True)
    expect(item).to_be_visible()
    click(p, item)
    press(p, "Calendar")
    expect(events).to_have_count(1)
    click(p, events.first)
    press(p, "Set time")
    dlg.get_by_label("Starts").fill(day + "T13:30")
    dlg.get_by_label("Ends").fill(day + "T14:30")
    press(p, "Save changes")
    expect(dlg.locator(".hv-record p")).to_contain_text("30")
    h.shot(p, "scheduled")
    press(p, "Back to calendar")
    expect(events).to_have_count(1)
    press(p, "Close")
    desk(p, "Calendar")
    expect(events).to_have_count(1)
    click(p, events.first)
    expect(dlg.locator(".hv-record h3")).to_have_text("Quality pass")
    expect(dlg.get_by_role("button", name="Delete entry")).to_have_count(0)
    print("PASS list date fallback, open record from month, set time, global calendar returns to the source record")
    if "overflow" in sys.argv[3:]:
        press(p, "Close")
        session = api(p, "reply-pages", op="collection-view", pageId=key, expected=1, version=1)
        args.update(ticket=session["ticket"])
        for i in range(4):
            change = dict(kind="create", values={"title": f"Review {i}", "due": day}, clientNonce=f"review-{i}")
            api(p, "reply-pages", op="lists-write", **args, change=change)
        api(p, "reply-pages", op="lists-close", **args)
        desk(p, "Collections")
        expect(item).to_be_visible()
        click(p, item)
        press(p, "Calendar")
        expect(events).to_have_count(3)
        expect(dlg.get_by_text("+2", exact=True)).to_be_visible()
        h.shot(p, "overflow")
        press(p, "+2")
        expect(dlg.locator(".hv-agenda .hv-event")).to_have_count(5)
        click(p, dlg.locator(".hv-event").filter(has_text="Quality pass"))
        expect(dlg.locator(".hv-record h3")).to_have_text("Quality pass")
        print("PASS collection overload, 3 visible plus 2 more, all five accessible in agenda and open original")
    assert not cu.errors


cu.Model = h.Replay
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
