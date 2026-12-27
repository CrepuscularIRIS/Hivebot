"""Run with inbox/replay.sh only. Real DS-Bot desktop and temporary group."""
from pathlib import Path
import json
import re
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h
mode=sys.argv[3]
rid=None
tid=None
calls=[]
title="Draft the launch post"
new_title="Review the launch post"

def button(d,text):
    return d.get_by_role("button",name=text,exact=True)

def state(p):
    return api(p,"state",since=0)

def tasks(p,room=None):
    data=next(r for r in state(p)["rooms"] if r["id"]==(room or rid))
    return data.get("tasks",{})

def toggle(p,on):
    h.prefs(p,"General")
    sw=p.get_by_role("switch",name="Task board (Labs)",exact=True)
    expect(sw).to_have_attribute("aria-checked",str(not on).lower())
    sw.scroll_into_view_if_needed()
    p.wait_for_timeout(850)
    click(p,sw)
    expect(sw).to_have_attribute("aria-checked",str(on).lower())
    h.shot(p,"enabled" if on else "disabled")
    h.close(p)

def activity(p):
    p.locator(".hv-tabs").get_by_text("Activity",exact=True).click()
    p.wait_for_timeout(720)
    return button(p,"Open board").first

def panel(p):
    entry=activity(p)
    expect(entry).to_be_visible()
    click(p,entry)
    d=p.locator(".hv-tickets")
    expect(d).to_be_visible()
    p.wait_for_timeout(400)
    return d

def pick(p,d,name,choice):
    trigger=button(d,name)
    expect(trigger).to_be_enabled()
    trigger.click()
    p.get_by_role("option",name=choice,exact=True).last.click()
    expect(trigger).to_contain_text(choice)
    p.wait_for_timeout(260)

def make(p,d,name,priority="Urgent",dispatch=False):
    button(d,"New task").click()
    d.get_by_label("Title",exact=True).fill(name)
    d.get_by_label("Description",exact=True).fill("For the blog")
    pick(p,d,"Owner","Nova")
    pick(p,d,"Priority",priority)
    if not dispatch:
        d.get_by_role("checkbox").uncheck()
    if name==title:h.shot(p,"new")
    button(d,"Create").click()
    expect(d.get_by_text(name,exact=True)).to_be_visible(timeout=12000)
    return next(t for t in tasks(p).values() if t["goal"]==name)

def lane(d,k):
    return d.locator('[data-lane="'+k+'"]')

def chinese(p):
    h.prefs(p,"General")
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    p.wait_for_timeout(1050)
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    h.close(p)

def narrow(p,d):
    p.keyboard.press("Escape")
    expect(d).to_have_count(0)
    chinese(p)
    p.locator(".hv-tabs").get_by_text("动态",exact=True).click()
    button(p,"打开看板").first.click()
    d=p.locator(".hv-tickets")
    expect(d.get_by_text(title,exact=True)).to_be_visible()
    p.emulate_media(reduced_motion="reduce")
    p.set_viewport_size({"width":390,"height":844})
    p.wait_for_timeout(650)
    def width():
        return d.locator(".hv-ticket-body").evaluate("e=>[e.clientWidth,e.scrollWidth]")
    w=width()
    assert w[0]==w[1] and w[0]<=390,w
    h.shot(p,"narrow")
    d.get_by_text(title,exact=True).click()
    p.wait_for_timeout(500)
    h.shot(p,"narrow-detail")
    assert width()[0]==width()[1],width()
    pick(p,d,"状态 · "+title,"待审核")
    assert tasks(p)[tid]["status"]=="review"
    print("PASS Chinese dark, narrow, reduced motion, status via menu",w)

