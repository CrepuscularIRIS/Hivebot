"""Run via inbox/replay.sh, inside the protected pair of X servers."""
import json
from pathlib import Path
import sys
from threading import Lock
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
prompt="Create a QA bot named Finch."
issued=set()
lock=Lock()
def decide(req):
    history=json.dumps(req["messages"],ensure_ascii=False)
    names=[tool["function"]["name"] for tool in req.get("tools",[])]
    if "create_bot" in names and prompt in history and not issued:
        print("Chief model requested create_bot")
        issued.add(prompt)
        return "create_bot",dict(name="Finch",role="QA",instructions="Check installation notes only.")
    return None,"Ready."


class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock: op,data=decide(req)
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        delta={"role":"assistant"}
        if op:
            delta["tool_calls"]=[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                function=dict(name=op,arguments=json.dumps(data)))]
        else: delta["content"]=data
        for obj,reason in [(delta,None),({},"tool_calls" if op else "stop")]:
            msg=dict(id="chatcmpl-create",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def bots(p):
    return api(p,"state",since=0)["bots"]

def btn(p,label):
    return p.get_by_role("button",name=label,exact=True)

def open_form(p):
    click(p,btn(p,"New…").first)
    click(p,p.get_by_text("Create new Bot",exact=True))
    expect(p.locator(".bt-create-go")).to_be_visible()
    p.wait_for_timeout(600)

def export(p,root,name,stage,cancel=False):
    from PIL import Image
    session=p.context.browser.new_browser_cdp_session()
    session.send("Browser.setDownloadBehavior",{"behavior":"default"})
    session.detach()
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    dest=folder/name
    click(p,p.locator(".bt-create-pop"),"right")
    action=p.get_by_role("menuitem",name="Download avatar")
    expect(action).to_be_visible()
    h.shot(p,stage+"-menu")
    click(p,action)
    save=btn(p,"Save")
    expect(save).to_be_visible(timeout=8000)
    fields=[f for f in p.locator("input").all() if f.is_visible()]
    assert any(f.input_value()==name for f in fields)
    path=next(f for f in fields if f.input_value().startswith("/"))
    if cancel:
        missing=folder/"missing"
        path.fill(str(missing))
        if mode!="oldpath":expect(save).to_be_disabled()
        click(p,btn(p,"Go"))
        expect(p.get_by_text("This folder does not exist.",exact=True)).to_be_visible()
        h.shot(p,"missing")
        filename=next(f for f in fields if f.input_value()==name)
        if mode=="oldpath":click(p,save)
        else:filename.press("Enter")
        p.wait_for_timeout(600)
        if mode=="oldpath":
            expect(save).not_to_be_visible()
            for _ in range(60):
                files=list(root.parents[1].rglob(name))
                if files:break
                p.wait_for_timeout(100)
            assert len(files)==1 and files[0].parent!=missing
            print("BEFORE invalid folder followed by Save wrote to",files[0].relative_to(root.parents[1]))
            return
        expect(save).to_be_disabled()
        expect(btn(p,"New folder")).to_be_disabled()
        # Electron stages a file privately while the picker is open.
        files=list(root.parents[1].rglob(name))
        assert all(f.parent.parent.name=="downloading" for f in files),files
        print("PASS invalid directory and Enter do not write to previous path")
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,btn(p,"Go"))
    expect(path).to_have_value(str(folder))
    expect(p.get_by_text("This folder does not exist.",exact=True)).to_have_count(0)
    expect(save).to_be_enabled()
    h.shot(p,stage+"-picker")
    click(p,btn(p,"Cancel") if cancel else save)
    expect(save).not_to_be_visible()
    if cancel:
        for _ in range(40):
            if not list(root.parents[1].rglob(name)):break
            p.wait_for_timeout(100)
        assert not list(root.parents[1].rglob(name))
        print("PASS cancelled export, staging cleared, no file")
        return
    for _ in range(60):
        if dest.exists() and dest.stat().st_size:break
        p.wait_for_timeout(100)
    with Image.open(dest) as im:
        print("Saved",name,im.format,im.size)
        assert im.format=="PNG" and im.size==(512,512)
        assert im.convert('RGBA').getextrema()[3]==(0,255)
        im.save(h.OUT/"avatar.png")
    print("PASS actual native avatar PNG includes opaque and transparent pixels")

