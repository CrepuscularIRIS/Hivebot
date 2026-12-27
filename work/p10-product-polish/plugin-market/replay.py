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
tool="skill"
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
                    function=dict(name=tool,arguments=json.dumps(pending.pop(0))))]
            elif last["role"]=="tool":delta["content"]="Skill loaded."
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
    if mode=="before" or (h.OUT/"restart.png").exists() and h.APP==old:
        expect(entry).to_have_count(0)
        return page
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
def first(p,root):
    global prompt
    setup(p,root)
    if mode=="conflict":
        api(p,"capability-save",name="docs",kind="skill",description="Keep",content="Original")
    box=market(p)
    if mode=="before":
        shot(p,"before")
        print("PASS #152 native plugin page without marketplace")
        return
    assert not library(p)
    shot(p,l("catalog" if mode=="main" else "baseline","zh-catalog"))
    search=box.get_by_role("searchbox")
    search.fill("hell wor" if zh else "mc serv")
    expect(box.locator(".bt-plg-tile")).to_have_count(1)
    tap(box,l("Preview","预览"))
    expect(box.locator(".hv-market-source")).to_contain_text("sha256:")
    assert not library(p)
    if zh:
        tap(box,"安装")
        expect(box).to_contain_text("已存入共享能力")
        assert set(library(p))=={"say-hello"}
        shot(p,"zh-installed")
        print("PASS Chinese preview, install and restart setup")
        return
    for name in ("Skills","MCP connector"):
        expect(box.get_by_label(name,exact=True)).to_be_checked()
    shot(p,"preview" if mode=="main" else "both")
    tap(box,"Install")
    if mode=="conflict":
        expect(box).to_contain_text("Nothing was replaced")
        assert not library(p)
        shot(p,"conflict")
        click(p,box.get_by_label("MCP connector",exact=True))
        tap(box,"Install")
        expect(box).to_contain_text("Saved to Shared capabilities")
        assert set(library(p))=={"search-docs"}
        print("PASS conflict atomic, retry installs only selected skill")
        return
    expect(box).to_contain_text("Saved to Shared capabilities")
    installed=library(p)
    assert set(installed)=={"search-docs","docs"}
    bot=api(p,"state",since=0)["bots"][0]
    assert not set(bot.get("capabilities",[])+bot.get("packs",[])).intersection(installed)
    assert not installed["docs"].get("hiveLimits")
    shot(p,"installed")
    click(p,box.locator(".bt-plg-main").first)
    click(p,box.get_by_label("MCP connector",exact=True))
    tap(box,"Save changes")
    expect(box).to_contain_text("Saved to Shared capabilities")
    assert set(library(p))=={"search-docs"}
    print("PASS both parts initially inactive, removed only the connector")
    h.close(p)
    api(p,"bot-capability",botId=bot["id"],name="search-docs",attached=True,mode="always")
    p.wait_for_timeout(1100)
    prompt="Load the search-docs skill instructions without using a server."
    pending.append(dict(name="search-docs"))
    send(p,prompt)
    expect(p.get_by_text("Skill loaded.",exact=True).last).to_be_visible(timeout=22000)
    assert not pending and "Read relevant results" in answers[-1]
    shot(p,"loaded")
    print("PASS DSH skill returned upstream instructions after explicit assignment")
def again(p,root):
    if mode=="before":return
    assert set(library(p))==({"say-hello"} if zh else {"search-docs"})
    if mode=="conflict":
        data=api(p,"state",since=0)["capabilities"]
        assert next(i for i in data if i["name"]=="docs")["content"]=="Original"
        print("PASS original content survives restart")
        return
    box=market(p)
    tap(box,l("Installed · 1","已安装 · 1"))
    expect(box).to_contain_text("say-hello" if zh else "search-docs")
    tap(box,l("Remove","移除"))
    shot(p,l("confirm","zh-confirm"))
    tap(box,l("Confirm removal","确认移除"))
    expect(box).to_contain_text(l("Removed from Shared capabilities","已从共享能力移除"))
    assert not library(p)
    bot=api(p,"state",since=0)["bots"][0]
    assert "search-docs" not in bot.get("capabilities",[])
    shot(p,l("restart","zh-removed"))
    print("PASS persisted independent parts, confirmed removal, attachments cleared")
def previous(p,root):
    assert not library(p)
    market(p)
    shot(p,"rollback")
    print("PASS #152 opens previous profile after removal")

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
