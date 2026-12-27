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
marker="Read your health skill without contacting any services."
observed=[]
intro=[]
def check_quiet(p):
    p.wait_for_timeout(1200)
    assert not intro, "Unrequested intro reached DSH"
    print("PASS no introductory DSH request for a newly created imported member")
class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        names=[t["function"]["name"] for t in req.get("tools",[])]
        messages=req["messages"]
        text=json.dumps(messages)
        if marker not in text and names and any(instruction in text for instruction in (
            "Keep reports concise", "You triage the user's email",
            "You review pull requests", "You keep the user up to date on the topics")):
            intro.append(True)
            print("Observed import request before any user prompt")
        delta=dict(role="assistant",content="Ready.")
        if marker in text and names:
            if messages[-1]["role"]=="tool":
                ok="Flag at-risk accounts" in str(messages[-1]["content"])
                print("DSH skill content",ok)
                observed.append(ok)
                delta["content"]="Skill received."
            elif "skill" in names and not observed:
                print("DSH instructions", "Keep reports concise" in text,
                    "catalog","weekly-health" in text)
                observed.append("Keep reports concise" in text and "weekly-health" in text)
                delta={"role":"assistant","tool_calls":[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                    function=dict(name="skill",arguments=json.dumps({"name":"weekly-health"})))]}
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

bundle=json.dumps(dict(format="grok-bot-export",version=1,bots=[
    dict(export_id="ada",name="Ada",title="Account manager",instructions="Keep reports concise.",
        memories=["Review every Monday."],apps=[dict(name="Gmail")],
        skills=[dict(name="Weekly Health",description="Prepare a weekly review.",instructions="Flag at-risk accounts.")],
        routines=[dict(name="Weekly report",instruction="Prepare a report.",trigger="schedule",schedule_cron="0 8 * * 1",timezone="UTC")],
        workspace_files=[dict(path="docs/runbook.md",content="Check alerts.")]),
    dict(export_id="ben",name="Ben",instructions="Check the draft."),
    dict(export_id="finch",name="Finch",instructions="Keep notes.")],
    groups=[dict(name="Ops Team",members=["ada","ben"])]),indent=2)

def first(p,root):
    setup(p)
    tap(p,"新建" if zh else "New…")
    click(p,p.get_by_text("新建 Bot" if zh else "Create new Bot",exact=True))
    expect(p.locator(".bt-create-go")).to_be_visible()
    p.wait_for_timeout(550)
    if mode=="before":
        expect(btn(p,"Import Bots")).to_have_count(0)
        shot(p,"before")
        print("BEFORE #146 templates only")
        return
    tap(p,"导入 Bot" if zh else "Import Bots")
    field=p.locator(".hv-import textarea")
    expect(field).to_be_visible()
    if mode=="file":
        click(p,p.locator(".hv-import .bt-sel").first)
        click(p,p.get_by_text("Rakazo",exact=True).last)
        exported=dict(version=1,bot=dict(name="Wren",description="Writing",instructions="Be concise."),memory=[],
            routines=[dict(name="Daily draft",prompt="Draft.",crons=["0 9 * * 1","0 17 * * 1"],timezone="UTC")])
        p.locator(".hv-import input[type=file]").first.set_input_files(dict(name="wren.json",mimeType="application/json",
            buffer=json.dumps(exported).encode()))
        expect(p.locator(".hv-import-list")).to_contain_text("Daily draft")
        expect(p.locator(".hv-import-list")).to_contain_text("09:00 UTC")
        expect(p.locator(".hv-import-list")).to_contain_text("17:00 UTC")
        shot(p,"file")
        tap(p,"Import (1)")
        expect(p.locator(".hv-import")).to_contain_text("Imported")
        assert len(tasks(p))==2 and all(t["status"]=="paused" for t in tasks(p))
        print("PASS Rakazo file input, two cron expressions, both paused")
        return
    if zh:
        p.set_viewport_size(dict(width=390,height=844))
        p.emulate_media(reduced_motion="reduce")
        field.fill('{"format":')
        tap(p,"预览")
        expect(p.locator(".hv-import [role=status]")).to_contain_text("找不到")
        shot(p,"invalid")
        assert len(bots(p))==1
        field.fill(json.dumps(dict(format="grok-bot-export",version=1,bots=[dict(name="青禾",instructions="只整理当天的记录。")]),ensure_ascii=False))
        tap(p,"预览")
        expect(p.locator(".hv-import-list")).to_be_visible()
        click(p,p.locator(".hv-import summary"))
        shot(p,"narrow")
        assert p.locator(".hv-import").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
        tap(p,"导入 (1)")
        expect(p.locator(".hv-import")).to_contain_text("已导入")
        shot(p,"zh-done")
        return
    field.fill(bundle)
    shot(p,"paste")
    tap(p,"Preview")
    p.wait_for_timeout(600)
    shot(p,"preview")
    expect(p.locator(".hv-import-list")).to_be_visible()
    def box(name):return p.get_by_role("checkbox",name=name,exact=True)
    for name in ["weekly-health","docs/runbook.md","Ops Team"]:
        expect(box(name)).not_to_be_checked()
        click(p,box(name))
        expect(box(name)).to_be_checked()
    click(p,box("Finch"))
    shot(p,"groups")
    click(p,p.locator(".hv-import summary").first)
    shot(p,"review")
    assert len(bots(p))==1
    tap(p,"Import (2)")
    p.wait_for_timeout(1500)
    shot(p,"outcome")
    expect(p.locator(".hv-import")).to_contain_text("Imported",timeout=15000)
    verify(p,root)
    check_quiet(p)
    tap(p,"Open")
    expect(p.locator(".hv-import")).to_have_count(0)
    send(p,marker)
    expect(p.get_by_text("Skill received.",exact=True).last).to_be_visible(timeout=20000)
    assert observed==[True,True],observed
    shot(p,"skill")
    print("PASS explicit DSH invocation with imported instructions, skill name and content")

