"""Disposable desktop only. Drive native DS-Bot controls and observe actual DSH requests."""
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tool-servers"))
import demo
mode=sys.argv[3]
zh=mode=="zh"
def l(en,cn):return cn if zh else en
tool="mcp__field__read_weather"
seen=[]
pending=[]
answers=[]
prompt="Please connect field and read the station temperature."
resume=[]
requested="attach_capability"

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        names=[t["function"]["name"] for t in req.get("tools",[]) if t["function"]["name"].startswith("mcp__field__")]
        messages=req["messages"]
        active=req.get("tools") and prompt and prompt in json.dumps(messages)
        delta={"role":"assistant"}
        if active:
            allnames=[t["function"]["name"] for t in req["tools"]]
            last=messages[-1]
            print("DSH",names,last["role"],"attach",requested in allnames)
            seen.append(names)
            results=[str(m.get("content","")) for m in messages if m["role"]=="tool"]
            if results and results[-1] not in answers:
                answers.append(results[-1])
                print("tool",answers[-1][:155])
            if "just connected the MCP server" in str(messages) and not any("Station A" in v for v in results):
                resume.append(names)
                print("PASS follow-up",names)
                pending.append((tool,{}))
            if pending and pending[0][0] in allnames:
                name,args=pending.pop(0)
                delta["tool_calls"]=[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                    function=dict(name=name,arguments=json.dumps(args)))]
            elif answers:
                delta["content"]=answers[-1] if "Station A" in answers[-1] else "Request sent."
            else:delta["content"]="Checked "+prompt
        else:delta["content"]="Ready."
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-field",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def shot(p,name):
    p.wait_for_timeout(450)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def button(scope,name):return scope.get_by_role("button",name=name,exact=True).first
