"""Switch real Electron builds over the same temporary HOME and wait for a DSH timer."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys
import runpy

helpers = runpy.run_path(str(Path(__file__).with_name("replay.py")))
h, cu, api, schedules, Responder, prompt, answer, expect, checked, desk, click = (
    helpers[key] for key in ("h", "cu", "api", "schedules", "Responder", "prompt", "answer", "expect", "checked", "desk", "click")
)

old = Path(sys.argv[4]).resolve()
new = h.APP
desktop = h.desktop
state = {}


def legacy(p, root):
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL)
    task = api(p, "schedule-create", title="Before", target=lead, prompt="Before",
               when=dict(kind="daily", time="04:25", timeZone="UTC"))["tasks"][0]
    state.update(lead=lead, key=task["id"])
    print("PASS old desktop created a task on the disposable Chief")


def upgraded(p, root):
    task = schedules(p)["tasks"][0]
    assert task["id"] == state["key"]
    args = dict(id=task["id"], sessionId=task["sessionId"], updatedAt=task["updatedAt"])
    api(p, "hive-routine", action="edit", **args, title="After",
        when=dict(kind="weekly", time="07:35", timeZone="Asia/Shanghai", weekdays=[1, 7]))
    row = schedules(p)["tasks"][0]
    assert row["id"] == task["id"] and row["title"] == "After" and row["weekdays"] == [1, 7]
    at = (datetime.now(timezone.utc) + timedelta(seconds=11)).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    api(p, "schedule-create", target=state["lead"], title="One shot", prompt=prompt, when=dict(kind="at", at=at))
    for _ in range(105):
        jobs = schedules(p)["tasks"]
        once = next(t for t in jobs if t["title"] == "One shot")
        if once["status"] == "ended" and Responder.delivered:
            break
        p.wait_for_timeout(350)
    assert Responder.delivered == 1 and once["status"] == "ended", (Responder.delivered, once["status"])
    state["once"] = dict(id=once["id"], sessionId=once["sessionId"])
    expect(p.get_by_text(answer, exact=True)).to_be_visible(timeout=12000)
    receipts = api(p, "hive-routine", action="history", **state["once"])["records"]
    assert len(receipts) == 1 and receipts[0]["scheduledAt"] == at
    state["receipt"] = receipts[0]["messageId"]
    print("PASS new desktop weekly edit, real DSH one-shot due, delivered once at the intended schedule, matching reply in chat")


def rollback(p):
    jobs = schedules(p)["tasks"]
    recurring = next(t for t in jobs if t["id"] == state["key"])
    assert recurring["title"] == "After" and recurring["weekdays"] == [1, 7]
    api(p, "schedule-pause", id=recurring["id"], sessionId=recurring["sessionId"], active=False)
    print("PASS old desktop can still read and pause the updated weekly task")


def final(p):
    rows = schedules(p)["tasks"]
    assert next(t for t in rows if t["id"] == state["key"])["status"] == "paused"
    assert next(t for t in rows if t["id"] == state["once"]["id"])["status"] == "ended"
    page = api(p, "hive-routine", action="history", **state["once"])
    assert len(page["records"]) == 1 and page["records"][0]["messageId"] == state["receipt"]
    assert Responder.delivered == 1
    print("PASS re-upgrade kept pause and same receipt without replaying the one-shot")


def switch(pw, home, run, **options):
    if not state:
        h.APP = old
        desktop(pw, home, run, **options)
    else:
        for app, body in ((new, run), (old, rollback), (new, final)):
            h.APP = app
            desktop(pw, home, body, **options)


assert old != new and (old / "resources/app/hive-engine.json").is_file()
h.desktop = switch
cu.Model = Responder
cu.exercise = checked(legacy)
cu.restart = checked(upgraded)
cu.main()
