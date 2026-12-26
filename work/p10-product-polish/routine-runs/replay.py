"""Hold a real DSH turn over HTTP, interrupt it via CuaDriver, test a later turn and restart."""
import io
from pathlib import Path
import runpy
import sys
from threading import Event
import time

helpers = runpy.run_path(str(Path(__file__).resolve().parents[1] / "routines/replay.py"))
h, cu, api, schedules, expect, checked, desk, press, open_task, saved = (
    helpers[k] for k in ("h", "cu", "api", "schedules", "expect", "checked", "desk", "press", "open_task", "saved")
)
entered, disconnected = Event(), Event()
state = {}


class Model(h.Replay):
    def do_POST(self):
        payload = self.rfile.read(int(self.headers["Content-Length"]))
        if b"TEST-AUTH-RUN" in payload:
            self.send_response(401)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"error":{"message":"PRIVATE-FIXTURE-DETAIL","type":"authentication_error"}}')
            return
        if b"NEXT-AFTER-STOP" in payload:
            h.REPLIES = ["FOLLOWUP OK"]
        elif b"HOLD-SCHEDULE" in payload:
            entered.set()
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            try:
                for _ in range(320):
                    self.wfile.write(b": waiting\n\n")
                    self.wfile.flush()
                    time.sleep(.15)
            except (ConnectionResetError, BrokenPipeError):
                disconnected.set()
            return
        else:
            h.REPLIES = ["Local replay ready."]
        self.rfile = io.BytesIO(payload)
        super().do_POST()


def receipt(p):
    page = api(p, "hive-routine", action="history", **state["task"])
    assert "HOLD-SCHEDULE" not in str(page) and "PRIVATE-FIXTURE" not in str(page)
    return page["records"][0]


def reject(p, **fields):
    try:
        api(p, "hive-routine", **{**state["stop"], **fields})
    except ValueError:
        return
    raise AssertionError("Invalid stop accepted")


def first(p, root):
    h.choose(p, mode="Dark" if "dark" in sys.argv[3:] else "Light")
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL)
    job = api(p, "schedule-create", title=saved, target=lead, prompt="HOLD-SCHEDULE",
              when=dict(kind="daily", time="04:25", timeZone="UTC"))["tasks"][0]
    state["task"] = dict(id=job["id"], sessionId=job["sessionId"])
    desk(p, "Schedule")
    open_task(p)
    press(p, "Run now")
    press(p, "Send now")
    assert entered.wait(14)
    p.wait_for_timeout(650)
    rec = receipt(p)
    print("Live", rec.get("state"), rec.get("turn"), rec.get("canStop"))
    expect(p.locator(".hv-run")).to_contain_text("Running", timeout=8000)
    assert rec["canStop"]
    h.shot(p, "running")
    state["stop"] = dict(**state["task"], action="stop", turn=rec["turn"], messageId=rec["messageId"], confirm=True)
    reject(p, turn=rec["turn"]+1)
    reject(p, messageId="other-message")
    reject(p, confirm=False)
    press(p, "Stop run")
    press(p, "Keep running")
    assert not disconnected.is_set() and receipt(p)["state"] == "running"
    print("PASS wrong turn, wrong receipt, unconfirmed stop and cancelled confirmation leave the original request running")
    press(p, "Stop run")
    h.shot(p, "confirm")
    press(p, "Confirm stop")
    expect(p.locator(".hv-run")).to_contain_text("Stopped", timeout=10000)
    assert disconnected.wait(6), "Model stream still connected"
    assert receipt(p)["state"] == "stopped"
    reject(p)
    assert schedules(p)["tasks"][0]["scheduledAt"] == job["scheduledAt"]
    h.shot(p, "stopped")
    print("PASS confirmed stop closed the HTTP stream, durable user cancellation and unchanged next schedule")
    press(p, "Open chat")
    entry = p.locator(".dsb-composer textarea")
    entry.fill("NEXT-AFTER-STOP")
    entry.press("Enter")
    reject(p)
    expect(p.get_by_text("FOLLOWUP OK", exact=True)).to_be_visible(timeout=14000)
    print("PASS stale receipt rejected, later normal turn at same target succeeded")
    api(p, "schedule-create", title="Gateway check", target=lead, prompt="TEST-AUTH-RUN",
        when=dict(kind="daily", time="04:30", timeZone="UTC"))
    desk(p, "Schedule")
    link = p.locator(".bt-task-copy").filter(has_text="Gateway check")
    expect(link).to_be_visible()
    helpers["click"](p, link)
    press(p, "Run now")
    press(p, "Send now")
    expect(p.locator(".hv-run")).to_contain_text("Failed", timeout=18000)
    row = p.locator(".hv-run").inner_text()
    assert "PRIVATE-FIXTURE" not in row and "model key" in row, row
    expect(p.locator(".hv-routine-tools")).not_to_contain_text("Check the reply there")
    h.shot(p, "unauthorized")
    press(p, "Model settings")
    expect(p.locator(".bt-pv-list")).to_be_visible(timeout=11000)
    h.shot(p, "settings")
    print("PASS the failure links directly to DS-Bot model providers")
    print("PASS local HTTP 401, actionable auth error, no server error body in the run row")
    assert not cu.errors


def again(p, root):
    rec = receipt(p)
    assert rec["state"] == "stopped" and rec["messageId"] == state["stop"]["messageId"]
    reject(p)
    desk(p, "Schedule")
    open_task(p)
    press(p, "Deliveries")
    expect(p.locator(".hv-run")).to_contain_text("Stopped")
    expect(p.get_by_role("button", name="Stop run", exact=True)).to_have_count(0)
    h.shot(p, "restart")
    print("PASS restart restored the stopped turn, no active stop control, stale stop rejected")
    assert not cu.errors


cu.Model = Model
cu.exercise = checked(first)
cu.restart = checked(again)
cu.main()
