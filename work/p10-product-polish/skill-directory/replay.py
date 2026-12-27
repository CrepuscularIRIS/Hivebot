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
import re

pin="ed5775f18219387c9f31d97cae4e241a1c96ea2e"
source="https://github.com/elie222/rakazo@"+pin+"#.agents/skills/ui-design"
prompt="Load ui-design, then read its components reference."
answers=[]
mounts=[]

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages=req["messages"]
        names=[t["function"]["name"] for t in req.get("tools",[])]
        delta={"role":"assistant","content":"Ready."}
        if names and prompt in json.dumps(messages):
            last=messages[-1]
            def call(tool,**args):
                assert tool in names
                delta.pop("content")
                delta["tool_calls"]=[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                    function=dict(name=tool,arguments=json.dumps(args)))]
            if last["role"]=="tool":
                result=str(last["content"])
                answers.append(result)
                match=re.search(r"Base directory for this skill: ([^\n<]+)",result)
                if match and "Rakazo UI design" in result:
                    path=Path(match[1].strip())
                    assert path.name.startswith("hive-skill-") and path.is_dir()
                    mounts.append(path)
                    print("PASS skill returned resource base and original instructions")
                    call("read",file_path=str(path/"references/components.md"),limit=6)
                else:
                    ok="base-nova" in result
                    if ok:print("PASS DSH read references/components.md contains base-nova")
                    else:print("DSH read failed",result[:140])
                    delta["content"]="Components reference loaded." if ok else "Reference missing."
            else:call("skill",name="ui-design")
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
    p.wait_for_timeout(1100)
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(1050)
        click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
def market(p):
    if zh:
        click(p,p.locator(".bt-account").first)
        click(p,p.locator(".bt-menu").get_by_text("设置",exact=True))
        click(p,p.locator(".bt-settings-nav").get_by_text("插件",exact=True))
    else:h.prefs(p,"Plugins")
    page=p.locator(".bt-plugins-page")
    expect(page).to_be_visible(timeout=16000)
    entry=button(page,l("Plugin marketplace","插件市场"))
    click(p,entry)
    box=p.locator(".hv-market")
    expect(box.locator(".bt-plg-tile")).to_have_count(4,timeout=12000)
    return box
def library(p):
    return {i["name"]:i for i in api(p,"state",since=0)["capabilities"] if i.get("hivePackage")}
def tap(box,text):
    click(box.page,button(box,text))
def tile(box,name):
    return box.locator(".bt-plg-tile").filter(has_text=name).first

def skills(box):
    tap(box,l("Skills","技能"))
    return box.get_by_role("checkbox",name="skills.sh")
