"""Human demonstration on one Xvfb, playback by DSH against the other Xvfb."""
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h

mode=sys.argv[3]
zh=mode=="zh"
goal="Weekly board check"
private="Field check"
lead=None
seen=[]
decide=cu.decide
cu.PROMPTS["create"]="Run taught skill: "+goal
def inspect(body):
    messages=body["messages"]
    last=messages[-1]
    text=str(last["content"])
    if mode=="direct":
        if body.get("tools") and last["role"]=="user" and "report guide" in text:
            seen.append(("Run taught skill: report guide" in text,"Click left button" in text))
        return None
    if body.get("tools") and last["role"]=="user" and cu.PROMPTS["create"] in text:
        assert "This is a safe test run." in text and "Ship demo" in text
        assert "Approval boundaries" in text and private not in text
        seen.append(True)
    return decide(body)
cu.decide=inspect

def btn(p,label):return p.get_by_role("button",name=label,exact=True).first
def tap(p,label):
    node=btn(p,label)
    expect(node).to_be_visible(timeout=9000)
    expect(node).to_be_enabled()
    click(node.page,node)
def shot(p,name):
    p.wait_for_timeout(500)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def tasks(root):
    return [t["title"] for t in json.loads((root/"board.json").read_text())["tasks"]]
def desk(p):
    click(p,p.get_by_text("电脑" if zh else "Computer",exact=True).first)
    expect(p.locator(".hv-launch")).to_be_visible()
    click(p,p.locator(".hv-launch"))
    expect(p.locator(".hv-screen")).to_be_visible()
def enter(p):
    tap(p,"示教技能" if zh else "Teach a task")
    expect(p.locator(".hv-teach-panel")).to_be_visible()
def state(p):return api(p,"state",since=0)
def lessons(p):return api(p,"hive-teach",op="list",botId=lead)

class DeskPoint:
    def __init__(self,p,x,y):
        self.screen=p.locator(".hv-screen")
        self.x,self.y=x,y
    def scroll_into_view_if_needed(self):
        self.screen.scroll_into_view_if_needed()
    def bounding_box(self):
        r=self.screen.bounding_box()
        return dict(x=r["x"]+self.x*r["width"]/960,y=r["y"]+self.y*r["height"]/600,width=0,height=0)