def conflict(p,d,root,lead,users):
    d.get_by_text(title,exact=True).click()
    d.get_by_label("Title",exact=True).fill("Do not overwrite")
    api(p,"task-cancel",roomId=rid,id=tid)
    button(d,"Save changes").click()
    expect(d.get_by_role("alert")).to_contain_text(re.compile("Could not confirm|Task changed"))
    assert tasks(p)[tid]["goal"]==title and tasks(p)[tid]["status"]=="cancelled"
    h.shot(p,"stale")
    p.keyboard.press("Escape")
    expect(button(d,"Discard and go back")).to_be_visible()
    button(d,"Discard and go back").click()
    expect(lane(d,"closed").get_by_text(title,exact=True)).to_be_visible()
    p.keyboard.press("Escape")
    expect(d).to_have_count(0)
    api(p,"create-room",name="Studio",members=[b["id"] for b in users],admin=lead,workDir=str(root),greet=False)
    p.wait_for_timeout(1400)
    d=panel(p)
    group=button(d,"Group")
    if "Studio" not in group.inner_text():pick(p,d,"Group","Studio")
    expect(d.get_by_text("No tasks here.",exact=True)).to_be_visible()
    expect(d.get_by_text(title,exact=True)).to_have_count(0)
    pick(p,d,"Group","Launch")
    expect(lane(d,"closed").get_by_text(title,exact=True)).to_be_visible()
    p.keyboard.press("Escape")
    p.locator(".hv-tabs").get_by_text("Chats",exact=True).click()
    p.locator(".bt-side .bt-row").filter(has=p.get_by_text("Launch",exact=True)).first.click()
    p.locator(".bt-pill").filter(has_text="Launch").first.click()
    entry=p.locator(".bt-tasks").get_by_role("button",name="Open board")
    entry.click()
    expect(lane(d,"closed").get_by_text(title,exact=True)).to_be_visible()
    expect(button(d,"Group")).to_have_count(0)
    h.shot(p,"group")
    print("PASS conflict with native cancellation, discard, group separation, details drawer")

def first(p,root):
    global rid,tid
    lead=state(p)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    api(p,"create-bot",name="Nova",role="Research",instructions="Follow the task request.",model=h.MODEL)
    p.wait_for_timeout(800)
    users=state(p)["bots"]
    api(p,"create-room",name="Launch",members=[b["id"] for b in users],admin=lead,workDir=str(root),greet=False)
    rid=state(p)["rooms"][0]["id"]
    p.wait_for_timeout(900)
    if mode=="zh":appearance(p,"Dark")
    expect(activity(p)).to_have_count(0)
    toggle(p,True)
    d=panel(p)
    expect(d.get_by_text("No tasks here.",exact=True)).to_be_visible()
    h.shot(p,"empty")
    t=make(p,d,title,dispatch=mode=="dispatch")
    tid=t["id"]
    print("DS group task",tid,t["status"],t["priority"])
    assert t["botId"]==next(b["id"] for b in users if b["name"]=="Nova")
    if mode=="guard":
        conflict(p,d,root,lead,users)
        return
    if mode=="zh":
        narrow(p,d)
        return
    if mode=="dispatch":
        check_dispatch(p,d)
        return
    expect(lane(d,"todo").get_by_text(title,exact=True)).to_be_visible()
    make(p,d,"Check the numbers","Normal")
    h.shot(p,"board")
    card=lane(d,"todo").locator(".hv-ticket-card").filter(has_text=title)
    p.evaluate("""()=>{window.moves=[]; for(const name of ['dragstart','dragover','drop','dragleave','dragend','mousedown','mouseup']){
        window.addEventListener(name,e=>{const row=[name,e.target.className,e.target.closest('[data-lane]')?.dataset.lane,e.defaultPrevented]
          if(e.type==='dragend'||e.type==='drop'||e.type==='dragleave'||e.clientY<355)
            row.push(e.clientX,e.clientY,e.dataTransfer?.dropEffect,document.querySelector('[data-lane=review]')?.getBoundingClientRect().top)
          if(JSON.stringify(row)!==JSON.stringify(window.moves.at(-1)))window.moves.push(row)},false)
    }}""")
    dest=lane(d,"review")
    click(p,card,drag_to=dest if mode=="edge" else dest.locator("h3"))
    print("drag",p.evaluate("window.moves"))
    expect(lane(d,"review").get_by_text(title,exact=True)).to_be_visible()
    assert tasks(p)[tid]["status"]=="review"
    h.shot(p,"moved")
    button(d,"Undo").click()
    expect(lane(d,"todo").get_by_text(title,exact=True)).to_be_visible()
    assert tasks(p)[tid]["boardPending"]
    print("PASS real drag and undo with original group task ID")
    if mode=="edge":
        print("PASS drop six pixels inside top edge")
        return
    button(d,"Table").click()
    pick(p,d,"Status · "+title,"Blocked")
    h.shot(p,"table")
    d.get_by_text(title,exact=True).click()
    d.get_by_label("Title",exact=True).fill(new_title)
    button(d,"Save changes").click()
    d.get_by_text(new_title,exact=True).click()
    d.get_by_label("Comment",exact=True).fill("Verify the links before release.")
    button(d,"Comment").click()
    expect(d.get_by_text("Verify the links before release.",exact=True)).to_be_visible()
    pick(p,d,"Priority","High")
    pick(p,d,"Owner","Lead")
    d.get_by_role("checkbox").uncheck()
    button(d,"Reassign").click()
    d.get_by_text(new_title,exact=True).click()
    h.shot(p,"detail")
    button(d,"Archive").click()
    expect(d.get_by_text(new_title,exact=True)).to_have_count(0)
    pick(p,d,"Show tasks","Archived")
    d.get_by_text(new_title,exact=True).click()
    button(d,"Restore").click()
    pick(p,d,"Show tasks","All tasks")
    button(d,"Status · "+new_title).click()
    p.get_by_role("option",name="Done",exact=True).last.click()
    d.get_by_label("Result summary").fill("Reviewed the post.")
    button(d,"Complete").click()
    expect(button(d,"Status · "+new_title)).to_contain_text("Done")
    final=tasks(p)[tid]
    assert final["botId"]==lead and final["result"]=="Reviewed the post." and final["priority"]=="high"
    assert len(final["notes"])==1 and "boardArchivedAt" not in final
    pick(p,d,"Show tasks","Open tasks")
    expect(d.get_by_text(new_title,exact=True)).to_have_count(0)
    h.shot(p,"open")
    print("PASS create, table, edit, note, priority, reassign, archive, restore, complete, open filter")

