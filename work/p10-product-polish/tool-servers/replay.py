"""Disposable desktop only. Drive native DS-Bot controls and observe actual DSH requests."""
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
zh=mode=="zh"
def l(en,cn):return cn if zh else en
tool="mcp__field__read_weather"
seen=[]
pending=[]
answers=[]
prompt=""

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        names=[t["function"]["name"] for t in req.get("tools",[]) if t["function"]["name"].startswith("mcp__field__")]
        messages=req["messages"]
        active=req.get("tools") and prompt and prompt in json.dumps(messages)
        delta={"role":"assistant"}
        if active:
            last=messages[-1]
            print("DSH",prompt,names,last["role"])
            seen.append(names)
            if last["role"]=="tool":
                answers.append(str(last["content"]))
                print("tool",answers[-1][:155])
            if pending and tool in names:
                delta["tool_calls"]=[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                    function=dict(name=tool,arguments=json.dumps(pending.pop(0))))]
            elif last["role"]=="tool":delta["content"]=answers[-1]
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
def ask(p,key,values=(),deny=False):
    global prompt
    prompt="Read the station temperature using read_weather." if values else "Check case "+key
    pending.extend(values)
    seen.clear()
    send(p,prompt)
    done=p.get_by_text("Station A · 19 C" if values else "Checked "+prompt,exact=True).last
    for n in range(200):
        if done.is_visible():break
        permit=p.get_by_text(l("Allow once","允许一次"),exact=True).first
        if permit.is_visible():
            shot(p,"permission-"+key+"-"+str(n))
            click(p,button(p,l("Reject","拒绝")) if deny else permit)
            p.wait_for_timeout(750)
        p.wait_for_timeout(190)
    expect(done).to_be_visible(timeout=3000)
    assert seen and not pending,(seen,len(pending))
    return seen[0]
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
def first(p,root):
    setup(p,root)
    log=root.parents[1]/"events.log"
    if zh:
        api(p,"capability-save",name="field",kind="mcp",transport="streamable-http",url=url,headers={})
    panel(p)
    if not zh:
        click(p,p.locator('[data-tour="cap-add"]'))
        form=p.locator("form.bt-task-form")
        form.get_by_label("Name",exact=True).fill("field")
        form.get_by_label("Command",exact=True).fill("/usr/bin/python3")
        form.get_by_label("Arguments (one per line)",exact=True).fill(str(Path(demo.__file__).resolve())+"\n"+str(log))
        click(p,button(form,"Add capability"))
    expect(server(p)).to_be_visible()
    assert not log.exists() and not demo.events
    if mode=="before":
        expect(button(server(p),"Tools & access")).to_have_count(0)
        shot(p,"before")
        print("PASS #150 native server row without discovery")
        return
    box=toggle(p)
    test=button(box,l("Test connection","测试连接"))
    weather=box.get_by_label("read_weather",exact=True)
    if zh:
        demo.broken=True
        click(p,test)
        expect(box.get_by_role("alert")).to_be_visible(timeout=15000)
        assert "PRIVATE-DIAGNOSTIC" not in box.inner_text()
        assert "tools/list" in demo.events
        shot(p,"failed")
        demo.broken=False
        demo.events.clear()
    click(p,test)
    expect(weather).to_be_enabled(timeout=15000)
    expect(box.get_by_label("station_map",exact=True)).to_be_enabled()
    events=demo.events if zh else log.read_text().splitlines()
    print("PASS discovery",events)
    assert events.count("tools/list")==2 and "tools/call" not in events
    click(p,weather)
    shot(p,l("discovery","retry"))
    click(p,button(box,l("Save selection","保存选择")))
    expect(box).to_contain_text(l("Selected · 1","已选择 · 1"))
    assert list(record(p)["hiveLimits"].values())==[["read_weather"]]
    if mode=="scope":
        from inbox import row
        h.close(p)
        click(p,p.locator(".hv-tabs").get_by_text("Chats",exact=True))
        click(p,row(p,"Nova").first)
        assert not ask(p,"other")
        click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
        assert ask(p,"lead")==[tool]
        panel(p)
        box=toggle(p)
        click(p,box.get_by_label("read_weather",exact=True))
        click(p,button(box,"Remove access"))
        expect(box.get_by_label("read_weather",exact=True)).to_have_count(0)
        h.close(p)
        assert not ask(p,"removed")
        shot(p,"removed")
        print("PASS two Bot isolation, live removal from active session")
        return
    if zh:
        demo.broken=True
        click(p,weather)
        click(p,button(box,"撤销授权"))
        expect(weather).to_have_count(0)
        assert "hiveLimits" not in record(p)
        shot(p,"revoked")
        click(p,button(server(p),"删除"))
        click(p,button(server(p),"再点一次删除。"))
        expect(server(p)).to_have_count(0)
        print("PASS HTTP failure, retry, offline revoke, delete")
        return
    h.close(p)
    assert ask(p,"allowed",[{}])==[tool]
    assert answers and "Station A" in answers[-1]
    assert [v for v in log.read_text().splitlines() if v.startswith("tool ")]==["tool read_weather"]
    shot(p,"called")
    print("PASS real DSH execution, only selected tool")
def again(p,root):
    if mode=="before":return
    if mode=="scope":
        assert not record(p).get("hiveLimits")
        assert not ask(p,"empty")
        print("PASS revoke survives restart")
        return
    if zh:
        assert record(p) is None
        print("PASS removed server absent after restart")
        return
    assert ask(p,"restart")==[tool]
    panel(p)
    box=toggle(p)
    expect(box.get_by_label("read_weather",exact=True)).to_be_checked()
    shot(p,"restart")
    print("PASS restart preserved only selected tool")
def previous(p,root):
    assert record(p)
    assert not ask(p,"downgrade")
    panel(p)
    expect(button(server(p),"Tools & access")).to_have_count(0)
    shot(p,"rollback")
    print("PASS #150 reads library, no server tool exposed after downgrade")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("restart.png").is_file():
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
import demo
from http.server import ThreadingHTTPServer
from threading import Thread
with ThreadingHTTPServer(("127.0.0.1",0),demo.Server) as http:
    url="http://127.0.0.1:%d/mcp"%http.server_port
    Thread(target=http.serve_forever,daemon=True).start()
    try:cu.main()
    finally:http.shutdown()