def first(p,root):
    global lead
    appearance(p,"Dark" if zh else "Light")
    lead=state(p)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(1000)
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
    if mode=="direct":
        def teach(op,**body):return api(p,"hive-teach",botId=lead,op=op,**body)
        record=teach("start",goal="report guide")
        teach("appendEvent",id=record["id"],input=dict(op="click",x=123,y=456))
        draft=teach("stop",id=record["id"])
        teach("save",id=draft["id"],revision=draft["revision"],name=draft["name"],playbook=draft["playbook"])
        for n,prompt in enumerate(["We discussed the report guide","Please use report guide today"]):
            field=p.locator(".dsb-composer textarea")
            field.fill(prompt)
            field.press("Enter")
            for _ in range(110):
                if len(seen)>n:break
                p.wait_for_timeout(100)
            p.wait_for_timeout(1700)
            print("Prompt and steps present",seen)
            assert seen[n]==(bool(n),bool(n))
        assert not state(p)["computer"]["enabled"] and not cu.RESULTS
        shot(p,"direct")
        print("PASS live local chat only expands explicit invocation with full skill name, no CU auto-enable")
        return
    if mode=="library":
        click(p,p.get_by_text("Computer",exact=True).first)
        click(p,p.locator(".hv-links").get_by_text("Skills",exact=True))
        node=p.locator('[data-tour="cap-add"]')
        expect(node).to_be_visible()
        click(node.page,node)
        form=p.locator("form.bt-task-form")
        click(p,form.get_by_label("Type",exact=True))
        click(p,p.get_by_role("option",name="Skill",exact=True))
        form.get_by_label("Name",exact=True).fill("weekly-note")
        form.get_by_label("Description",exact=True).fill("Summarize a board")
        form.locator("textarea").fill("Summarize open cards.")
        shot(p,"create")
        tap(form,"Add capability")
        row=p.locator(".bt-connector").filter(has_text="weekly-note")
        expect(row).to_contain_text("Summarize a board")
        tap(row,"Edit")
        expect(form.locator("textarea")).to_have_value("Summarize open cards.")
        form.locator("textarea").fill("Summarize all cards.")
        tap(form,"Save changes")
        expect(row).to_be_visible()
        shot(p,"library")
        assert not any(b.get("capabilities") and "weekly-note" in b["capabilities"] for b in state(p)["bots"])
        print("PASS native skill creation, list, inspection and update without implicit attachment")
        return
    desk(p)
    if mode=="before":
        expect(btn(p,"Teach a task")).to_have_count(0)
        shot(p,"before")
        print("BEFORE #147 control, screenshot and point, no teach button")
        return
    enter(p)
    p.get_by_label("目标" if zh else "Goal",exact=True).fill("演示看板" if zh else goal)
    expect(btn(p,"开始录制" if zh else "Start recording")).to_be_disabled()
    tap(p,"接管桌面" if zh else "Take control")
    shot(p,"zh-start" if zh else "goal")
    tap(p,"开始录制" if zh else "Start recording")
    expect(p.locator(".hv-teach-bar")).to_be_visible()
    expect(p.locator(".hv-teach-bar input[type=checkbox]")).to_be_checked()
    assert not state(p)["computer"]["enabled"]
    if zh:
        p.emulate_media(reduced_motion="reduce")
        shot(p,"zh-record")
        tap(p,"放弃")
        expect(p.locator(".hv-lamp")).to_have_text("仅查看")
        assert not lessons(p)
        enter(p)
        p.get_by_label("目标",exact=True).fill("检查桌面")
        tap(p,"接管桌面")
        tap(p,"开始录制")
        click(p,p.locator(".hv-screen"))
        p.keyboard.press("Shift+Escape")
        expect(p.locator(".hv-teach-panel")).to_contain_text("草稿")
        shot(p,"zh-release")
        assert len(lessons(p))==1 and not state(p)["computer"]["enabled"]
        print("PASS discard then guest Shift+Escape ends control, creates one draft, Bots off")
        return
    shot(p,"record")
    click(p,DeskPoint(p,872,46))
    field=p.locator(".hv-send input")
    field.fill(private)
    click(p,p.locator(".hv-send button"))
    p.locator(".hv-screen").focus()
    p.keyboard.press("Enter")
    p.wait_for_timeout(850)
    assert tasks(root)==[private],tasks(root)
    p.get_by_label("Checkpoint note",exact=True).fill("New card visible")
    tap(p,"Snapshot")
    if mode=="checkpoint":
        expect(p.locator(".hv-teach-bar")).to_contain_text("Snapshots 2")
        shot(p,"checkpoint")
        assert not lessons(p)
        print("PASS checkpoint hidden during capture, closing disposable app without pressing Stop")
        return
    shot(p,"snapshot")
    tap(p,"Stop recording")
    expect(p.locator(".hv-teach-panel")).to_contain_text("Draft")
    shot(p,"draft")
    original=lessons(p)[0]
    steps=original["playbook"]["steps"]
    assert "Click" in steps[0] and "[redacted input]" in steps[1] and "Return" in steps[2],steps
    assert "New card visible" in str(original["snapshots"]) and len(original["snapshots"])==3
    assert "New card visible" in original["playbook"]["howToCheck"]
    assert private not in json.dumps(original) and "png" not in str(original)
    assert "hiveLessons" not in json.dumps(state(p))
    print("PASS confirmed click, redacted text, Return, three snapshot fingerprints, no public roster copy")
    tap(p,"Edit")
    p.get_by_label("Steps",exact=True).fill('Click the New button on the board.\nType Ship demo.\nPress Return and export Markdown.')
    shot(p,"edit")
    tap(p,"Keep draft")
    expect(btn(p,"Undo edit")).to_be_visible()
    tap(p,"Undo edit")
    expect(p.locator(".hv-teach-panel")).to_contain_text("[redacted input]")
    tap(p,"Edit")
    p.get_by_label("Steps",exact=True).fill('Click the New button on the board.\nType Ship demo.\nPress Return and export Markdown.')
    tap(p,"Save skill")
    expect(btn(p,"Run skill")).to_be_visible()
    shot(p,"saved")
    assert lessons(p)[0]["status"]=="saved" and not state(p)["computer"]["enabled"]
    print("PASS undo restores original steps and save preserves edited steps with computer off")
    click(p,p.locator(".hv-x"))

