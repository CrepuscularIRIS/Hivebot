"""Disposable desktop only. Drive native DS-Bot controls and observe actual DSH requests."""
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send
from inbox import menu,row

mode=sys.argv[3]
zh=mode=="zh"
def l(en,cn):return cn if zh else en
title="Review release checklist"
notes="Compare report <blue> & green"
parked="Parked item 9904"
target=None
seen=[]
pending=[]
answers=[]
prompt=""

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        names=[t["function"]["name"] for t in req.get("tools",[]) if t["function"]["name"].startswith("scratchpad_")]
        messages=req["messages"]
        active=req.get("tools") and prompt and prompt in json.dumps(messages)
        delta={"role":"assistant"}
        if active:
            text=json.dumps(messages,ensure_ascii=False)
            last=messages[-1]
            record=dict(tools=sorted(names),title=title in text,escaped="&lt;blue&gt; &amp; green" in text,
                parked=parked in text,section="<scratchpad_open>" in text,role=last["role"],
                completed="A user marked these tasks done" in text,after="AFTER-REVOKE-227" in text)
            print("DSH",prompt,record)
            seen.append(record)
            if last["role"]=="tool":
                answers.append(str(last["content"]))
                print("tool",answers[-1][:155])
            if pending and pending[0][0] in names:
                name,args=pending.pop(0)
                delta["tool_calls"]=[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                    function=dict(name=name,arguments=json.dumps(args)))]
            else:delta["content"]="Checked "+prompt
        else:delta["content"]="Ready."
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-open",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def shot(p,name):
    p.wait_for_timeout(430)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def button(scope,name):return scope.get_by_role("button",name=name,exact=True)
def pad(p):return p.locator(".hv-work")
def access(p):return pad(p).get_by_role("switch")
def open_panel(p,name="Nova"):
    if zh:
        click(p,row(p,name).first,"right")
        click(p,p.locator(".bt-menu").get_by_text("编辑 Bot",exact=True).first)
    else:menu(p,name,"Edit Bot")
    trigger=button(pad(p),l("Add open work","添加待办"))
    expect(trigger).to_be_enabled(timeout=12000)
    trigger.scroll_into_view_if_needed()
    p.wait_for_timeout(450)
def close_panel(p):
    h.close(p)
    if p.locator(".bt-settings-nav").is_visible():h.close(p)
    expect(pad(p)).to_have_count(0)
def press(p,name):click(p,button(pad(p),name))
def read(p):return api(p,"open-work",botId=target,op="list",input=dict(includeDone=True))
def line(p,text):return pad(p).locator(".hv-work-line").filter(has_text=text)
def begin(p,text,extra):
    press(p,l("Add open work","添加待办"))
    pad(p).locator("input").fill(text)
    pad(p).locator("textarea").fill(extra)
def save(p):
    press(p,l("Save","保存"))
    expect(pad(p).locator(".hv-work-editor")).to_have_count(0)
def ask(p,key,tools=(),approval=None):
    global prompt
    prompt="Check case "+key
    pending.extend(tools)
    seen.clear()
    send(p,prompt)
    if approval:
        deny=button(p,"Reject").first
        expect(deny).to_be_visible(timeout=20000)
        shot(p,"approval-"+key)
        click(p,deny if approval=="deny" else p.get_by_text("Allow once",exact=True).first)
    expect(p.get_by_text("Checked "+prompt,exact=True).last).to_be_visible(timeout=25000)
    assert seen and not pending,(seen,pending)
    return seen[0]
