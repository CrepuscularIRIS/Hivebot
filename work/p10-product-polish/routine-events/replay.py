"""A loopback test MCP server, real DS-Bot plugin permissions, native menus and DSH."""
from pathlib import Path
import io
from http.server import ThreadingHTTPServer
from threading import Thread
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"inbox"))
from inbox import api,checked,click,cu,expect,h,tab

dark="dark" in sys.argv[3:]
title="Build review"
prompt="Summarize the observed build result."
from demo import Events, batch, source, name, state

class Model(h.Replay):
    def do_POST(self):
        payload=self.rfile.read(int(self.headers["Content-Length"]))
        observed=b"source_input_json" in payload and prompt.encode() in payload
        if observed:
            state["turns"]+=1
            if b"DO-NOT-FORWARD" in payload or b"test-match" not in payload or b"test-ignore" in payload:
                state["errors"].append("bad model event data")
        h.REPLIES=["Event received." if observed else "Local replay ready."]
        self.rfile=io.BytesIO(payload)
        super().do_POST()


def press(p,text):
    item=p.get_by_role("button",name=text,exact=True).first
    expect(item).to_be_enabled(timeout=12000)
    click(p,item)


def select(p,label,value):
    b=p.get_by_label(label,exact=True).first
    expect(b).to_be_visible(timeout=12000)
    click(p,b)
    item=p.get_by_role("option").filter(has_text=value)
    expect(item).to_be_visible()
    click(p,item)


def panel(p):
    tab(p,"Computer")
    click(p,p.locator(".hv-desk").get_by_text("Schedule",exact=True))
    item=p.locator(".bt-task-copy").filter(has_text=title)
    expect(item).to_be_visible(timeout=12000)
    if item.get_attribute("aria-expanded")!="true":
        click(p,item)
    click(p,p.locator(".hv-routine-buttons button").filter(has_text="MCP events").first)
    dlg=p.get_by_role("dialog",name="MCP events")
    expect(dlg).to_be_visible()
    return dlg


def call(p,action):
    return api(p,"hive-routine",action=action,**state["task"])


def history(p):
    return call(p,"history")["records"]


def plugin_status(p,server):
    def inspect(v):
        if isinstance(v,dict):
            if v.get("id")==server:
                print("Source state",{k:str(v.get(k))[:300] for k in ["name","enabled","status","error","reason","desired","needsConsent"]})
            for item in v.values():
                inspect(item)
        elif isinstance(v,list):
            for item in v:
                inspect(item)
    inspect(api(p,"plugins-list"))


def first(p,root):
    h.choose(p,mode="Dark" if dark else "Light")
    bot=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=bot,name="Lead",model=h.MODEL)
    task=api(p,"schedule-create",title=title,prompt=prompt,target=bot,
             when=dict(kind="daily",time="02:15",timeZone="UTC"))["tasks"][0]
    state.update(task=dict(id=task["id"],sessionId=task["sessionId"]),due=task["scheduledAt"],bot=bot)
    assert call(p,"event-servers")=={"servers":[]}
    if "ui" in sys.argv[3:]:
        h.prefs(p,"Plugins")
        press(p,"Add plugin")
        press(p,"MCP server")
        press(p,"HTTP server")
        form=p.locator(".bt-plg-form").filter(has=p.get_by_placeholder("Plugin name"))
        form.get_by_placeholder("Plugin name").fill(source)
        form.get_by_label("Server URL",exact=True).fill(state["url"])
        h.shot(p,"plugin")
        click(p,form.locator("button[type=submit]"))
        # Stock DS-Bot clears both values and leaves Add plugin open for the next entry.
        expect(form.get_by_placeholder("Plugin name")).to_have_value("",timeout=18000)
        expect(form.get_by_label("Server URL",exact=True)).to_have_value("")
        h.close(p)
        server="mcp:build-events"
        print("PASS DS-Bot Settings > Plugins added loopback event source through native form")
    else:
        result=api(p,"plugins-custom-save",kind="mcp",name=source,slug="build-events",
                   mcp=dict(transport="streamable-http",url=state["url"]))
        server=result["entry"]["id"]
    state["server"]=server
    if not call(p,"event-servers").get("servers"):
        api(p,"plugins-consent",id=server)
        p.wait_for_timeout(1200)
    if not call(p,"event-servers").get("servers"):
        plugin_status(p,server)
    print("Local plugin",server,call(p,"event-servers"))
    assert call(p,"event-servers")=={"servers":[dict(id=server,name=source)]}
    dlg=panel(p)
    select(p,"Source",source)
    select(p,"Event",name)
    dlg.get_by_label("Project",exact=True).fill("hive")
    click(p,dlg.get_by_text("Advanced filters",exact=True))
    expect(dlg.get_by_label("Event filters (JSON)")).to_have_value('{"project":"hive"}')
    dlg.get_by_label("Match payload (JSON)").fill('{"where":{"status":["failed"]}}')
    h.shot(p,"setup")
    batch(("old","failed"))
    press(p,"Enable trigger")
    expect(dlg).to_contain_text("Watching for new events",timeout=12000)
    assert not history(p)
    h.shot(p,"watching")
    print("PASS activated plugin, typed field updates JSON, initial cursor does not replay history")
    batch(("old","failed"),("test-ignore","passed"))
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for new events")
    assert not history(p)
    state["status"]=401
    press(p,"Check now")
    expect(dlg).to_contain_text("access")
    h.shot(p,"permission")
    state["status"]=503
    press(p,"Check now")
    expect(dlg).to_contain_text("Server unavailable")
    h.shot(p,"offline")
    state["status"]=200
    batch(("test-ignore","passed"),("test-match","failed"),("test-match","failed"))
    if dark:
        press(p,"Check now")
    else:
        print("Waiting for background delivery without pressing Check now")
        for _ in range(88):
            p.wait_for_timeout(1000)
            if history(p):
                break
        assert len(history(p))==1
        print("PASS background checks delivered without interaction")
    expect(dlg).to_contain_text("Delivered to chat",timeout=14000)
    h.shot(p,"delivered")
    for _ in range(50):
        if state["turns"]:
            break
        p.wait_for_timeout(250)
    assert state["turns"]==1 and len(history(p))==1 and not state["errors"],state["errors"]
    print("PASS 401, 503, recovery, filter and duplicate event, DSH source observation, secret absent")
    press(p,"Close")
    press(p,"Deliveries")
    expect(p.locator(".hv-receipts time")).to_have_count(1)
    h.shot(p,"receipt")
    assert not cu.errors


def again(p,root):
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 1")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for new events")
    assert len(history(p))==1 and state["turns"]==1
    assert api(p,"schedules")["tasks"][0]["scheduledAt"]==state["due"]
    print("PASS cold restart, same cursor and events, exactly one delivery and original schedule unchanged")
    api(p,"plugins-bot-toggle",id=state["server"],botId=state["bot"],enabled=False)
    before=state["polls"]
    press(p,"Check now")
    expect(dlg).to_contain_text("access")
    assert state["polls"]==before
    press(p,"Remove trigger")
    press(p,"Confirm removal")
    expect(dlg).to_contain_text("Enable a Streamable HTTP")
    assert not call(p,"event-state")["watch"]
    assert not cu.errors and not state["errors"]
    print("PASS native per-bot revocation made no event request, removed trigger without deleting schedule")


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