def again(p,root):
    if mode in ("before","direct"):return
    if mode=="library":
        click(p,p.get_by_text("Computer",exact=True).first)
        click(p,p.locator(".hv-links").get_by_text("Skills",exact=True))
        row=p.locator(".bt-connector").filter(has_text="weekly-note")
        expect(row).to_be_visible()
        tap(row,"Edit")
        form=p.locator("form.bt-task-form")
        expect(form.locator("textarea")).to_have_value("Summarize all cards.")
        tap(form,"Cancel")
        tap(row,"Delete")
        tap(row,"Click again to delete.")
        expect(row).to_have_count(0)
        print("PASS native skill persisted, two-step removal")
        return
    rows=lessons(p)
    assert len(rows)==1
    if mode=="checkpoint":
        recovered=rows[0]
        assert recovered["status"]=="draft" and private not in str(recovered)
        assert "New card visible" in recovered["playbook"]["howToCheck"]
        assert "redacted input" in str(recovered["playbook"]["steps"])
        desk(p)
        enter(p)
        click(p,p.get_by_text(goal,exact=True).first)
        shot(p,"recovered")
        print("PASS restart without Stop restores a redacted draft with the annotated checkpoint")
        return
    if zh:
        assert rows[0]["status"]=="draft"
        print("PASS Chinese draft survives restart")
        return
    assert rows[0]["status"]=="saved" and "Ship demo" in str(rows[0]["playbook"])
    assert not state(p)["computer"]["enabled"]
    click(p,p.locator(".hv-computer"))
    click(p,p.get_by_label("Let Bots use the computer",exact=True).first)
    expect(p.locator(".hv-computer")).to_contain_text("Ready",timeout=12000)
    click(p,p.locator(".bt-set-row").filter(has_text="Lead").locator(".bt-level-pick").first)
    click(p,p.get_by_text("Foreground",exact=True).last)
    h.close(p)
    desk(p)
    enter(p)
    shot(p,"restart")
    click(p,p.get_by_text(goal,exact=True).first)
    tap(p,"Try it")
    expect(p.get_by_text("Allow Lead to use Hive Desk?",exact=True).first).to_be_visible(timeout=18000)
    assert tasks(root)==[private]
    shot(p,"approval")
    click(p,p.get_by_text("This time",exact=True).first)
    for _ in range(240):
        if cu.errors:raise cu.errors[0]
        if len(cu.RESULTS.get("create",[]))==6:break
        p.wait_for_timeout(130)
    assert seen==[True],seen
    assert [k for k,_ in cu.RESULTS["create"]]==["list_windows","get_window_state","click","type_text","press_key","hotkey"]
    assert sorted(tasks(root))==sorted([private,"Ship demo"]),tasks(root)
    assert len(list(root.glob("Hive-*.md")))==1
    assert state(p)["computer"]["bots"][lead]["apps"]=={}
    shot(p,"tested")
    print("PASS safe-test prompt, scoped one-time approval, six real DSH CU calls, new card and Markdown export")
    desk(p)
    enter(p)
    click(p,p.get_by_text(goal,exact=True).first)
    tap(p,"Remove")
    assert len(lessons(p))==1
    tap(p,"Confirm removal")
    expect(p.locator(".hv-teach-panel")).to_contain_text("Taught skills · 0")
    assert not lessons(p)
    shot(p,"removed")
    print("PASS removal needs confirmation")
def previous(p,root):
    assert sorted(tasks(root))==sorted([private,"Ship demo"])
    desk(p)
    expect(btn(p,"Teach a task")).to_have_count(0)
    shot(p,"rollback")
    print("PASS previous desktop opens board after local teaching")
def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("removed.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:h.APP=current
if mode=="main" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.exercise=checked(first)
cu.restart=checked(again)
cu.main()