def setup(p):
    global target
    appearance(p,"Dark" if zh else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    api(p,"create-bot",name="Nova",role="Research",instructions="Keep the checklist.",model=h.MODEL)
    p.wait_for_timeout(1150)
    target=next(b["id"] for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(1050)
        click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
    click(p,row(p,"Nova").first)
    open_panel(p)
    expect(access(p)).to_have_attribute("aria-checked","false")
def seed(p):
    data=read(p)
    return api(p,"open-work",op="add",botId=target,input=dict(title="Draft "+str(len(data["items"]))),
        revision=data["revision"],mode=data["mode"])
def first(p,root):
    setup(p)
    begin(p,title,notes)
    shot(p,"draft")
    if mode=="main":
        held=[]
        def delay_create(route):
            body=route.request.post_data_json or {}
            if body.get("endpoint")=="open-work" and (body.get("payload") or {}).get("op")=="add":
                held.append(route)
            else:
                route.continue_()
        p.route("**/api/bot",delay_create)
        press(p,"Save")
        expect(button(pad(p),"Save")).to_be_disabled()
        pad(p).locator("input").fill(parked)
        pad(p).locator("textarea").fill("Hold until release")
        assert len(held)==1
        held.pop().continue_()
        expect(button(pad(p),"Save")).to_be_enabled()
        p.unroute("**/api/bot",delay_create)
        expect(pad(p).locator("input")).to_have_value(parked)
        expect(pad(p).locator("textarea")).to_have_value("Hold until release")
        print("PASS second title and notes survive pending create")
    else:
        save(p)
        begin(p,parked,"Hold until release")
    expect(line(p,title)).to_be_visible()
    click(p,pad(p).get_by_text(l("Parked","暂存"),exact=True))
    save(p)
    expect(line(p,parked)).to_be_visible()
    click(p,line(p,title).locator("summary"))
    expect(line(p,title)).to_contain_text(notes)
    shot(p,"items")
    if mode=="completed":
        click(p,access(p))
        expect(access(p)).to_have_attribute("aria-checked","true")
        click(p,line(p,title).get_by_role("checkbox"))
        expect(line(p,title)).to_have_count(0)
        close_panel(p)
        first=ask(p,"manual")
        assert first["completed"] and first["title"] and not first["escaped"] and not first["parked"],first
        print("PASS next user turn includes manual completion title only, parked title omitted")
        return
    if mode=="agent":
        close_panel(p)
        initial=ask(p,"off")
        assert not initial["section"] and not initial["title"] and not initial["tools"]
        open_panel(p)
        click(p,access(p))
        expect(access(p)).to_have_attribute("aria-checked","true")
        shot(p,"enabled")
        close_panel(p)
        start=ask(p,"enabled",[("scratchpad_list",{})])
        assert start["section"] and start["escaped"] and start["title"] and not start["parked"],start
        assert len(start["tools"])==4 and parked in answers[-1]
        print("PASS opt in, live escaped open context, parked title absent until list tool")
        click(p,p.locator(".bt-side").get_by_text("Lead",exact=True).first)
        expect(p.locator(".bt-pill")).to_contain_text("Lead")
        other=ask(p,"other")
        assert not other["tools"] and not other["title"] and not other["parked"]
        click(p,row(p,"Nova").first)
        task="Check team summary"
        ask(p,"add",[("scratchpad_add",{"title":task})],"allow")
        item=next(i for i in read(p)["items"] if i["title"]==task)
        ask(p,"deny",[("scratchpad_remove",{"itemId":item["id"]})],"deny")
        assert task in [i["title"] for i in read(p)["items"]]
        ask(p,"done",[("scratchpad_update",{"itemId":item["id"],"status":"done"})],"allow")
        assert next(i for i in read(p)["items"] if i["id"]==item["id"])["status"]=="done"
        ask(p,"delete",[("scratchpad_remove",{"itemId":item["id"]})],"allow")
        assert len(read(p)["items"])==2
        open_panel(p)
        click(p,access(p))
        expect(access(p)).to_have_attribute("aria-checked","false")
        begin(p,"AFTER-REVOKE-227","")
        save(p)
        close_panel(p)
        revoked=ask(p,"revoked")
        assert not revoked["tools"] and not revoked["after"]
        print("PASS Lead isolated, Nova add, deny delete, complete, remove, revoke. Prior messages remain in history.")
        return
    click(p,line(p,title).get_by_role("checkbox"))
    press(p,l("Completed (1)","已完成 (1)"))
    expect(line(p,title)).to_have_attribute("data-status","done")
    click(p,line(p,title).get_by_role("checkbox"))
    expect(line(p,title)).to_have_attribute("data-status","open")
    press(p,l("Edit","编辑")+" · "+title)
    pad(p).locator("textarea").fill("Confirm two approvals.")
    save(p)
    assert next(i for i in read(p)["items"] if i["title"]==title)["notes"]=="Confirm two approvals."
    if zh:
        p.set_viewport_size(dict(width=390,height=844))
        p.emulate_media(reduced_motion="reduce")
        pad(p).scroll_into_view_if_needed()
        shot(p,"narrow")
        assert pad(p).evaluate("el=>el.scrollWidth<=el.clientWidth+1")
        return
    begin(p,"Keep my draft","")
    for _ in range(5):seed(p)
    press(p,"Save")
    expect(pad(p).get_by_role("alert")).to_be_visible()
    expect(pad(p).locator("input")).to_have_value("Keep my draft")
    press(p,"Refresh open work")
    expect(pad(p).get_by_role("alert")).to_contain_text("list changed")
    shot(p,"conflict")
    press(p,"Cancel")
    if button(pad(p),"Show less").count():press(p,"Show less")
    expect(pad(p).locator(".hv-work-line")).to_have_count(5)
    press(p,"Show more")
    expect(pad(p).locator(".hv-work-line")).to_have_count(7)
    expect(pad(p).locator(".hv-work-line").last).to_have_attribute("data-status","parked")
    press(p,"Delete · "+parked)
    press(p,"Cancel")
    assert len(read(p)["items"])==7
    press(p,"Delete · "+parked)
    press(p,"Delete")
    assert len(read(p)["items"])==6
    click(p,pad(p).locator(".hv-work-toggle"))
    expect(pad(p).locator(".hv-work-toggle")).to_have_attribute("aria-expanded","false")
    shot(p,"folded")
    print("PASS add, notes, park, complete, reopen, edit, stale draft kept, 5 + 2 order, delete cancel and confirm, fold")
    close_panel(p)
def again(p,root):
    p.wait_for_timeout(800)
    if mode=="main":
        open_panel(p)
        toggle=pad(p).locator(".hv-work-toggle")
        expect(toggle).to_have_attribute("aria-expanded","false")
        expect(toggle).to_contain_text("6")
        press(p,"Add open work")
        expect(pad(p).locator("input")).to_be_visible()
        shot(p,"restart")
        print("PASS restart folded with six items, add unfolds")
    else:
        if mode=="completed":
            pad_state=read(p)
            assert pad_state["enabled"] and any(i["status"]=="done" for i in pad_state["items"])
            home=root.parents[1]
            assert home.name.startswith("hive-agent-")
            pads=[]
            for file in (home/".ds-bot").rglob("state.json"):
                data=json.loads(file.read_text())
                if isinstance(data,dict) and target in data.get("hiveOpenWork",{}):
                    pads.append(data["hiveOpenWork"][target])
            assert len(pads)==1 and any(i["status"]=="done" and not i.get("userCompletedAt") for i in pads[0]["items"])
            print("PASS successful turn cleared pending completion in persistent state, earlier chat history can remain")
            click(p,row(p,"Nova").first)
            ask(p,"followup")
            shot(p,"restart")
            print("PASS restart retained sharing and completed row")
            return
        assert not read(p)["enabled"] and len(read(p)["items"])==(3 if mode=="agent" else 2)
        shot(p,"restart")
        print("PASS restart kept",len(read(p)["items"]),"items with sharing off")
def previous(p,root):
    expect(row(p,"Nova")).to_have_count(1)
    menu(p,"Nova","Edit Bot")
    expect(pad(p)).to_have_count(0)
    expect(p.locator(".hv-instructions")).to_be_visible()
    shot(p,"rollback")
    print("PASS #144 reopens same profile, no Open work entry, instructions available")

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
cu.main()
