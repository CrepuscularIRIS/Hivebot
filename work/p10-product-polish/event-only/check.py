"""New event-only task via the actual DS-Bot form, with no schedule seed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"routine-events"))
# agent-cu imports the Grok comparison harness as "replay".
import importlib.util
spec=importlib.util.spec_from_file_location("event_fixture",Path(sys.path[0])/"replay.py")
fixture=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=fixture
spec.loader.exec_module(fixture)
from event_fixture import (api,checked,click,cu,expect,h,tab,press,select,history,call,panel,
                    Events,ThreadingHTTPServer,Thread,Model,batch,state,source,name,title,prompt,dark)


def tasks(p):
    return api(p,"schedules")["tasks"]


def first(p,root):
    h.choose(p,mode="Dark" if dark else "Light")
    bot=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=bot,name="Lead",model=h.MODEL)
    server=api(p,"plugins-custom-save",kind="mcp",name=source,slug="build-events",
               mcp=dict(transport="streamable-http",url=state["url"]))["entry"]["id"]
    assert server=="mcp:build-events"
    assert not tasks(p)
    tab(p,"Computer")
    click(p,p.locator(".hv-desk").get_by_text("Schedule",exact=True))
    press(p,"New task")
    form=p.locator(".bt-task-form")
    form.get_by_placeholder("Morning briefing").fill(title)
    form.locator("textarea").fill(prompt)
    press(p,"MCP event")
    expect(form.locator("input[type=time]")).to_have_count(0)
    h.shot(p,"new")
    press(p,"Choose event")
    dlg=p.get_by_role("dialog",name="MCP events")
    expect(dlg).to_be_visible()
    press(p,"Close")
    expect(dlg).to_have_count(0)
    assert not tasks(p)
    expect(form.locator("textarea")).to_have_value(prompt)
    print("PASS closing the chooser preserved draft, no task or timer saved")
    press(p,"Choose event")
    expect(dlg).to_be_visible()
    select(p,"Source",source)
    select(p,"Event",name)
    dlg.get_by_label("Project",exact=True).fill("hive")
    click(p,dlg.get_by_text("Advanced filters",exact=True))
    dlg.get_by_label("Match payload (JSON)").fill('{"where":{"status":["failed"]}}')
    h.shot(p,"choose")
    batch(("old","failed"))
    press(p,"Enable trigger")
    expect(dlg).to_have_count(0,timeout=12000)
    item=p.locator(".bt-task-copy").filter(has_text=title)
    expect(item).to_be_visible()
    only,=tasks(p)
    assert only["kind"]=="event" and not only.get("scheduledAt") and only["status"]=="active"
    state["task"]=dict(id=only["id"],sessionId=only["sessionId"])
    assert not history(p)
    h.shot(p,"saved")
    print("PASS event task only, no scheduled occurrence, no old delivery")
    press(p,"Pause task")
    expect(p.get_by_role("button",name="Resume task",exact=True)).to_be_visible()
    assert tasks(p)[0]["status"]=="paused"
    polls=state["polls"]
    batch(("test-ignore","passed"))
    w=call(p,"event-state")["watch"]
    result=api(p,"hive-routine",action="event-check",expected=w["version"],**state["task"])
    assert result["error"]=="paused" and state["polls"]==polls
    h.shot(p,"paused")
    press(p,"Resume task")
    expect(p.get_by_role("button",name="Pause task",exact=True)).to_be_visible()
    if item.get_attribute("aria-expanded")!="true":
        click(p,item)
    click(p,p.locator(".hv-routine-buttons button").filter(has_text="MCP events").first)
    expect(dlg).to_contain_text("Deliveries 0")
    expect(dlg.get_by_text("Remove trigger",exact=True)).to_have_count(0)
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for new events")
    assert not history(p)
    print("PASS pause denies checks, resume honors payload filter")
    batch(("test-match","failed"),("test-match","failed"))
    if dark:
        press(p,"Check now")
    else:
        print("Waiting for automatic check without pressing Check now")
    expect(dlg).to_contain_text("Delivered to chat",timeout=68000)
    h.shot(p,"delivered")
    press(p,"Close")
    press(p,"Deliveries")
    expect(p.locator(".hv-receipts time")).to_have_count(1)
    expect(p.get_by_role("button",name="Show reply",exact=True)).to_be_visible(timeout=16000)
    assert len(history(p))==state["turns"]==1 and not state["errors"]
    h.shot(p,"history")
    print("PASS DSH completed exactly one chat turn, filtered and redacted event data, visible receipt")
    press(p,"Show reply")
    expect(p.get_by_text("Event received.",exact=True).first).to_be_visible(timeout=12000)
    h.shot(p,"reply")
    assert not cu.errors


def again(p,root):
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 1")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for new events")
    assert len(history(p))==1 and state["turns"]==1
    assert not tasks(p)[0].get("scheduledAt")
    print("PASS cold restart kept event configuration and delivery history without resending")
    press(p,"Close")
    press(p,"Edit task")
    form=p.locator(".bt-task-form")
    form.get_by_placeholder("Morning briefing").fill("Branch check")
    press(p,"Save changes")
    expect(p.locator(".bt-task-copy").filter(has_text="Branch check")).to_be_visible()
    click(p,p.locator(".hv-routine-buttons button").filter(has_text="MCP events").first)
    expect(dlg).to_contain_text("Configuration changed")
    press(p,"Change")
    select(p,"Source",source)
    select(p,"Event",name)
    expect(dlg.get_by_label("Project",exact=True)).to_have_value("hive")
    press(p,"Enable trigger")
    expect(dlg).to_contain_text("Watching for new events")
    press(p,"Close")
    assert len(history(p))==1
    press(p,"Delete task")
    press(p,"Click again to delete")
    expect(p.locator(".bt-task-copy")).to_have_count(0)
    assert not tasks(p) and not cu.errors
    print("PASS edit required review, reconfiguration preserved receipt, deleted with stock confirmation")
    press(p,"New task")
    form.get_by_placeholder("Morning briefing").fill("Regular task")
    form.locator("textarea").fill("Regular summary")
    press(p,"Create task")
    row=p.locator(".bt-task-copy").filter(has_text="Regular task")
    expect(row).to_be_visible()
    click(p,row)
    expect(p.get_by_role("button",name="Edit task",exact=True)).to_be_visible()
    timed,=tasks(p)
    assert timed["kind"]=="daily" and timed["scheduledAt"]
    response=api(p,"hive-routine",action="event-servers",sessionId=timed["sessionId"],id=timed["id"])
    assert response["error"]=="unavailable"
    expect(p.locator(".hv-routine-buttons button").filter(has_text="MCP events")).to_have_count(0)
    h.shot(p,"regular")
    print("PASS separate daily schedule keeps time, no mixed trigger offered or accepted")
    press(p,"Delete task")
    press(p,"Click again to delete")
    expect(p.locator(".bt-task-copy")).to_have_count(0)
    assert not tasks(p) and not cu.errors


if __name__=="__main__":
    with ThreadingHTTPServer(("127.0.0.1",0),Events) as server:
        state["url"]="http://127.0.0.1:%s/mcp"%server.server_port
        Thread(target=server.serve_forever,daemon=True).start()
        cu.Model=Model
        cu.exercise=checked(first)
        cu.restart=checked(again)
        try:
            cu.main()
        finally:
            server.shutdown()
