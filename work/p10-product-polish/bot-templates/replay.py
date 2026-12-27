"""Real DS-Bot desktop, temporary team, scripted model with one native skill call."""
import json
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send
from inbox import menu,row

mode=sys.argv[3]
zh=mode=="zh"
marker="Read your briefing skill without contacting any services."
observed=[]
intro=[]
def check_quiet(p):
    p.wait_for_timeout(1200)
    assert not intro, "Unrequested intro reached DSH"
    print("PASS no introductory DSH request for a newly created template member")
class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        names=[t["function"]["name"] for t in req.get("tools",[])]
        messages=req["messages"]
        text=json.dumps(messages)
        if marker not in text and names and any(instruction in text for instruction in (
            "You write the user's morning briefing", "You triage the user's email",
            "You review pull requests", "You keep the user up to date on the topics")):
            intro.append(True)
            print("Observed template request before any user prompt")
        delta=dict(role="assistant",content="Ready.")
        if marker in text and names:
            if messages[-1]["role"]=="tool":
                ok="Calendar: list today's events" in str(messages[-1]["content"])
                print("DSH skill content",ok)
                observed.append(ok)
                delta["content"]="Skill received."
            elif "skill" in names and not observed:
                print("DSH instructions", "You write the user's morning briefing" in text,
                    "catalog","morning-briefing" in text)
                observed.append("You write the user's morning briefing" in text and "morning-briefing" in text)
                delta={"role":"assistant","tool_calls":[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                    function=dict(name="skill",arguments=json.dumps({"name":"morning-briefing"})))]}
            else:
                print("DSH skill available", "skill" in names)
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-templates",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def btn(p,name): return p.get_by_role("button",name=name,exact=True).first
def tap(p,name):
    key=btn(p,name)
    expect(key).to_be_visible(timeout=12000)
    click(p,key)
def shot(p,name):
    p.wait_for_timeout(550)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def bots(p):return api(p,"state",since=0)["bots"]
def tasks(p):return api(p,"schedules")["tasks"]
def listing(p):return api(p,"bot-templates",zh=zh)
def picker(p):
    tap(p,"新建" if zh else "New…")
    click(p,p.get_by_text("新建 Bot" if zh else "Create new Bot",exact=True))
    expect(p.locator(".bt-create-go")).to_be_visible()
    p.wait_for_timeout(600)
    tap(p,"Bot 模板" if zh else "Bot templates")
    expect(p.locator(".hv-t-option")).to_have_count(4)
def rejected(p,**body):
    try:api(p,"create-bot",**body)
    except ValueError as e:
        print("Rejected",str(e)[:140])
        return
    raise AssertionError("invalid create accepted")
def payload(template):
    return {k:template[k] for k in ("id","version","skill","reuse")}