def verify(p,root):
    state=api(p,"state",since=0)
    assert {b["name"] for b in state["bots"]}=={"Lead","Ada","Ben"}
    ada=next(b for b in state["bots"] if b["name"]=="Ada")
    assert ada["capabilities"]==["weekly-health"] and "Keep reports concise." in ada["instructions"]
    assert len(state["rooms"])==1 and state["rooms"][0]["name"]=="Ops Team"
    assert set(state["rooms"][0]["members"])=={b["id"] for b in state["bots"] if b["name"]!="Lead"}
    queue=tasks(p)
    assert len(queue)==1 and queue[0]["status"]=="paused" and queue[0]["botId"]==ada["id"]
    path=Path(ada["workDir"])
    assert path.name.startswith("import-") and (path/"docs/runbook.md").read_text()=="Check alerts."
    assert "Review every Monday." in json.dumps(api(p,"memory-view",botId=ada["id"]))
    print("PASS Ada and Ben, exact group, private memory, document, skill and one paused task. Finch excluded.")

def again(p,root):
    if mode=="before":return
    if zh:
        assert {b["name"] for b in bots(p)}=={"Lead","青禾"}
        print("PASS invalid input recovery, Chinese narrow reduced motion and restart")
        return
    if mode=="file":
        assert len(tasks(p))==2 and all(t["status"]=="paused" for t in tasks(p))
        print("PASS two schedules survive restart")
        return
    verify(p,root)
    menu(p,"Ada","Edit Bot")
    card=p.locator(".hv-import-setup")
    expect(card).to_contain_text("Imported from Grok Bot")
    expect(card).to_contain_text("Gmail")
    expect(card).to_contain_text("weekly-health")
    card.scroll_into_view_if_needed()
    shot(p,"restart")
    tap(p,"Review tasks")
    expect(p.locator(".bt-task-title").filter(has_text="Weekly report").first).to_be_visible()
    shot(p,"paused")
    tap(p,"Resume task")
    expect(btn(p,"Pause task")).to_be_visible(timeout=9000)
    assert len(tasks(p))==1 and tasks(p)[0]["status"]=="active"
    tap(p,"Pause task")
    expect(btn(p,"Resume task")).to_be_visible()
    assert tasks(p)[0]["status"]=="paused"
    print("PASS setup and explicit DSH resume then pause")

def previous(p,root):
    state=api(p,"state",since=0)
    assert {b["name"] for b in state["bots"]}=={"Lead","Ada","Ben"}
    assert state["rooms"][0]["name"]=="Ops Team"
    assert len(tasks(p))==1 and tasks(p)[0]["status"]=="paused"
    print("PASS previous desktop reopens roster, group and suspended native DSH schedule.")
    shot(p,"rollback")
def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("restart.png").is_file():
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
