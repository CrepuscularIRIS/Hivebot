"""#114 -> current -> #114 -> current on one temporary profile, without a login session."""
from pathlib import Path
from uuid import uuid4
import sys
from check import (fixture,cu,api,checked,h,expect,press,panel,tasks,history,call,
                   ThreadingHTTPServer,Thread,Model,Events,state)

old=Path(sys.argv[4]).resolve()
new=h.APP
desktop=h.desktop
assert old!=new and (old/"resources/app/hive-engine.json").is_file()


def upgrade(p,root):
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 1")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for new events")
    assert len(history(p))==1 and state["turns"]==1
    h.shot(p,"legacy")
    press(p,"Remove trigger")
    press(p,"Confirm removal")
    expect(dlg).to_have_count(0)
    assert not call(p,"event-state")["watch"]
    assert tasks(p)[0]["scheduledAt"]==state["due"]
    state["receipt"]=history(p)[0]["messageId"]
    print("PASS upgraded #114 task retained schedule and receipt, removed legacy link without resend")
    key="event-"+str(uuid4())
    def draft(action,**extra):
        return api(p,"hive-routine",id=key,draft=dict(botId=state["bot"],title="New watcher",prompt=fixture.prompt),
                   action="event-"+action,serverId=state["server"],**extra)
    offer=draft("types")
    assert "token" in offer,offer
    state["polls"]=0
    saved=draft("enable",name="build",args='{"project":"hive"}',edits=[],confirm=True,token=offer["token"])
    assert saved.get("watch"),saved
    task=next(t for t in tasks(p) if t["id"]==key)
    state["event"]=dict(id=key,sessionId=task["sessionId"])
    api(p,"schedule-pause",active=False,**state["event"])
    assert len(tasks(p))==2
    print("PASS created a separate event-only task and paused it before rollback")


def rollback(p):
    timed,=tasks(p)
    assert timed["id"]==state["task"]["id"] and timed["scheduledAt"]==state["due"]
    assert len(history(p))==1 and history(p)[0]["messageId"]==state["receipt"]
    assert not call(p,"event-state")["watch"]
    assert state["turns"]==1
    print("PASS #114 rollback sees only the regular timer, unchanged next date and original receipt")


def final(p):
    rows=tasks(p)
    assert len(rows)==2
    event=next(t for t in rows if t["id"]==state["event"]["id"])
    assert event["status"]=="paused" and not event.get("scheduledAt")
    assert history(p)[0]["messageId"]==state["receipt"]
    assert not call(p,"event-state")["watch"]
    assert state["turns"]==1 and not state["errors"] and not cu.errors
    print("PASS re-upgrade retained paused watcher, previous removal and one original receipt")


def switch(pw,home,run,**opts):
    series=((old,run),) if not state.get("task") else ((new,run),(old,rollback),(new,final))
    for app,body in series:
        h.APP=app
        desktop(pw,home,body,**opts)


with ThreadingHTTPServer(("127.0.0.1",0),Events) as server:
    state["url"]="http://127.0.0.1:%s/mcp"%server.server_port
    Thread(target=server.serve_forever,daemon=True).start()
    h.desktop=switch
    cu.Model=Model
    cu.exercise=checked(fixture.first)
    cu.restart=checked(upgrade)
    try:
        cu.main()
    finally:
        server.shutdown()