def identity(p):
    return (p.locator(".bt-create-pop .bt-mark").get_attribute("data-shape"),
            p.locator(".bt-color[aria-pressed=true]").get_attribute("title"))

def test_create(p,root,field,create):
    expect(create).to_be_disabled()
    field.fill("   ")
    field.press("Enter")
    expect(create).to_be_disabled()
    assert len(bots(p))==2
    field.fill(" FINCH ")
    expect(create).to_be_disabled()
    expect(p.locator(".bt-create-card .bt-danger")).to_contain_text("already exists")
    h.shot(p,"duplicate")
    field.fill("Invalid@name")
    expect(create).to_be_disabled()
    field.fill("  River  ")
    expect(create).to_be_enabled()
    start=identity(p)
    click(p,btn(p,"Shuffle"))
    end=identity(p)
    print("Suggested",start,"shuffled",end)
    assert start[0]!=end[0] and start[1]!=end[1]
    click(p,p.locator(".bt-shape").nth(1))
    click(p,p.locator(".bt-color[title=Green]"))
    preview=identity(p)
    h.shot(p,"preview")
    export(p,root,"river-avatar.png","cancel",True)
    export(p,root,"river-avatar.png","save")
    label=p.locator('.bt-create-card input[aria-label="Label"]')
    label.fill("Research")
    p.locator(".bt-create-instructions").fill("Review the public release notes.")
    # Delay the first renderer request, then return an explicit rejection before
    # any write. The second request goes to the real desktop unchanged.
    p.evaluate("""() => {
      const send = window.fetch
      window.creates = []
      window.fetch = async function(resource, init) {
        if (typeof init?.body === 'string' && init.body.includes('create-bot')) {
          const request=JSON.parse(init.body)
          if (request.endpoint === 'create-bot') {
            window.creates.push(request.payload)
            if (window.creates.length === 1) {
              await new Promise(resolve => { window.release = resolve })
              return Response.json({ok:false,error:{code:'bot/invalid',message:'Test refusal',details:{}}})
            }
          }
        }
        return send.call(this, resource, init)
      }
    }""")
    field.press("Enter")
    expect(p.locator(".bt-create-card")).to_have_attribute("aria-busy","true")
    expect(field).to_be_disabled()
    expect(btn(p,"Back")).to_be_disabled()
    p.keyboard.press("Escape")
    p.keyboard.press("Enter")
    p.wait_for_timeout(420)
    expect(create).to_be_disabled()
    h.shot(p,"saving")
    assert p.evaluate("window.creates.length")==1 and len(bots(p))==2
    p.evaluate("window.release()")
    expect(p.locator(".bt-create-card [role=alert]").last).to_contain_text("Test refusal")
    expect(create).to_be_enabled()
    expect(field).to_have_value("  River  ")
    assert identity(p)==preview
    h.shot(p,"retry")
    click(p,create)
    expect(create).not_to_be_visible(timeout=12000)
    writes=p.evaluate("window.creates")
    assert len(writes)==2 and writes[0]==writes[1]
    p.wait_for_timeout(1250)
    final=record(p)
    assert final["avatar"]["shape"]==preview[0] and final["color"]==preview[1].lower()
    assert final["role"]=="Research" and final["model"]==h.MODEL
    assert final["instructions"]=="Review the public release notes."
    h.shot(p,"created")
    print("PASS blank, duplicate, invalid, held Escape and Enter, one failed request, identical retry, chosen avatar, role, instructions and model")

def record(p):
    roster=bots(p)
    assert sorted(b["name"] for b in roster)==["Finch","Lead","River"]
    result=next(b for b in roster if b["name"]=="River")
    print("River",result["avatar"]["shape"],result["color"],result.get("model"))
    return result