def setup(p,root):
    appearance(p,"Dark" if zh else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    if mode=="scope":
        api(p,"create-bot",name="Nova",role="Research",instructions="Check a local weather station.",model=h.MODEL)
    p.wait_for_timeout(1100)
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(1050)
        click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
def panel(p):
    click(p,p.get_by_text(l("Computer","电脑"),exact=True).first)
    click(p,p.locator(".hv-links").get_by_text(l("Skills","技能"),exact=True))
    expect(p.locator('[data-tour="cap-add"]')).to_be_visible()
def server(p):
    return p.locator(".bt-connector").filter(has=p.get_by_text("field",exact=True))
def toggle(p):
    click(p,button(server(p),l("Tools & access","工具与权限")))
    return server(p).locator(".hv-server")
def record(p):
    return next((item for item in api(p,"state",since=0)["capabilities"] if item["name"]=="field"),None)
def card(p):
    return p.locator(".hv-approval").last
def first(p,root):
    setup(p,root)
    if zh:
        api(p,"capability-save",name="field",kind="mcp",transport="streamable-http",url=url,headers={})
    else:
        log=root.parents[1]/"events.log"
        form=dict(name="field",kind="mcp",transport="stdio",command="/usr/bin/python3",
                  args=[str(Path(demo.__file__).resolve()),str(log)],env={})
        if mode=="scope":
            pending.append(("save_capability",form))
        else:api(p,"capability-save",**form)
    p.wait_for_timeout(850)
    pending.append((requested,{"name":"field"}))
    send(p,prompt)
    for _ in range(95):
        if p.get_by_text("Request sent.",exact=True).last.is_visible():break
        permit=p.get_by_text(l("Allow once","允许一次"),exact=True).first
        if permit.is_visible():
            click(p,permit)
            p.wait_for_timeout(740)
        p.wait_for_timeout(200)
    print("assignment",len((record(p) or {}).get("hiveCards",[])))
    assert not pending and answers
    if mode=="before":
        assert not record(p).get("hiveCards")
        expect(card(p)).to_have_count(0)
        shot(p,"before")
        print("PASS #151 direct attach response, no assignment card")
        return
    assert not any(seen) and not demo.events and (zh or not log.exists())
    item=record(p)
    ref=item["hiveCards"][0]
    assert ref["status"]=="pending"
    stale=dict(name="field",card=ref,revision=item["updatedAt"],mode="off",botId=ref["botId"],op="dismiss")
    view=card(p)
    expect(view).to_contain_text("field")
    if mode!="scope":shot(p,l("pending","zh-pending"))
    print("PASS pending, no service traffic or tools")
    if mode=="scope":
        assert not item["approved"]
        click(p,button(view,"Review tools"))
        expect(button(view,"Test connection")).to_be_disabled()
        shot(p,"needs-approval")
        panel(p)
        click(p,button(server(p),"Allow"))
        assert record(p)["approved"] and not log.exists()
        print("PASS Bot-created server pending, execution blocked until native approval")
        return
    if zh:
        click(p,button(view,"暂不连接"))
        expect(view).to_contain_text("已忽略")
        assert not demo.events
        shot(p,"dismissed")
        print("PASS dismissed without traffic")
        return
    click(p,button(view,"Review tools"))
    click(p,button(view,"Test connection"))
    weather=view.get_by_label("read_weather",exact=True)
    expect(weather).to_be_enabled(timeout=15000)
    click(p,weather)
    shot(p,"review")
    p.wait_for_timeout(900)
    click(p,button(view,"Connect selected tools"))
    expect(view).to_contain_text("Connected")
    assert list(record(p)["hiveLimits"].values())==[["read_weather"]]
    expect(p.get_by_text("Station A · 19 C",exact=True).last).to_be_visible(timeout=20000)
    assert resume==[[tool]] and not pending and "Station A" in answers[-1]
    try:api(p,"hive-mcp",**stale)
    except ValueError as err:assert "refused" in str(err)
    else:raise AssertionError("stale dismissal accepted")
    assert list(record(p)["hiveLimits"].values())==[["read_weather"]]
    print("PASS stale dismissal refused, access preserved")
    assert log.read_text().count("tools/call")==1
    shot(p,"connected")
    print("PASS one callback and one permitted call only")
def again(p,root):
    if mode=="before":return
    view=card(p)
    if mode=="scope":
        expect(view).to_contain_text("Review tools")
        assert record(p)["approved"]
        bot=next(b for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")
        api(p,"bot-capability",name="field",botId=bot["id"],attached=True,mode="catalog")
        panel(p)
        grants=p.locator(".hv-grants")
        click(p,grants.locator("summary"))
        expect(grants).to_contain_text("Nova · field")
        expect(grants).to_contain_text("In catalog")
        click(p,grants.get_by_label("Filter by Bot",exact=True))
        click(p,p.get_by_role("option",name="Lead",exact=True))
        expect(grants).to_contain_text("No tools assigned")
        shot(p,"filtered")
        assert not (root.parents[1]/"events.log").exists()
        h.close(p)
        click(p,button(view,"Not now"))
        expect(view).to_contain_text("Dismissed")
        assert "field" in next(b for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")["packs"]
        print("PASS pending survives restart, catalog filter, dismissal leaves other Bot intact")
        return
    if zh:
        expect(view).to_contain_text("已忽略")
        assert record(p)["hiveCards"][0]["status"]=="dismissed" and not demo.events
        print("PASS restart remains dismissed")
        return
    expect(view).to_contain_text("Connected")
    assert resume==[[tool]]
    panel(p)
    grants=p.locator(".hv-grants")
    click(p,grants.locator("summary"))
    expect(grants).to_contain_text("Lead · field")
    expect(grants).to_contain_text("read_weather")
    shot(p,"grants")
    box=toggle(p)
    click(p,box.get_by_label("read_weather",exact=True))
    click(p,button(box,"Remove access"))
    expect(grants).to_contain_text("No tools assigned")
    h.close(p)
    expect(view).to_contain_text("Review tools")
    shot(p,"reopened")
    print("PASS restart, assignment summary, revoke reopens card")
def previous(p,root):
    assert record(p) and not record(p).get("hiveLimits")
    expect(card(p)).to_have_count(0)
    shot(p,"rollback")
    print("PASS #151 opens same team after revoke")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("reopened.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:
            h.APP=current

if mode=="main" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.Model=Model
cu.exercise=checked(first)
cu.restart=checked(again)
from http.server import ThreadingHTTPServer
from threading import Thread
with ThreadingHTTPServer(("127.0.0.1",0),demo.Server) as http:
    url="http://127.0.0.1:%d/mcp"%http.server_port
    Thread(target=http.serve_forever,daemon=True).start()
    try:cu.main()
    finally:http.shutdown()
