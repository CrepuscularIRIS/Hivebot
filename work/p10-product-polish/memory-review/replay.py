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
target=None
tool="suggest_team_learning"
first_text="周报标注采样日期。" if zh else "Include the survey date in the report."
edited="周报标注采样日期和站点。" if zh else "Include the survey date and station in the report."
second_text="报告使用旧版表格。" if zh else "Use last year's template."
third_text="Use SI units for distances."
seen=[]
pending=[]
answers=[]
prompt=""

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        names=[t["function"]["name"] for t in req.get("tools",[]) if t["function"]["name"]==tool]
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
                    function=dict(name=tool,arguments=json.dumps(dict(content=pending.pop(0)))))]
            else:delta["content"]="Checked "+prompt
        else:delta["content"]="Ready."
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-review",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def shot(p,name):
    p.wait_for_timeout(450)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def button(scope,name):return scope.get_by_role("button",name=name,exact=True).first
def drafts(p):return api(p,"hive-suggestions",op="list",botId=target)["suggestions"]
def memory(p):return [e["text"] for e in api(p,"memory-view",botId=target)["entries"]]
def ask(p,key,values=(),deny=False):
    global prompt
    prompt="Check case "+key
    pending.extend(values)
    seen.clear()
    send(p,prompt)
    done=p.get_by_text("Checked "+prompt,exact=True).last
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
def open_panel(p):
    click(p,p.get_by_text(l("Computer","电脑"),exact=True).first)
    click(p,p.locator(".hv-links").get_by_text(l("Memory","记忆"),exact=True))
    expect(p.locator(".bt-mem")).to_be_visible()
def setup(p,root):
    global target
    appearance(p,"Dark" if zh else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    api(p,"create-bot",name="Nova",role="Research",instructions="Propose general process improvements for review.",model=h.MODEL)
    p.wait_for_timeout(1100)
    target=next(b["id"] for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(1050)
        click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
    if mode=="main":
        assert not ask(p,"open")
        print("PASS public Bot has no suggestion tool")
    private=root.parents[1]/"private"
    private.mkdir(mode=0o700)
    api(p,"update-bot",id=target,private=True,workDir=str(private))
    p.wait_for_timeout(800)
    click(p,row(p,"Nova").first)
    expect(p.locator(".bt-pill")).to_contain_text("Nova")

def first(p,root):
    setup(p,root)
    if mode=="before":
        assert not ask(p,"before")
        open_panel(p)
        expect(p.locator(".hv-review-list")).to_have_count(0)
        shot(p,"before")
        print("PASS #149 private Bot lacks the DSH tool and review section")
        return
    if mode=="conflict":return conflict(p)
    exercise(p,root)

def section(p):return p.locator(".hv-review-list")
def item(p,text):return section(p).locator("li").filter(has_text=text)
def exercise(p,root):
    values=[first_text,second_text] if zh else [first_text,first_text,second_text,third_text]
    assert ask(p,"suggest",values)==[tool]
    expected=list(dict.fromkeys(values))
    fresh=drafts(p)
    assert [s["content"] for s in fresh]==expected and not memory(p),(fresh,memory(p))
    print("PASS suggestions pending, creation order, no automatic memory writes",len(expected))
    open_panel(p)
    expect(section(p).locator("li")).to_have_count(len(expected))
    shot(p,"pending")
    entry=item(p,first_text)
    click(p,button(entry,l("Edit","编辑")))
    field=section(p).locator("textarea")
    expect(field).to_have_value(first_text)
    field.fill("x"*301)
    expect(button(section(p),l("Approve","批准"))).to_be_disabled()
    click(p,button(section(p),l("Cancel","取消")))
    click(p,button(entry,l("Edit","编辑")))
    expect(field).to_have_value(first_text)
    field.fill(edited)
    shot(p,"edit")
    click(p,button(section(p),l("Approve","批准")))
    expect(field).not_to_be_visible()
    assert memory(p)==[edited]
    try:api(p,"hive-suggestions",botId=target,op="review",suggestionId=fresh[0]["id"],decision="reject")
    except ValueError:pass
    else:raise AssertionError("double review accepted")
    click(p,button(item(p,second_text),l("Reject","拒绝")))
    expect(section(p).locator("li")).to_have_count(len(expected)-2)
    assert memory(p)==[edited]
    shot(p,"rejected")
    print("PASS edit, cancel, length limit, approve, stale decision refused, reject without write")
def conflict(p):
    long="Check the field guide. "*16
    assert ask(p,"conflict",[long,first_text])==[tool]
    one,two=drafts(p)
    open_panel(p)
    expect(section(p).locator("li")).to_have_count(2)
    longrow=section(p).locator("li").first
    expect(button(longrow,"Approve")).to_be_disabled()
    shot(p,"limit")
    click(p,button(longrow,"Edit"))
    field=section(p).locator("textarea")
    field.fill("Use the published field guide.")
    # Another reviewer has already settled the same item.
    api(p,"hive-suggestions",botId=target,op="review",suggestionId=one["id"],decision="reject")
    click(p,button(longrow,"Approve"))
    expect(section(p).get_by_role("alert")).to_be_visible()
    expect(field).to_have_value("Use the published field guide.")
    assert not memory(p)
    shot(p,"conflict")
    click(p,button(section(p),"Refresh"))
    expect(section(p).locator("li")).to_have_count(1)
    expect(field).not_to_be_visible()
    click(p,button(section(p),"Reject"))
    expect(section(p).locator("li")).to_have_count(0)
    assert not drafts(p) and not memory(p)
    print("PASS long proposal requires edit, stale decision retains draft, refresh, reject, no memory written")
def again(p,root):
    if mode=="before":return
    if mode=="conflict":
        assert not drafts(p) and not memory(p)
        print("PASS rejections durable")
        return
    assert memory(p)==[edited]
    if zh:
        assert not drafts(p)
        print("PASS restart, rejected suggestion absent")
        return
    assert [s["content"] for s in drafts(p)]==[third_text]
    click(p,row(p,"Nova").first)
    open_panel(p)
    expect(item(p,third_text)).to_be_visible()
    shot(p,"restart")
    click(p,button(item(p,third_text),"Approve"))
    expect(section(p).locator("li")).to_have_count(0)
    assert set(memory(p))=={edited,third_text} and not drafts(p)
    click(p,p.locator(".bt-mem-head [aria-haspopup=menu]"))
    click(p,p.locator(".bt-mem-menu button").first)
    expect(p.locator(".bt-mem-entry")).to_have_count(2)
    shot(p,"saved")
    print("PASS pending suggestion survived restart, original approval, only approved contents saved")
def previous(p,root):
    assert set(memory(p))=={edited,third_text}
    click(p,row(p,"Nova").first)
    open_panel(p)
    click(p,p.locator(".bt-mem-head [aria-haspopup=menu]"))
    click(p,p.locator(".bt-mem-menu button").first)
    expect(p.locator(".bt-mem-entry")).to_have_count(2)
    shot(p,"rollback")
    print("PASS #149 reads both approved notes after rollback")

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