def long_list(p):
    for i in range(12):
        api(p,"create-bot",name="Helper "+str(i+1),role="Testing",instructions="Test only.")
    p.wait_for_timeout(1150)
    click(p,btn(p,"New…").first)
    expect(p.locator(".bt-option").filter(has_text="Helper")).to_have_count(12)
    for width,height in [(1320,860),(900,360)]:
        p.set_viewport_size({"width":width,"height":height})
        p.wait_for_timeout(620)
        scroll=p.locator(".bt-drop")
        scroll.evaluate("el=>el.scrollTop=el.scrollHeight")
        p.wait_for_timeout(500)
        last=p.locator(".bt-option").last
        expect(last).to_be_in_viewport(ratio=1)
        new=p.get_by_text("Create new Bot",exact=True)
        group=p.get_by_text("Create group chat",exact=True)
        h.shot(p,"list-"+str(width))
        if mode=="oldlist":
            expect(group).not_to_be_in_viewport()
            print("BEFORE",width,"create actions scrolled away")
        else:
            expect(new).to_be_in_viewport(ratio=1)
            expect(group).to_be_in_viewport(ratio=1)
            assert group.bounding_box()["y"]+group.bounding_box()["height"]<last.bounding_box()["y"]
            print("PASS",width,height,"creation actions and final member fully visible")
    if mode=="long":
        group.click()
        expect(p.get_by_placeholder("Choose the group admin")).to_be_visible()
        h.shot(p,"group")
        print("PASS group creation opened from scrolled roster")


def chinese(p):
    h.prefs(p,"General")
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    p.wait_for_timeout(1050)
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    h.close(p)
    click(p,btn(p,"新建").first)
    click(p,p.get_by_text("新建 Bot",exact=True))
    p.set_viewport_size({"width":390,"height":710})
    p.emulate_media(reduced_motion="reduce")
    p.wait_for_timeout(580)
    field=p.locator('.bt-create-card .bt-input').first
    field.fill("小河")
    field.evaluate("""node=>node.dispatchEvent(new KeyboardEvent("keydown",{
        key:"Enter",code:"Enter",isComposing:true,bubbles:true,cancelable:true}))""")
    expect(p.locator(".bt-create-go")).to_be_enabled()
    avatar=btn(p,"头像操作")
    # Press immediately, including the scroll that focusing the preview causes.
    avatar.press("Enter")
    p.wait_for_timeout(500)
    expect(avatar).to_have_attribute("aria-expanded","true")
    expect(p.get_by_role("menuitem",name="下载头像")).to_be_visible()
    h.shot(p,"zh")
    p.keyboard.press("Escape")
    expect(field).to_have_value("小河")
    p.wait_for_timeout(360)
    assert p.locator(".bt-create-card").evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    h.shot(p,"zh-closed")
    btn(p,"返回新对话").click()
    expect(field).to_have_count(0)
    assert len(bots(p))==1
    print("PASS 390px Chinese dark and reduced motion, IME event, keyboard menu and Escape, back without creation")

def first(p,root):
    appearance(p,"Dark" if mode=="zh" else "Light")
    lead=bots(p)[0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(900)
    if mode=="zh":
        chinese(p)
        return
    if mode in ("long","oldlist"):
        long_list(p)
        return
    if mode=="oldpath":
        open_form(p)
        p.locator('.bt-create-card input[aria-label="Name"]').fill("River")
        export(p,root,"river-avatar.png","cancel",True)
        return
    send(p,prompt)
    for _ in range(90):
        if len(bots(p))==2: break
        p.wait_for_timeout(180)
    print("Roster",[(b["name"],b.get("role"),b.get("color"),b.get("avatar",{}).get("shape"),b.get("model")) for b in bots(p)])
    assert issued and [b["name"] for b in bots(p)].count("Finch")==1
    p.wait_for_timeout(1200)
    h.shot(p,"chief")
    open_form(p)
    field=p.locator('.bt-create-card input[aria-label="Name"]')
    create=p.locator(".bt-create-go")
    if mode=="before":
        expect(create).to_be_enabled()
        h.shot(p,"empty")
        click(p,create)
        p.wait_for_timeout(1300)
        assert any(b["name"]=="New Bot" for b in bots(p))
        h.shot(p,"unintended")
        print("BEFORE empty name created New Bot")
        return

    test_create(p,root,field,create)
    assert not cu.errors,cu.errors

def again(p,root):
    if mode in ("before","long","oldlist","oldpath","zh"): return
    record(p)
    h.shot(p,"restart")
    print("PASS reopened both new bots after restart")

def previous(p,root):
    record(p)
    h.shot(p,"rollback")
    print("PASS #138 reopened both new bots after rollback")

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