def again(p,root):
    if mode=="edge":
        assert tasks(p)[tid]["boardPending"] and not cu.errors,cu.errors
        print("PASS pending after restart")
        return
    if mode=="guard":
        assert tasks(p)[tid]["status"]=="cancelled" and not cu.errors,cu.errors
        print("PASS native cancellation persisted")
        return
    if mode=="zh":
        assert tasks(p)[tid]["status"]=="review" and not cu.errors,cu.errors
        print("PASS persisted narrow status")
        return
    d=panel(p)
    name=title if mode=="dispatch" else new_title
    expect(lane(d,"done").get_by_text(name,exact=True)).to_be_visible()
    assert tasks(p)[tid]["status"]=="done"
    h.shot(p,"restart")
    p.keyboard.press("Escape")
    expect(d).to_have_count(0)
    toggle(p,False)
    expect(activity(p)).to_have_count(0)
    assert not cu.errors,cu.errors
    print("PASS restart, same task and Labs off")

def previous(p,root):
    assert tasks(p)[tid]["result"]=="Reviewed the post."
    expect(activity(p)).to_have_count(0)
    h.shot(p,"rollback")
    print("PASS previous build reads same room tasks after rollback")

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
class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        content=json.dumps(req["messages"])
        names=[t["function"]["name"] for t in req.get("tools",[])]
        tool=next((n for n in names if n.endswith("group_task")),None)
        match=re.search(r"\[(t_[0-9a-f]{8})\] Draft the launch post",content)
        delta={"role":"assistant"}
        if match and tool and len(calls)<2:
            args=[dict(action="update",status="review",progress="Reviewing links"),
                  dict(action="complete",result="Launch post approved.")][len(calls)]
            args["id"]=match[1]
            calls.append(args)
            print("DSH",tool,args)
            delta["tool_calls"]=[dict(index=0,id="call_"+str(len(calls)),type="function",
                function=dict(name=tool,arguments=json.dumps(args)))]
        else:
            if match:print("group model",len(calls),tool)
            delta["content"]="Ready."
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-steps",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def check_dispatch(p,d):
    expect(lane(d,"done").get_by_text(title,exact=True)).to_be_visible(timeout=22000)
    assert len(calls)==2 and [c["id"] for c in calls]==[tid,tid]
    assert list(tasks(p))==[tid] and tasks(p)[tid]["result"]=="Launch post approved."
    d.get_by_text(title,exact=True).click()
    expect(d.get_by_text("Launch post approved.",exact=True)).to_be_visible()
    h.shot(p,"result")
    print("PASS dispatch to Nova in group, native group_task update and complete, one ID")

cu.Model=Model
cu.exercise=checked(first)
cu.restart=checked(again)
cu.main()
