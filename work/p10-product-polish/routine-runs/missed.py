"""Use wall time, never change the system clock. Check a daily task missed across an app upgrade."""
from datetime import datetime, timezone, timedelta
import io
from pathlib import Path
import runpy
import sys
import time

helpers = runpy.run_path(str(Path(__file__).resolve().parents[1] / "routines/replay.py"))
h, cu, api, schedules, expect, checked, desk, press, open_task, saved = (
    helpers[k] for k in ("h", "cu", "api", "schedules", "expect", "checked", "desk", "press", "open_task", "saved")
)
old = Path(sys.argv[4]).resolve()
new, desktop = h.APP, h.desktop
assert old != new and (old / "resources/app/hive-engine.json").exists()
state = {}


class Responder(h.Replay):
    calls_to_schedule = 0

    def do_POST(self):
        payload = self.rfile.read(int(self.headers["Content-Length"]))
        if b"reminders_json" in payload and b"OFFLINE-RUN" in payload:
            Responder.calls_to_schedule += 1
            h.REPLIES = ["CAUGHT UP"]
        else:
            h.REPLIES = ["Ready"]
        self.rfile = io.BytesIO(payload)
        super().do_POST()


def seed(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL)
    p.wait_for_timeout(1500)
    due = (datetime.now(timezone.utc)+timedelta(seconds=21)).replace(microsecond=0)
    task = api(p, "schedule-create", target=lead, title=saved, prompt="OFFLINE-RUN",
               when=dict(kind="daily", time=due.strftime("%H:%M:%S"), timeZone="UTC"))["tasks"][0]
    assert datetime.fromisoformat(task["scheduledAt"]) == due
    state.update(due=due, key=dict(id=task["id"], sessionId=task["sessionId"]))
    print("PASS old desktop created real daily timer, due", due.isoformat())


def record(p):
    page = api(p, "hive-routine", action="history", **state["key"])
    return page["records"]


def catchup(p, root):
    for _ in range(120):
        rows = record(p)
        if rows and rows[0].get("state") == "completed":
            break
        p.wait_for_timeout(250)
    assert len(rows) == 1 and rows[0]["state"] == "completed", rows
    entry = rows[0]
    assert datetime.fromisoformat(entry["scheduledAt"]) == state["due"]
    assert datetime.fromisoformat(entry["deliveredAt"]) > state["due"]
    assert "late" not in entry and Responder.calls_to_schedule == 1
    assert datetime.fromisoformat(schedules(p)["tasks"][0]["scheduledAt"]) == state["due"] + timedelta(days=1)
    state["receipt"] = entry["messageId"]
    desk(p, "Schedule")
    open_task(p)
    press(p, "Deliveries")
    expect(p.locator(".hv-run")).to_contain_text("Completed")
    h.shot(p, "recovered")
    press(p, "Show reply")
    expect(p.locator(".bt-message-jump")).to_contain_text("CAUGHT UP", timeout=4600)
    h.shot(p, "reply")
    print("PASS new desktop delivered once at", entry["deliveredAt"], "next occurrence tomorrow, reply highlighted")


def rollback(p):
    assert len(record(p)) == 1 and record(p)[0]["messageId"] == state["receipt"]
    api(p, "schedule-pause", **state["key"], active=False)
    print("PASS rollback can read the same receipt and pause the daily task")


def verify(p):
    rows = record(p)
    assert len(rows) == 1 and rows[0]["messageId"] == state["receipt"] and rows[0]["state"] == "completed"
    assert schedules(p)["tasks"][0]["status"] == "paused" and Responder.calls_to_schedule == 1
    print("PASS re-upgrade kept completion and pause, no repeat model request")


def switch(pw, home, run, **options):
    if not state:
        h.APP = old
        desktop(pw, home, run, **options)
        remaining = state["due"].timestamp() - time.time()
        assert 0 < remaining < 22 and Responder.calls_to_schedule == 0
        print("PASS old app exited before timer, seconds left", round(remaining, 1))
        time.sleep(remaining+3)
    else:
        for app, body in ((new, run), (old, rollback), (new, verify)):
            h.APP = app
            desktop(pw, home, body, **options)


h.desktop = switch
cu.Model = Responder
cu.exercise = checked(seed)
cu.restart = checked(catchup)
cu.main()
