"""Real desktop and DSH, local-only MCP server, private disposable folders."""
from pathlib import Path
import sys
import io
import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"inbox"))
from inbox import api,checked,click,cu,expect,h,tab

tool="tool" in sys.argv[3:]
auto="auto" in sys.argv[3:]
name="Release feed"
title="Release review"
prompt="Tell me which product is ready."
command="cat releases.json"
state={"turns":0,"errors":[],"calls":0,"phase":0}

def data():
    return {"items":[{"id":"linux","name":"Hive Desktop","status":["pending","testing","ready"][state["phase"]],
                      "notes":"MUST-STAY-LOCAL","updatedAt":state["phase"]}]}

class Site(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        method,params=body["method"],body.get("params",{})
        if "id" not in body:
            self.send_response(202)
            self.end_headers()
            return
        print("Local MCP",method)
        caps={"tools":{}}
        info={"name":"release-feed","version":"1.0.0"}
        rpc={"jsonrpc":"2.0","id":body["id"]}
        if method=="initialize":
            rpc["result"]=dict(protocolVersion=params["protocolVersion"],capabilities=caps,serverInfo=info)
        elif method=="server/discover":
            rpc["result"]=dict(resultType="complete",supportedVersions=["2026-07-28"],capabilities=caps,serverInfo=info)
        elif method=="tools/list":
            tools=[dict(name=fn,description="Query the current product status",annotations=dict(readOnlyHint=readOnly),
                        inputSchema=dict(type="object",required=["project"],properties=dict(project=dict(type="string"))))
                   for fn,readOnly in [("list_releases",True),("delete_release",True),("get_private",False)]]
            rpc["result"]=dict(resultType="complete",tools=tools,ttlMs=1000,cacheScope="private")
        elif method=="tools/call":
            state["calls"]+=1
            if params.get("name")!="list_releases" or params.get("arguments")!={"project":"hive"}:
                state["errors"].append("wrong MCP invocation")
            rpc["result"]=dict(resultType="complete",content=[dict(type="text",text=json.dumps(data()))],structuredContent=data())
        else:
            rpc["error"]={"code":-32601,"message":"Unknown method"}
        payload=json.dumps(rpc).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

class Model(h.Replay):
    def do_POST(self):
        payload=self.rfile.read(int(self.headers["Content-Length"]))
        observed=b"source_input_json" in payload and prompt.encode() in payload
        if observed:
            state["turns"]+=1
            if b"Hive Desktop" not in payload or b"MUST-STAY-LOCAL" in payload:
                state["errors"].append("delivery missing title or included private notes")
        h.REPLIES=["Hive Desktop is ready."] if observed else ["Local replay ready."]
        self.rfile=io.BytesIO(payload)
        super().do_POST()

def press(p,text):
    target=p.get_by_role("button",name=text,exact=True).first
    expect(target).to_be_enabled(timeout=10000)
    click(p,target)

def choose(p,label,text):
    button=p.get_by_label(label,exact=True).first
    expect(button).to_be_visible(timeout=12000)
    click(p,button)
    item=p.get_by_role("option").filter(has_text=text)
    expect(item).to_be_visible()
    if label=="Tool":
        for forbidden in ("delete_release","get_private"):
            expect(p.get_by_role("option").filter(has_text=forbidden)).to_have_count(0)
        h.shot(p,"allowed")
    click(p,item)

def open_tasks(p):
    tab(p,"Computer")
    click(p,p.locator(".hv-desk").get_by_text("Schedule",exact=True))

def task(p):
    rows=api(p,"schedules")["tasks"]
    assert len(rows)==1 and rows[0]["trigger"]=="output" and not rows[0].get("scheduledAt")
    return rows[0]

def panel(p):
    row=p.locator(".bt-task-copy").filter(has_text=title)
    expect(row).to_be_visible()
    if row.get_attribute("aria-expanded")!="true":
        click(p,row)
    press(p,"Output watch")
    dlg=p.get_by_role("dialog",name="Output watch")
    expect(dlg).to_be_visible()
    return dlg

def verify(p):
    entry=task(p)
    records=api(p,"hive-routine",action="history",id=entry["id"],sessionId=entry["sessionId"])["records"]
    assert len(records)==state["turns"]==1 and not state["errors"],state["errors"]
    return records[0]["messageId"]

def phase(root,n):
    state["phase"]=n
    if not tool:
        (root.parent/"releases.json").write_text(json.dumps(data()))

def first(p,root):
    h.choose(p,mode="Dark" if tool else "Light")
    bot=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=bot,name="Lead",model=h.MODEL)
    if tool:
        state["plugin"]=api(p,"plugins-custom-save",kind="mcp",name=name,slug="release-feed",
            mcp=dict(transport="streamable-http",url=state["url"]))["entry"]["id"]
    phase(root,0)
    open_tasks(p)
    press(p,"New task")
    form=p.locator(".bt-task-form")
    form.get_by_placeholder("Morning briefing").fill(title)
    form.locator("textarea").fill(prompt)
    click(p,form.get_by_role("button",name="Output",exact=True))
    h.shot(p,"new")
    press(p,"Choose source")
    dlg=p.get_by_role("dialog",name="Output watch")
    expect(dlg).to_be_visible()
    if tool:
        press(p,"Read-only tool")
        choose(p,"Plugin",name)
        choose(p,"Tool","list_releases")
        dlg.get_by_label("Arguments (JSON)").fill('{"project":"hive"}')
    else:
        dlg.get_by_role("textbox",name="Command").fill(command)
    dlg.get_by_label("JSON fields").fill("id, status")
    dlg.get_by_label("Match (JSON)").fill('{"where":{"status":["ready"]}}')
    minutes=dlg.get_by_role("spinbutton")
    minutes.fill("4")
    expect(dlg.get_by_role("button",name="Review",exact=True)).to_be_disabled()
    minutes.fill("5")
    h.shot(p,"source")
    press(p,"Review")
    expect(dlg).to_contain_text("list_releases" if tool else command)
    press(p,"Back")
    press(p,"Review")
    expect(dlg).to_contain_text("list_releases" if tool else command)
    assert not state["calls"] and not api(p,"schedules")["tasks"]
    print("PASS review and back without execution, no timer or saved draft")
    h.shot(p,"review")
    press(p,"Start watching")
    expect(dlg).to_have_count(0,timeout=16000)
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 0")
    assert state["calls"]==int(tool)
    phase(root,1)
    press(p,"Check now")
    expect(dlg.get_by_role("button",name="Check now")).to_be_enabled(timeout=12000)
    expect(dlg).to_contain_text("Watching for changes")
    assert state["calls"]==2*int(tool) and state["turns"]==0
    h.shot(p,"quiet")
    print("PASS first reading and filtered non-match quiet, real", "MCP" if tool else "sandbox")
    phase(root,2)
    if auto:
        print("Waiting five minutes for a scheduled check")
    else:
        press(p,"Check now")
    expect(dlg).to_contain_text("Delivered to chat",timeout=350000 if auto else 18000)
    expect(dlg).to_contain_text("Deliveries 1")
    expect(dlg).to_contain_text("Hive Desktop")
    h.shot(p,"changed")
    press(p,"Close")
    press(p,"Deliveries")
    expect(p.get_by_role("button",name="Show reply",exact=True)).to_be_visible(timeout=20000)
    state["receipt"]=verify(p)
    press(p,"Show reply")
    expect(p.get_by_text("Hive Desktop is ready.",exact=True).first).to_be_visible()
    h.shot(p,"reply")
    print("PASS matched item name reached one DSH turn without unrelated fields, opened receipt")

