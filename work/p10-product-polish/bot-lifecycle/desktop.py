"""Real DS-Bot, isolated display and profile. Only delete the generated fixture."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record
from inbox import menu, collect

old_app = Path(sys.argv[3]).resolve(strict=True)
desktop, current = h.desktop, h.APP
target = None
ready = False


def state(p):
    return api(p, "state", since=0)


def status(p):
    return {t["title"]: t["status"] for t in api(p, "schedules")["tasks"]}


def member(p):
    return next(b for b in state(p)["bots"] if b["id"] == target)


def button(p, label):
    btn = p.locator(".hv-life").get_by_role("button", name=label, exact=True)
    expect(btn).to_be_enabled()
    click(p, btn)
    p.wait_for_timeout(620)


def reject(p, route, **kw):
    try:
        api(p, route, **kw)
    except ValueError as error:
        assert "archived" in str(error), error
        return
    raise AssertionError(route)


def first(p, root):
    global target
    lead = state(p)["bots"][0]["id"]
    api(p, "update-bot", id=lead, name="Lead", model=h.MODEL)
    api(p, "create-bot", name="Nova", role="Research", instructions="Reply briefly.", model=h.MODEL)
    p.wait_for_timeout(1250)
    target = next(b["id"] for b in state(p)["bots"] if b["name"] == "Nova")
    api(p, "create-room", name="Launch", members=[lead,target], admin=target, greet=False, workDir=str(root))
    when = dict(kind="daily", time=(datetime.now(timezone.utc)+timedelta(hours=2)).strftime("%H:%M:%S"), timeZone="UTC")
    for name in ["Morning brief","Weekly review","Lead digest"]:
        tasks = api(p,"schedule-create",target=lead if name=="Lead digest" else target,
                    title=name, prompt="Report progress.", when=when)["tasks"]
        if name=="Weekly review":
            task = next(t for t in tasks if t["title"]==name)
            api(p,"schedule-pause",id=task["id"], sessionId=task["sessionId"],active=False)
    h.choose(p, mode="Light")
    click(p,row(p,"Nova"))
    send(p,"Before archive")
    menu(p,"Nova","Archive Bot…")
    panel = p.locator(".hv-life")
    expect(panel).to_contain_text("Morning brief")
    expect(panel).not_to_contain_text("Weekly review")
    expect(panel).to_contain_text("Launch")
    h.shot(p,"archive")
    button(p,"Cancel")
    assert not member(p).get("hiveArchive") and status(p)["Morning brief"]=="active"
    print("PASS preview and cancel preserved group, chat and active task")
    menu(p,"Nova","Archive Bot…")
    button(p,"Archive Bot")
    expect(panel).to_have_count(0)
    assert member(p)["hiveArchive"]=="archived"
    assert status(p)=={"Morning brief":"paused","Weekly review":"paused","Lead digest":"active"}
    collect(p,"Archived Bots")
    click(p,row(p,"Nova"))
    expect(p.locator(".dsb-composer textarea")).to_have_attribute("placeholder","Bot paused. Restore it from Archived Bots.")
    reject(p,"send",sessionId=target,text="This prompt must never go through")
    reject(p,"schedule-create",target=target,title="Blocked",prompt="No",when=when)
    reject(p,"set-main",id=target,main=True)
    h.shot(p,"paused")
    print("PASS archived Bot paused only active personal schedule, blocked send, timer and promotion")


def again(p, root):
    global ready
    assert member(p)["hiveArchive"]=="archived" and status(p)["Morning brief"]=="paused"
    h.choose(p,mode="Dark")
    shelf = collect(p,"Archived Bots")
    click(p,shelf.get_by_role("button",name="Restore Nova"))
    panel = p.locator(".hv-life")
    expect(panel).to_contain_text("Morning brief")
    expect(panel).not_to_contain_text("Weekly review")
    h.shot(p,"restore")
    button(p,"Restore Bot")
    expect(panel).to_have_count(0)
    assert not member(p).get("hiveArchive")
    assert status(p)=={"Morning brief":"active","Weekly review":"paused","Lead digest":"active"}
    click(p,row(p,"Nova"))
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text="Before archive")).to_be_visible()
    send(p,"Restored request")
    print("PASS restart, selective restore, history and real DSH prompt with loopback response")
    menu(p,"Nova","Delete")
    expect(p.locator(".bt-menu").get_by_text("Click again to delete",exact=True)).to_have_count(0)
    expect(panel).to_contain_text("Admin cleared")
    expect(panel).to_contain_text("Weekly review")
    h.shot(p,"delete")
    # Change the catalog from a second caller before the destructive confirmation.
    assert any(a.name.startswith("hive-agent-") for a in root.parents) and member(p)["name"]=="Nova"
    task = next(t for t in api(p,"schedules")["tasks"] if t["title"]=="Morning brief")
    for active in [False, True]:
        api(p,"schedule-pause",id=task["id"],sessionId=task["sessionId"],active=active)
        if not active:
            button(p,"Delete Bot")
            expect(panel.get_by_role("alert")).to_be_visible()
            expect(panel.get_by_role("button",name="Delete Bot")).to_have_count(0)
            assert member(p)["name"]=="Nova" and state(p)["rooms"][0]["admin"]==target
            h.shot(p,"changed")
    button(p,"Refresh preview")
    expect(panel).to_contain_text("Morning brief")
    print("PASS concurrent schedule change prevented deletion and required fresh preview")
    button(p,"Cancel")
    assert member(p)["name"]=="Nova" and status(p)["Morning brief"]=="active"
    assert state(p)["rooms"][0]["admin"]==target
    print("PASS delete preview showed admin and both schedules. Cancel retained admin")
    menu(p,"Nova","Delete")
    expect(panel).to_contain_text("Admin cleared")
    assert any(a.name.startswith("hive-agent-") for a in root.parents) and member(p)["name"]=="Nova"
    button(p,"Delete Bot")
    expect(panel).to_have_count(0)
    expect(row(p,"Nova")).to_have_count(0)
    data = state(p)
    assert not any(b["id"]==target for b in data["bots"])
    assert target not in data["rooms"][0]["members"] and not data["rooms"][0].get("admin")
    assert status(p)=={"Lead digest":"active"}
    h.shot(p,"removed")
    print("PASS DS-Bot deleted fixture, retained group, cleared admin, removed only linked schedules")
    assert not cu.errors, cu.errors
    ready = True


def previous(p, root):
    assert len(state(p)["bots"])==1 and state(p)["rooms"][0]["name"]=="Launch"
    assert status(p)=={"Lead digest":"active"}
    print("PASS #129 same home retained Lead, Launch and unaffected task")


def launch(pw, home, run, **kwargs):
    desktop(pw, home, run, **kwargs)
    if ready:
        assert current != old_app and home.name.startswith("hive-agent-")
        h.APP = old_app
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home / "workspace/Hive Desk"),**kwargs)
        finally:
            h.APP = current


if __name__=="__main__":
    h.desktop = launch
    cu.decide = record
    cu.exercise = checked(first)
    cu.restart = checked(again)
    cu.main()