def inspect(p,root):
    setup(p,root)
    box=market(p)
    toggle=skills(box)
    if mode=="before":
        expect(toggle).to_have_count(0)
        shot(p,"before")
        print("PASS #153 Skills filter, no skills.sh search")
        return
    expect(toggle).not_to_be_checked()
    expect(box.locator(".bt-plg-tile")).to_have_count(3)
    if zh:
        field=box.get_by_role("searchbox")
        field.fill("react")
        expect(box).to_contain_text("没有匹配")
        shot(p,"offline")
        click(p,toggle)
        expect(box).to_contain_text("正在搜索")
        assert "没有匹配" not in box.inner_text()
        h.shot(p,"pending")
        result=box.locator(".hv-results")
        for attempt in range(3):
            expect(result.or_(box.locator(".hv-directory-error"))).to_be_visible(timeout=12000)
            if result.is_visible():break
            shot(p,"unavailable")
            tap(box,"重试")
        expect(result).to_be_visible(timeout=12000)
        repos=result.locator(".bt-plg-sub").all_inner_texts()
        assert 1<=len(repos)<=12 and len(set(r.lower() for r in repos))==len(repos)
        print("PASS public react search",len(repos),"unique repositories")
        shot(p,"results")
        field.fill("a")
        expect(result).to_have_count(0)
        tap(box,"全部")
        expect(skills(box)).not_to_be_checked()
        assert not library(p)
        print("PASS short term clears results, switching tabs disables sharing")
        return
    if mode=="browse":
        field=box.get_by_role("searchbox")
        click(p,toggle)
        field.fill("react")
        repo="vercel-labs/agent-skills"
        row=box.locator(".hv-results .bt-plg-tile").filter(has_text=repo)
        alert=box.locator(".hv-directory-error")
        for attempt in range(3):
            expect(row.or_(alert)).to_be_visible(timeout=12000)
            if row.is_visible():break
            shot(p,"retry")
            tap(box,"Retry")
            print("Directory unavailable, clicked Retry")
            expect(alert).to_have_count(0)
        expect(row).to_be_visible(timeout=12000)
        tap(row,"Preview")
        expect(box.locator(".hv-market-source")).to_contain_text(repo,timeout=44000)
        expect(box.get_by_label("Skills",exact=True)).to_be_checked()
        expect(box.get_by_label("MCP connector",exact=True)).to_have_count(0)
        assert not library(p)
        shot(p,"pack")
        summary=box.locator("summary").filter(has_text="Files").first
        click(p,summary)
        expect(box.locator("details[open] li").first).to_be_visible()
        expect(box.get_by_label("Skills",exact=True)).to_be_checked()
        shot(p,"expanded")
        print("PASS expanding file paths leaves component selection untouched")
        print("PASS repository from live directory opens skills-only preview",repo,box.locator(".hv-market-source").inner_text().splitlines()[1])
        return
    field=box.get_by_label("Repository URL")
    field.fill(source)
    click(p,box.locator("form button"))
    expect(box.locator(".hv-market-source")).to_contain_text(pin,timeout=48000)
    for name in ["references/components.md","references/visual-system.md"]:
        expect(box).to_contain_text(name)
    shot(p,"resources")
    assert not library(p)
    tap(box,"Install")
    expect(box).to_contain_text("Saved to Shared capabilities")
    installed=library(p)
    assert set(installed)=={"ui-design"} and "hiveResources" not in installed["ui-design"]
    bot=api(p,"state",since=0)["bots"][0]
    assert "ui-design" not in bot.get("capabilities",[])
    assert not list((root.parents[1]/"tmp").glob("hive-skill-*"))
    print("PASS pinned preview, both reference paths, no default access or temporary copies")
    shot(p,"installed")
    h.close(p)
    api(p,"bot-capability",botId=bot["id"],name="ui-design",attached=True,mode="always")
    p.wait_for_timeout(1100)
    send(p,prompt)
    expect(p.get_by_text("Components reference loaded.",exact=True).last).to_be_visible(timeout=30000)
    assert len(mounts)==1 and "base-nova" in answers[-1]
    shot(p,"read")
    print("PASS DSH read returned actual components reference")
def again(p,root):
    if mode in ("before","browse"):return
    if zh:
        expect(skills(market(p))).not_to_be_checked()
        print("PASS opt-in reset after restart")
        return
    assert set(library(p))=={"ui-design"}
    assert not mounts[0].exists()
    print("PASS previous directory gone after restart")
    send(p,prompt+" Again.")
    expect(p.get_by_text("Components reference loaded.",exact=True)).to_have_count(2,timeout=26000)
    assert len(mounts)==2 and mounts[0]!=mounts[1] and "base-nova" in answers[-1]
    shot(p,"restart")
    box=market(p)
    tap(box,"Installed · 1")
    tap(box,"Remove")
    tap(box,"Confirm removal")
    expect(box).to_contain_text("Removed from Shared capabilities")
    assert not library(p)
    for _ in range(50):
        if not mounts[-1].exists():break
        p.wait_for_timeout(100)
    assert not mounts[-1].exists()
    shot(p,"removed")
    print("PASS new resource base after restart, removal clears files and library")
def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if (h.OUT/"removed.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        def previous(p,root):
            assert not library(p)
            expect(skills(market(p))).to_have_count(0)
            shot(p,"rollback")
            print("PASS #153 opens profile after removal")
        try:desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:h.APP=current

if mode=="main" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.Model=Model
cu.exercise=checked(inspect)
cu.restart=checked(again)
cu.main()
