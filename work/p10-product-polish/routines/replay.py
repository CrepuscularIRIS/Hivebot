"""DS-Bot task UI on a guarded private display and disposable profile."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, tab

def schedules(p):
    return api(p, "schedules")

def desk(p, label):
    tab(p, "Computer")
    click(p, p.locator(".hv-desk").get_by_text(label, exact=True))

dark = "dark" in sys.argv[3:]
name = "Daily review"
saved = "Report review"
prompt = "Return the phrase HIVE REVIEW OK."
answer = "HIVE REVIEW OK"
class Responder(h.Replay):
    delivered = 0

    def do_POST(self):
        import io
        payload = self.rfile.read(int(self.headers["Content-Length"]))
        scheduled = prompt.encode() in payload and b"reminder_prompt_json" in payload
        if scheduled:
            Responder.delivered += 1
        h.REPLIES = [answer if scheduled else "Local replay ready."]
        self.rfile = io.BytesIO(payload)
        super().do_POST()


def press(p, label):
    button = p.get_by_role("button", name=label, exact=True).first
    expect(button).to_be_visible(timeout=12000)
    button.click(trial=True)
    click(p, button)


def task(p):
    return next(t for t in schedules(p)["tasks"] if t["title"] == saved)


def open_task(p):
    link = p.locator(".bt-task-copy").filter(has_text=saved)
    expect(link).to_be_visible(timeout=12000)
    if link.get_attribute("aria-expanded") != "true":
        click(p, link)


def first(p, root):
    h.choose(p, mode="Dark" if dark else "Light")
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL)
    assert schedules(p)["available"]
    desk(p, "Schedule")
    press(p, "New task")
    form = p.locator(".bt-task-form")
    form.get_by_placeholder("Morning briefing").fill(name)
    form.locator("textarea").fill("Review draft.")
    form.get_by_label("Time zone", exact=True).fill("Asia/Shanghai")
    form.locator("input[type=time]").fill("09:00")
    h.shot(p, "new")
    press(p, "Create task")
    link = p.locator(".bt-task-copy").filter(has_text=name)
    expect(link).to_be_visible(timeout=10000)
    old = schedules(p)["tasks"][0]
    assert old["kind"] == "daily" and old["timeZone"] == "Asia/Shanghai"
    click(p, link)
    press(p, "Edit task")
    expect(form.get_by_placeholder("Morning briefing")).to_have_value(name)
    form.get_by_placeholder("Morning briefing").fill(saved)
    form.locator("textarea").fill(prompt)
    if dark:
        press(p, "Cron")
        form.get_by_label("Cron", exact=True).fill("15 11 * * 1-5")
    else:
        form.locator("input[type=time]").fill("10:45")
    form.get_by_label("Time zone", exact=True).fill("America/New_York")
    h.shot(p, "edit")
    press(p, "Save changes")
    expect(form).to_have_count(0, timeout=8000)
    current = task(p)
    assert current["id"] == old["id"] and current["prompt"] == prompt
    assert current["timeZone"] == "America/New_York"
    if dark:
        assert current["kind"] == "cron" and current["expression"] == "15 11 * * 1-5"
    else:
        assert current["time"].startswith("10:45")
    stale = dict(id=old["id"], sessionId=old["sessionId"], updatedAt=old["updatedAt"])
    try:
        api(p, "hive-routine", action="edit", **stale, title="Stale edit")
        raise AssertionError("outdated edit accepted")
    except ValueError:
        pass
    print("PASS native form creates daily task, edit preserves identity, zone, rule and prompt, stale edit rejected", current["kind"])
    open_task(p)
    press(p, "Deliveries")
    expect(p.locator(".hv-receipts")).to_contain_text("No saved deliveries")
    press(p, "Run now")
    expect(p.locator(".hv-routine-tools")).to_contain_text("This starts a real turn")
    press(p, "Cancel")
    press(p, "Run now")
    h.shot(p, "confirm")
    press(p, "Send now")
    expect(p.locator(".hv-receipts time")).to_have_count(1, timeout=18000)
    expect(p.locator(".hv-routine-tools")).to_contain_text("Delivered to chat")
    h.shot(p, "received")
    after = task(p)
    assert after["scheduledAt"] == current["scheduledAt"]
    print("PASS cancel, confirm, one DSH receipt, next scheduled time unchanged")
    for _ in range(100):
        if Responder.delivered:
            break
        p.wait_for_timeout(150)
    assert Responder.delivered == 1, Responder.delivered
    p.wait_for_timeout(1400)
    press(p, "Show reply")
    expect(p.locator(".bt-message-jump")).to_contain_text(answer, timeout=4300)
    expect(p.locator(".bt-settings-close")).to_have_count(0)
    expect(p.get_by_text(answer, exact=True)).to_have_count(1)
    h.shot(p, "reply")
    print("PASS scheduled prompt seen once, only matching model call returns marker, receipt highlights exactly that reply")
    desk(p, "Calendar")
    events = p.locator(".hv-month [data-source=routine]").filter(has_text=saved)
    expect(events.first).to_be_visible(timeout=10000)
    h.shot(p, "month")
    click(p, events.first)
    expect(p.locator(".hv-calendar-info")).to_contain_text("Planned time")
    press(p, "Manage tasks")
    expect(p.locator(".bt-task-title").filter(has_text=saved)).to_be_visible()
    press(p, "Pause task")
    expect(p.get_by_role("button", name="Resume task")).to_be_visible()
    assert task(p)["status"] == "paused"
    print("PASS projected dates -> owner schedules -> pause")
    assert not cu.errors


def again(p, root):
    assert task(p)["status"] == "paused"
    desk(p, "Calendar")
    expect(p.locator(".hv-month")).to_be_visible()
    expect(p.locator(".hv-month [data-source=routine]")).to_have_count(0)
    expect(p.locator(".hv-calendar [role=alert]")).to_have_count(0)
    click(p, p.locator(".hv-pages").get_by_role("button", name="Close", exact=True))
    desk(p, "Schedule")
    open_task(p)
    press(p, "Deliveries")
    expect(p.locator(".hv-receipts time")).to_have_count(1)
    h.shot(p, "restart")
    press(p, "Resume task")
    expect(p.get_by_role("button", name="Pause task")).to_be_visible()
    assert task(p)["status"] == "active"
    press(p, "Delete task")
    press(p, "Click again to delete")
    expect(p.locator(".bt-task-title")).to_have_count(0)
    assert not schedules(p)["tasks"]
    print("PASS restart preserves paused status and delivery, hidden on calendar, resume and confirmed deletion")
    assert not cu.errors

if __name__ == "__main__":
    cu.Model = Responder
    cu.exercise = checked(first)
    cu.restart = checked(again)
    cu.main()
