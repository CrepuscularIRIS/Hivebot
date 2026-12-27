"""Only via inbox/replay.sh. Real DSH and tools, disposable loopback model."""
import json
from pathlib import Path
import sys
from threading import Event
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
prompt="Review the release files and present the checklist."
answer="Release checklist ready."
steps=[]
arrived=Event()
finish=Event()
calls=[]
class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        active=req.get("tools") and prompt in json.dumps(req["messages"])
        delta={"role":"assistant"}
        if active and len(calls)<len(steps):
            name,args=steps[len(calls)]
            assert name in [t["function"]["name"] for t in req["tools"]]
            calls.append(name)
            print("DSH request",len(calls),name)
            delta["tool_calls"]=[dict(index=0,id="call_"+str(len(calls)),type="function",
                function=dict(name=name,arguments=json.dumps(args)))]
        else:
            if active:
                arrived.set()
                if not finish.wait(45):print("fixture pause timed out")
            delta["content"]=answer if active else "Ready."
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-steps",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def chinese(p):
    h.prefs(p,"General")
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    p.wait_for_timeout(1050)
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    h.close(p)

zh=mode=="zh"
def label(en,cn):return cn if zh else en
def btn(scope,text):
    return scope.get_by_role("button",name=text,exact=True)
def shot(p,name):
    p.wait_for_timeout(500)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def card(p,n):
    return btn(p,label("File versions","文件版本")).nth(n)
def save(p,n):
    click(p,card(p,n))
    d=p.locator(".hv-artifacts")
    click(p,btn(d,label("Save current file","保存当前文件")))
    expect(d.get_by_role("status")).to_have_text(label("Saved on this device.","已保存在本机。"))
    return d
def exit_panel(p):
    p.keyboard.press("Escape")
    expect(p.locator(".hv-artifacts")).to_have_count(0)
def download(p,root,area,name,data):
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    p.context.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior",{"behavior":"default"})
    click(p,btn(area,"Download"))
    save=p.locator("button.dsb-card-btn").filter(has_text="Save")
    expect(save).to_be_visible(timeout=8500)
    path=next(f for f in p.locator("input").all() if f.is_visible() and f.input_value().startswith("/"))
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,btn(p,"Go"))
    expect(path).to_have_value(str(folder))
    click(p,save)
    expect(save).not_to_be_visible()
    for _ in range(80):
        if (folder/name).exists() and (folder/name).read_bytes()==data:break
        p.wait_for_timeout(100)
    assert (folder/name).read_bytes()==data,[f.name for f in folder.iterdir()]
    print("PASS original name and bytes",name,len(data))


def media(p,root):
    from PIL import Image, ImageDraw
    files=[]
    for name,color in [("first.png","#1477be"),("middle.txt",None),("last.png","#199162")]:
        path=root/name
        if color:
            image=Image.new("RGB",(280,105),color)
            draw=ImageDraw.Draw(image)
            draw.text((16,12),name,fill="white")
            draw.line([(18,83),(48,57),(132,66),(240,32)],fill="white",width=3)
            image.save(path)
        else:path.write_text("Skip me when paging through media.")
        files.append(dict(path=str(path),description=name))
    steps.append(("present",dict(files=files)))
    finish.set()
    send(p,prompt)
    expect(p.get_by_text(answer,exact=True)).to_be_visible(timeout=22000)
    expect(btn(p,"File versions · last.png")).to_be_visible()
    shot(p,"pictures")
    for name in ["first.png","middle.txt","last.png"]:
        click(p,btn(p,"File versions"+(" · "+name if name.endswith(".png") else "")))
        d=p.locator(".hv-artifacts")
        click(p,btn(d,"Save current file"))
        expect(d.get_by_role("status")).to_have_text("Saved on this device.")
        exit_panel(p)
    click(p,p.locator(".hv-tabs").get_by_text("Activity",exact=True))
    click(p,btn(p,"Saved files").first)
    expect(d.locator(".hv-artifact")).to_have_count(3)
    click(p,d.locator(".hv-artifact").filter(has_text="last.png"))
    expect(d.locator("img")).to_have_attribute("alt","last.png")
    click(p,btn(d,"Next media"))
    expect(d.locator("img")).to_have_attribute("alt","first.png")
    assert d.locator("img").evaluate("el=>el.naturalWidth") == 280
    shot(p,"gallery")
    click(p,btn(d,"Previous media"))
    expect(d.locator("img")).to_have_attribute("alt","last.png")
    click(p,btn(d,"Delete all versions"))
    click(p,btn(d,"Delete permanently"))
    expect(d.locator(".hv-artifact")).to_have_count(2)
    print("PASS image action, native previews, gallery skips text, return, single delete")
    exit_panel(p)

