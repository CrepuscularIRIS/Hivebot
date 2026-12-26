"""Drive the installed desktop only in the private nested Xvfb replay harness."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record
from inbox import menu, collect

old_app = Path(sys.argv[3]).resolve(strict=True)
desktop, current = h.desktop, h.APP
ready = False
ids = {}


def state(p):
    return api(p,"state",since=0)


def find(p, name):
    data = state(p)
    return next(item for item in data["bots"]+data["rooms"] if item["name"]==name)


def named(p, kind):
    return sorted(item["name"] for item in state(p)[kind])


def status(p):
    return {t["title"]: t["status"] for t in api(p,"schedules")["tasks"]}


def panel(p):
    return p.locator(".hv-life")


def button(p, label):
    btn = panel(p).get_by_role("button", name=label, exact=True)
    expect(btn).to_be_enabled()
    click(p,btn)
    p.wait_for_timeout(600)


def confirm(p, name):
    button(p,name)
    expect(panel(p)).to_have_count(0,timeout=12000)


def denied(p, endpoint, **kw):
    try:
        api(p,endpoint,**kw)
    except ValueError as e:
        assert "archived" in str(e), e
        return
    raise AssertionError(endpoint)


def first(p, root):
    assert any(part.name.startswith("hive-agent-") for part in root.parents)
    lead = state(p)["bots"][0]["id"]
    api(p, "update-bot", id=lead, name="Lead", model=h.MODEL)
    for name in ["Nova","Vega"]:
        api(p,"create-bot",name=name,role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1000)
    ids.update({b["name"]:b["id"] for b in state(p)["bots"]})
    for name,members in [("Launch",["Lead","Nova"]),("Studio",["Lead","Nova","Vega"])]:
        api(p,"create-room",name=name,members=[ids[m] for m in members],admin=ids["Nova"],
            workDir=str(root),greet=False)
        ids[name]=find(p,name)["id"]
    api(p,"update-room",id=ids["Launch"],notice="Only in the original")
    assert find(p,"Launch")["notice"]=="Only in the original"
    when=dict(kind="daily",time=(datetime.now(timezone.utc)+timedelta(hours=2)).strftime("%H:%M:%S"),timeZone="UTC")
    for name,target in [("Group report","Launch"),("Morning brief","Nova"),("Manual","Nova"),("Standup","Studio")]:
        tasks = api(p,"schedule-create",target=ids[target],title=name,prompt="Report progress.",when=when)["tasks"]
        if name=="Manual":
            t=next(t for t in tasks if t["title"]==name)
            api(p,"schedule-pause",id=t["id"],sessionId=t["sessionId"],active=False)
    h.choose(p,mode="Light")
    click(p,row(p,"Launch"))
    send(p,"Original discussion")
    menu(p,"Launch","Duplicate")
    expect(row(p,"Launch copy")).to_be_visible()
    copy=find(p,"Launch copy")
    original=find(p,"Launch")
    assert original["workDir"]==str(root)
    assert copy["id"]!=original["id"] and copy["members"]==original["members"]
    assert not copy.get("notice") and not copy.get("workDir") and not copy.get("permission")
    assert not copy.get("preview") and copy["admin"]==lead and len(status(p))==4
    expect(p.locator(".bt-pill")).to_contain_text("Launch copy")
    expect(p.locator("[data-bt-message-role=prompt]")).to_have_count(0)
    h.shot(p,"copy")
    print("PASS group copy opened fresh history, same members, no inherited folder, notice, admin, permission or tasks")
    click(p,row(p,"Launch"))
    menu(p,"Launch copy","Delete group")
    expect(panel(p)).to_contain_text("Members · 2")
    h.shot(p,"delete-group")
    button(p,"Cancel")
    assert find(p,"Launch copy")["id"]==copy["id"]
    menu(p,"Launch copy","Delete group")
    confirm(p,"Delete group")
    assert named(p,"rooms")==["Launch","Studio"] and len(state(p)["bots"])==3
    print("PASS cancelled then removed only the copy")
    menu(p,"Launch","Archive group…")
    expect(panel(p)).to_contain_text("Group report")
    expect(panel(p)).not_to_contain_text("Morning brief")
    h.shot(p,"archive")
    confirm(p,"Archive group")
    assert find(p,"Launch")["hiveArchive"]=="archived"
    assert status(p)["Group report"]=="paused" and status(p)["Morning brief"]=="active"
    denied(p,"send",sessionId=ids["Launch"],text="Never deliver this")
    denied(p,"schedule-create",target=ids["Launch"],title="No",prompt="No",when=when)
    collect(p,"Archived")
    click(p,row(p,"Launch"))
    expect(p.locator(".dsb-composer textarea")).to_have_attribute("placeholder","Group paused. Restore it from Archived.")
    menu(p,"Nova","Archive Bot…")
    confirm(p,"Archive Bot")
    assert status(p)=={"Group report":"paused","Morning brief":"paused","Manual":"paused","Standup":"active"}
    held=p.locator(".hv-collection").filter(has_text="Archived")
    expect(held.locator(".bt-sec-count")).to_have_text("2")
    expect(held.locator(".bt-row-title")).to_have_text(["Nova","Launch"])
    p.mouse.move(700,410)
    p.wait_for_timeout(260)
    restore=held.get_by_role("button",name="Restore Nova")
    if p.evaluate("matchMedia('(hover:hover) and (pointer:fine)').matches"):
        expect(restore).to_have_css("opacity","0")
    row(p,"Nova").focus()
    expect(restore).to_have_css("opacity","1")
    row(p,"Nova").press("Tab")
    expect(restore).to_be_focused()
    h.shot(p,"paused")
    click(p,row(p,"Nova"),"right")
    ctx=p.locator(".bt-menu")
    expect(ctx.get_by_role("menuitem")).to_have_count(2)
    h.shot(p,"actions")
    click(p,ctx.get_by_text("Restore Bot…",exact=True))
    expect(panel(p)).to_contain_text("Morning brief")
    button(p,"Cancel")
    assert find(p,"Nova")["hiveArchive"]=="archived"
    print("PASS combined archive, focus and two actions, cancelled member restore")
    print("PASS paused group timer first, archived member independently, send and scheduling rejected")


def again(p, root):
    global ready
    assert any(part.name.startswith("hive-agent-") for part in root.parents)
    assert find(p,"Launch")["hiveArchive"]=="archived" and find(p,"Nova")["hiveArchive"]=="archived"
    h.choose(p,mode="Dark")
    held=collect(p,"Archived")
    row(p,"Launch").hover()
    expect(held.get_by_role("button",name="Restore Launch")).to_have_css("opacity","1")
    click(p,held.get_by_role("button",name="Restore Launch"))
    for text in ["Also restore · 1","Nova","Morning brief","Group report"]:
        expect(panel(p)).to_contain_text(text)
    expect(panel(p)).not_to_contain_text("Manual")
    h.shot(p,"restore")
    button(p,"Cancel")
    assert find(p,"Nova")["hiveArchive"]=="archived" and status(p)["Group report"]=="paused"
    row(p,"Launch").hover()
    click(p,held.get_by_role("button",name="Restore Launch"))
    confirm(p,"Restore group")
    assert not find(p,"Nova").get("hiveArchive") and not find(p,"Launch").get("hiveArchive")
    assert find(p,"Nova")["id"]==ids["Nova"] and find(p,"Launch")["id"]==ids["Launch"]
    expect(held).to_have_count(0)
    assert status(p)=={"Group report":"active","Morning brief":"active","Manual":"paused","Standup":"active"}
    click(p,row(p,"Launch"))
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text="Original discussion")).to_be_visible()
    send(p,"Restored discussion")
    print("PASS restart, cancel and restore group with archived member, history and original active tasks")
    menu(p,"Nova","Delete")
    for text in ["Delete groups · 1","Keep groups · 1","Launch","Studio","Admin cleared","Group report","Morning brief"]:
        expect(panel(p)).to_contain_text(text)
    expect(panel(p)).not_to_contain_text("Standup")
    h.shot(p,"cascade")
    api(p,"update-room",id=ids["Launch"],members=[ids["Lead"],ids["Nova"],ids["Vega"]])
    button(p,"Delete Bot and groups")
    expect(panel(p).get_by_role("alert")).to_be_visible()
    assert len(state(p)["rooms"])==2 and len(state(p)["bots"])==3
    button(p,"Refresh preview")
    expect(panel(p)).to_contain_text("Keep groups · 2")
    expect(panel(p)).not_to_contain_text("Delete groups")
    h.shot(p,"refresh")
    button(p,"Cancel")
    print("PASS changing membership invalidated delete, refreshed preview kept both groups")
    api(p,"update-room",id=ids["Launch"],members=[ids["Lead"],ids["Nova"]])
    click(p,row(p,"Studio"))
    menu(p,"Nova","Delete")
    confirm(p,"Delete Bot and groups")
    assert named(p,"rooms")==["Studio"] and named(p,"bots")==["Lead","Vega"]
    assert not find(p,"Studio").get("admin") and status(p)=={"Standup":"active"}
    expect(row(p,"Launch")).to_have_count(0)
    h.shot(p,"remaining")
    print("PASS removed only two-member group plus Nova and linked tasks, kept Studio and its timer, cleared admin")
    assert not cu.errors,cu.errors
    ready=True


def previous(p,root):
    assert named(p,"rooms")==["Studio"] and named(p,"bots")==["Lead","Vega"]
    assert status(p)=={"Standup":"active"}
    print("PASS #130 opened same temporary home with surviving group, Bots and schedule")


def launch(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if ready:
        assert current!=old_app and home.name.startswith("hive-agent-")
        h.APP=old_app
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home / "workspace/Hive Desk"),**kwargs)
        finally:
            h.APP=current


if __name__=="__main__":
    h.desktop=launch
    cu.decide=record
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