def setup(p):
    appearance(p,"Dark" if zh else "Light")
    lead=bots(p)[0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(1200)
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(1050)
        click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
def first(p,root):
    setup(p)
    templates=listing(p)
    print("Reviewed",[(t["name"],t["skill"]) for t in templates])
    assert len(templates)==4 and not any(t["botId"] for t in templates)
    if mode=="before":
        api(p,"create-bot",name="Dawn",model=h.MODEL,template=payload(templates[0]))
        for _ in range(60):
            if intro:break
            p.wait_for_timeout(200)
        assert intro
        print("BEFORE template starts a model turn at creation")
        return
    if mode=="batch":
        return batch(p,templates)
    picker(p)
    if zh:
        p.set_viewport_size(dict(width=390,height=844))
        p.emulate_media(reduced_motion="reduce")
        shot(p,"zh-list")
        tap(p,"收件箱整理")
        expect(p.locator(".hv-t-detail")).to_contain_text("08:00")
        shot(p,"narrow")
        assert p.locator(".hv-templates").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
        tap(p,"使用模板")
        click(p,p.locator(".bt-create-go"))
        expect(p.locator(".bt-create-go")).to_have_count(0)
        check_quiet(p)
        return
    item=btn(p,"Morning briefing")
    expect(item).to_have_accessible_description("Your day at a glance, every weekday morning")
    expect(item).to_contain_text("Needs you")
    btn(p,"Bot templates").focus()
    p.keyboard.press("Tab")
    expect(item).to_be_focused()
    shot(p,"list")
    tap(p,"Morning briefing")
    expect(p.locator(".hv-t-detail").get_by_role("heading",name="Morning briefing")).to_be_visible()
    expect(p.locator(".hv-t-detail")).to_contain_text("Design review")
    shot(p,"sample")
    click(p,p.locator(".hv-t-detail summary").nth(1))
    shot(p,"skill")
    tap(p,"Use template")
    field=p.locator('.bt-create-card input[aria-label="Name"]')
    expect(field).to_have_value("Morning briefing")
    field.fill("Lead")
    expect(p.locator(".bt-create-go")).to_be_disabled()
    shot(p,"clash")
    field.fill("Dawn")
    click(p,p.locator(".bt-create-go"))
    expect(p.locator(".bt-create-go")).to_have_count(0,timeout=15000)
    p.wait_for_timeout(1800)
    verify(p)
    expect(p.locator(".hv-t-setup")).to_contain_text("Morning briefing")
    shot(p,"created")
    check_quiet(p)
    send(p,marker)
    expect(p.get_by_text("Skill received.",exact=True).last).to_be_visible(timeout=20000)
    assert observed==[True,True],observed
    shot(p,"invoked")
    print("PASS native DSH catalog, instructions and full skill result")
    picker(p)
    tap(p,"Morning briefing")
    click(p,btn(p.locator(".hv-t-detail"),"Open"))
    expect(p.locator(".bt-create-go")).to_have_count(0)
    verify(p)
    print("PASS Open reuses existing bot and paused task")
def verify(p):
    assert len(bots(p))==2
    bot=next(b for b in bots(p) if b["name"]=="Dawn")
    assert bot["id"]==listing(p)[0]["botId"] and "morning-briefing" in bot["capabilities"]
    assert "morning briefing" in bot["instructions"]
    queue=tasks(p)
    assert len(queue)==1 and queue[0]["status"]=="paused" and queue[0]["botId"]==bot["id"],queue
    print("PASS Dawn + skill + paused",queue[0]["expression"])
def again(p,root):
    if mode=="before":return
    p.wait_for_timeout(850)
    check_quiet(p)
    if mode=="zh":
        assert len(bots(p))==2 and listing(p)[1]["botId"]
        assert len(tasks(p))==1 and tasks(p)[0]["status"]=="paused"
        print("PASS Chinese narrow reduced motion, inbox schedule paused after restart")
        return
    if mode=="batch":
        assert len(bots(p))==5 and len(tasks(p))==4
        print("PASS all four templates survive restart")
        return
    verify(p)
    menu(p,"Dawn","Edit Bot")
    card=p.locator(".hv-t-setup")
    expect(card).to_be_visible()
    card.scroll_into_view_if_needed()
    shot(p,"restart")
    tap(p,"Review tasks")
    expect(p.locator(".bt-task-title").filter(has_text="Morning briefing").first).to_be_visible()
    shot(p,"paused")
    tap(p,"Resume task")
    expect(btn(p,"Pause task")).to_be_visible(timeout=9000)
    task=tasks(p)
    assert len(task)==1 and task[0]["status"]=="active" and task[0]["id"].startswith("schedule-")
    shot(p,"started")
    tap(p,"Pause task")
    expect(btn(p,"Resume task")).to_be_visible()
    assert tasks(p)[0]["status"]=="paused"
    print("PASS intentional resume hands off exactly once to live DSH, paused again")
def previous(p,root):
    assert any(b["name"]=="Dawn" for b in bots(p))
    assert len(tasks(p))==1 and tasks(p)[0]["status"]=="paused"
    picker_button=btn(p,"Bot templates")
    tap(p,"New…")
    click(p,p.get_by_text("Create new Bot",exact=True))
    expect(p.locator(".bt-create-go")).to_be_visible()
    expect(picker_button).to_have_count(0)
    shot(p,"rollback")
    print("PASS #145 opens team and native paused task without template picker")
def batch(p,templates):
    before=templates[0]
    rejected(p,name="Dawn",template={**payload(before),"version":0})
    rejected(p,name="Dawn",template={**payload(before),"id":"unapproved"})
    assert len(bots(p))==1 and not tasks(p)
    api(p,"capability-save",name="morning-briefing",kind="skill",description="Original",content="Preserve me")
    rejected(p,name="Dawn",template=payload(before))
    assert len(bots(p))==1 and not tasks(p)
    templates=listing(p)
    assert templates[0]["skill"]=="morning-briefing-2"
    assert "@morning-briefing-2" in templates[0]["routine"]["prompt"]
    for entry in templates:
        result=api(p,"create-bot",name=entry["name"],model=h.MODEL,template=payload(entry),instructions="Not approved")
        assert result["instructions"]==entry["instructions"] and result["description"]==entry["role"]
        assert result["capabilities"]==[entry["skill"]]
        again=api(p,"create-bot",name="Other",template=payload(entry))
        assert result["id"]==again["id"]
    assert len(bots(p))==5 and len(tasks(p))==4 and all(t["status"]=="paused" for t in tasks(p))
    print("PASS stale version, skill conflict and unknown id rejected, renamed skill, fixed instructions, duplicate retries, four paused tasks")
    queue=tasks(p)
    original=next(t for t in queue if t["title"]=="Morning briefing")
    assert "@morning-briefing-2" in original["prompt"]
    patch=dict(action="edit",id=original["id"],sessionId=original["sessionId"],updatedAt=original["updatedAt"])
    api(p,"hive-routine",**patch,title="Test morning")
    try:api(p,"hive-routine",**patch,title="Stale")
    except ValueError:pass
    else:raise AssertionError("stale update accepted")
    assert any(t["title"]=="Test morning" and t["status"]=="paused" for t in tasks(p))
    print("PASS paused template edit, previous version refused")
    check_quiet(p)
    shot(p,"all")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("started.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:h.APP=current
if mode=="main" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.Model=Model
cu.exercise=checked(first)
cu.restart=checked(again)
cu.main()