def first(p,root):
    appearance(p,"Dark" if zh else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(1000)
    if mode=="media":return media(p,root)
    if zh:chinese(p)
    file,items=root/"release.md",root/"notes.txt"
    file.write_text("## Release 1\n\nVerify installation.\nKeep original report.")
    items.write_text("Checklist for review")
    steps.append(("present",{"files":[{"path":str(file),"description":"Release checklist"},
        {"path":str(items),"description":"Notes"}]}))
    finish.set()
    send(p,prompt)
    expect(p.get_by_text(answer,exact=True)).to_be_visible(timeout=20000)
    assert calls==["present"]
    expect(card(p,1)).to_be_attached()
    shot(p,"delivery")
    d=save(p,0)
    expect(d.locator("pre")).to_contain_text("Release 1")
    exit_panel(p)
    file.write_text("## Release 2\n\nVerify restart.\nAdd rollback steps.")
    d=save(p,0)
    expect(d.locator("pre")).to_contain_text("Release 2")
    click(p,d.locator(".bt-sel").first)
    click(p,p.get_by_role("option").filter(has_text="v1").first)
    click(p,btn(d,label("Compare with latest","与最新版本对比")))
    expect(d.locator("pre")).to_have_count(2)
    expect(d.locator("pre").nth(0)).to_contain_text("Release 1")
    expect(d.locator("pre").nth(1)).to_contain_text("Release 2")
    shot(p,"compare")
    click(p,btn(d,label("Restore copy","恢复副本")))
    click(p,btn(d,label("Restore","恢复")))
    expect(d.locator(".bt-sel").first).to_contain_text("v3")
    expect(d.locator("pre")).to_contain_text("Release 1")
    assert "Release 2" in file.read_text()
    shot(p,"restored")
    if mode=="main":
        click(p,btn(d,"Copy text"))
        expect(d.get_by_text("Copied",exact=True)).to_be_visible()
        download(p,root,d,"release.md",b"## Release 1\n\nVerify installation.\nKeep original report.")
        backup=file.rename(root/"offline.md")
        try:
            click(p,btn(d,"Save current file"))
            expect(d.get_by_role("alert")).to_be_visible()
            expect(d.locator("pre")).to_contain_text("Release 1")
            shot(p,"unavailable")
        finally:backup.rename(file)
        click(p,btn(d,"Refresh"))
        expect(d.locator(".bt-sel").first).to_contain_text("v3")
        expect(d.get_by_role("alert")).to_have_count(0)
        print("PASS copy feedback, missing original keeps saved text, refresh unchanged")
    print("PASS native delivery, v1 and v2 side by side, restore as v3 kept disk v2")
    exit_panel(p)
    d=save(p,1)
    click(p,btn(d,label("All files","全部文件")))
    expect(d.locator(".hv-artifact")).to_have_count(2)
    if zh:
        p.set_viewport_size({"width":390,"height":844})
        p.emulate_media(reduced_motion="reduce")
    shot(p,"grid")
    assert d.evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    field=d.locator("input[type=search]")
    field.fill("CHECKLIST")
    expect(d.locator(".hv-artifact")).to_have_count(1)
    field.fill("")
    click(p,d.get_by_text(label("List","列表"),exact=True))
    click(p,d.locator(".bt-sel").first)
    click(p,p.get_by_role("option",name="Lead",exact=True))
    click(p,d.locator(".bt-sel").nth(2))
    click(p,p.get_by_role("option",name=label("Today","今天"),exact=True))
    shot(p,"list")
    expect(d.locator(".hv-artifact")).to_have_count(2)
    print("PASS two files, description search, member and today filters, list view")
    exit_panel(p)

def again(p,root):
    if mode=="media":
        p.wait_for_timeout(1100)
        click(p,p.locator(".hv-tabs").get_by_text("Activity",exact=True))
        click(p,btn(p,"Saved files").first)
        d=p.locator(".hv-artifacts")
        expect(d.locator(".hv-artifact")).to_have_count(2)
        click(p,d.locator(".hv-artifact").filter(has_text="first.png"))
        expect(d.locator("img")).to_have_attribute("alt","first.png")
        expect(btn(d,"Next media")).to_have_count(0)
        shot(p,"remaining")
        print("PASS restart excludes deleted media neighbor")
        return
    p.wait_for_timeout(1300)
    click(p,p.locator(".hv-tabs").get_by_text(label("Activity","动态"),exact=True))
    click(p,btn(p,label("Saved files","已存文件")).first)
    d=p.locator(".hv-artifacts")
    expect(d.locator(".hv-art-grid")).to_have_attribute("data-view","list")
    expect(d.locator(".hv-artifact")).to_have_count(2)
    shot(p,"restart")
    click(p,d.locator(".hv-artifact").filter(has_text="release.md"))
    expect(d.locator("pre")).to_contain_text("Release 1")
    click(p,btn(d,label("All files","全部文件")))
    click(p,btn(d,label("Select","选择")))
    for i in range(2):click(p,d.locator(".hv-artifact").nth(i))
    delete=btn(d,label("Delete selected","删除所选")+" (2)")
    click(p,delete)
    click(p,btn(d,label("Cancel","取消")))
    expect(d.locator(".hv-artifact")).to_have_count(2)
    click(p,delete)
    shot(p,"confirm")
    click(p,btn(d,label("Delete permanently","永久删除")))
    expect(d.locator(".hv-artifact")).to_have_count(0)
    expect(d.locator(".hv-ticket-empty")).to_be_visible()
    assert "Release 2" in (root/"release.md").read_text()
    shot(p,"removed")
    print("PASS restart and Activity, list preference, v3, cancel, bulk delete keeps originals")

def previous(p,root):
    expect(p.get_by_text(answer,exact=True)).to_be_visible(timeout=14000)
    expect(btn(p,"File versions")).to_have_count(0)
    assert "Release 2" in (root/"release.md").read_text()
    shot(p,"rollback")
    print("PASS previous build opens same profile, chat and original intact, no library controls")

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