def again(p,root):
    open_tasks(p)
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 1")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for changes",timeout=15000)
    assert verify(p)==state["receipt"]
    press(p,"Change")
    dlg.get_by_role("spinbutton").fill("10")
    press(p,"Review")
    press(p,"Start watching")
    expect(dlg).to_have_count(0,timeout=15000)
    dlg=panel(p)
    expect(dlg).to_contain_text("Every 10 min")
    assert verify(p)==state["receipt"] and state["calls"]==5*int(tool)
    h.shot(p,"revised")
    if not tool:
        (root.parent/"releases.json").unlink()
        press(p,"Check now")
        expect(dlg).to_contain_text("Command failed")
        expect(dlg).to_contain_text("Paused")
        h.shot(p,"paused")
    press(p,"Close")
    if tool:
        press(p,"Pause task")
    expect(p.get_by_role("button",name="Resume task",exact=True)).to_be_visible(timeout=10000)
    assert task(p)["status"]=="paused"
    h.shot(p,"resume")
    print("PASS paused task and Resume task action agree on return to the schedule list")
    press(p,"Delete task")
    press(p,"Click again to delete")
    expect(p.locator(".bt-task-copy")).to_have_count(0)
    assert not cu.errors and not state["errors"] and state["turns"]==1
    print("PASS restart without duplication, edit and re-approve, retained receipt, pause and delete")

if __name__=="__main__":
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    with ThreadingHTTPServer(("127.0.0.1",0),Site) as site:
        state["url"]="http://127.0.0.1:"+str(site.server_port)+"/mcp"
        Thread(target=site.serve_forever,daemon=True).start()
        try:cu.main()
        finally:site.shutdown()
