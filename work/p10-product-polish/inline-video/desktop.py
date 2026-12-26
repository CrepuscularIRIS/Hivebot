"""Run against the installed app on the quiet replay desktop only."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, log

baseline="baseline" in sys.argv[4:]
clip=Path(sys.argv[3]).read_bytes()
names={"Nova":"demo.mp4","Launch":"team.mp4"}

def button(p,label):
    return p.get_by_role("button",name=label,exact=True)

def upload(p,name,data):
    p.locator(".dsb-composer input[type=file]").set_input_files(
        dict(name=name,mimeType="video/mp4",buffer=data))
    expect(button(p,"Remove "+name)).to_be_visible()
    expect(p.locator(".dsb-send")).to_be_enabled()
    send(p,"Review "+name)

def old(p,name):
    expect(p.locator(".bt-ufile").filter(has_text=name)).to_be_visible()
    expect(p.locator("video")).to_have_count(0)
    print("PASS original file chip",name)

reads=[]
def count(req):
    if req.method=="POST" and req.url.endswith("/api/bot"):
        data=req.post_data_json
        if data.get("endpoint")=="file-download":
            reads.append(data["payload"].get("offset"))

def ready(p,name):
    video=p.locator('video[aria-label="'+name+'"]')
    expect(video).to_be_visible(timeout=9500)
    p.wait_for_function("v=>v.readyState>=2",arg=video.element_handle(),timeout=8000)
    expect(video).to_have_js_property("paused",True)
    expect(video).to_have_js_property("controls",False)
    expect(button(p,"Play "+name)).to_be_visible()
    assert video.evaluate("v=>v.currentTime===0&&v.videoWidth===320&&v.videoHeight===180")
    return video

def download(p,root,name,data=clip):
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    p.context.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior",{"behavior":"default"})
    button(p,"Download "+name).locator("..").locator("..").hover(position={"x":24,"y":24})
    click(p,button(p,"Download "+name))
    save=button(p,"Save")
    for _ in range(50):
        if save.is_visible() or (folder/name).exists():break
        p.wait_for_timeout(100)
    if save.is_visible():
        path=next(f for f in p.locator("input").all() if f.is_visible() and f.input_value().startswith("/"))
        if path.input_value()!=str(folder):
            path.fill(str(folder))
            click(p,button(p,"Go"))
        expect(path).to_have_value(str(folder))
        click(p,save)
        expect(save).not_to_be_visible()
    for _ in range(80):
        if (folder/name).exists() and (folder/name).read_bytes()==data:break
        p.wait_for_timeout(100)
    assert (folder/name).read_bytes()==data,[f.name for f in folder.iterdir()]
    print("PASS original name and bytes",name,len(data))

def exercise(p,root,chat,name):
    v=ready(p,name)
    print("PASS paused first frame",chat,reads)
    v.locator("..").hover(position={"x":24,"y":24})
    h.shot(p,"poster-"+chat)
    if chat=="Launch":
        click(p,button(p,"Fullscreen"))
        assert v.evaluate("v=>document.fullscreenElement===v")
        h.shot(p,"fullscreen")
        p.evaluate("()=>document.exitFullscreen()")
        print("PASS full screen and exit")
    else:
        click(p,button(p,"Play "+name))
    expect(v).to_have_js_property("controls",True)
    expect(p.get_by_role("dialog")).to_have_count(0)
    print("elapsed",v.evaluate("v=>v.currentTime"))
    assert v.evaluate("v=>v.currentTime>0")
    v.evaluate("v=>{v.pause();v.currentTime=.65}")
    p.wait_for_function("v=>v.paused&&!v.seeking&&Math.abs(v.currentTime-.65)<.05",arg=v.element_handle())
    v.locator("..").hover(position={"x":24,"y":24})
    h.shot(p,"controls-"+chat)
    print("PASS play, native controls, pause and seek",name)
    if chat=="Nova":download(p,root,name)
    print("read offsets",reads)
    assert reads==[0],reads
    handle=v.element_handle()
    handle.evaluate("v=>{v.playbackRate=.25;return v.play()}")
    assert not handle.evaluate("v=>v.paused")
    click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
    assert handle.evaluate("v=>v.paused&&!v.ended")
    print("PASS paused on chat change before end",name)

sent=False
def first(p,root):
    global sent
    p.on("request",count)
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1600)
    bots=api(p,"state",since=0)["bots"]
    api(p,"create-room",name="Launch",members=[r["id"] for r in bots],admin=lead,greet=False,workDir=str(root))
    for chat,name in names.items():
        click(p,row(p,chat))
        h.choose(p,mode="Dark" if chat=="Launch" else "Light")
        reads.clear()
        upload(p,name,clip)
        if baseline:
            old(p,name)
            h.shot(p,"before-"+chat)
        else: exercise(p,root,chat,name)
    assert not cu.errors
    sent=True

def boundaries(p,root):
    # Extend the real clip with an ISO BMFF free-space box crossing two
    # 512 KiB boundaries, without adding another audio or video track.
    size=1024*1024
    large=clip+size.to_bytes(4,"big")+b"free"+bytes(size-8)
    broken=b"Not an MP4"
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    p.wait_for_timeout(1500)
    p.on("request",count)
    upload(p,"large.mp4",large)
    ready(p,"large.mp4")
    download(p,root,"large.mp4",large)
    assert reads==[0,524288,1048576],reads
    print("PASS single ordered read across three chunks",reads)
    upload(p,"broken.mp4",broken)
    alert=p.locator(".hv-clip [role=alert]")
    expect(alert).to_contain_text("Could not play")
    h.shot(p,"corrupt")
    download(p,root,"broken.mp4",broken)
    assert not cu.errors
    print("PASS decoder failure leaves original bytes downloadable")

def deliver(body):
    if body.get("messages") and body["messages"][-1]["role"]=="user":record(body)
    if body.get("tools") and body["messages"][-1]["role"]=="user" and "Show sample video" in str(body["messages"][-1]["content"]):
        assert "present" in [t["function"]["name"] for t in body["tools"]]
        return "video","present",{"files":[{"path":str(sample),"description":"Short preview"}]}

def delivered(p,root):
    global sample
    sample=root/"sample.mp4"
    sample.write_bytes(clip)
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    p.wait_for_timeout(1500)
    click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
    p.on("request",count)
    send(p,"Show sample video")
    play=button(p,"Play sample.mp4")
    expect(play).to_be_visible()
    assert not reads,reads
    h.shot(p,"delivery")
    click(p,play)
    v=p.locator('video[aria-label="sample.mp4"]')
    expect(v).to_have_js_property("controls",True)
    p.wait_for_function("v=>v.currentTime>0",arg=v.element_handle(),timeout=7000)
    assert reads==[0],reads
    h.shot(p,"delivered")
    assert not cu.errors
    print("PASS DSH present, read only after play",reads)

def again(p,root):
    if "limits" in sys.argv[4:]:
        ready(p,"large.mp4")
        expect(p.locator(".hv-clip [role=alert]")).to_contain_text("Could not play")
        print("PASS valid and broken separated after restart")
        return
    if "present" in sys.argv[4:]:
        click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
        expect(button(p,"Play sample.mp4")).to_be_visible()
        print("PASS presented file still available")
        return
    for chat,name in names.items():
        click(p,row(p,chat))
        if baseline: old(p,name)
        else: ready(p,name)
    assert not cu.errors
    print("PASS restart")

def older(p,root):
    before=len(log)
    for chat,name in names.items():
        click(p,row(p,chat))
        old(p,name)
    h.shot(p,"rollback")
    assert before==len(log) and not cu.errors
    print("PASS #121 reopens both histories, no resend")

def lost(p,root):
    before=len(log)
    def deny(route):
        req=route.request.post_data_json if route.request.method=="POST" else {}
        if req.get("endpoint")=="file-download":
            route.fulfill(json={"ok":False,"error":{"code":"bot/not-found","message":"Not found"}})
        else:route.continue_()
    click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
    p.route("**/api/bot",deny)
    click(p,row(p,"Nova"))
    alert=p.locator(".hv-clip [role=alert]")
    expect(alert).to_contain_text("Could not play")
    h.shot(p,"missing")
    p.unroute("**/api/bot",deny)
    click(p,button(p,"Play demo.mp4"))
    v=p.locator("video")
    expect(v).to_have_js_property("controls",True)
    p.wait_for_function("v=>v.currentTime>0",arg=v.element_handle(),timeout=6500)
    expect(alert).to_have_count(0)
    h.shot(p,"retry")
    assert before==len(log) and not cu.errors
    print("PASS missing file recovered on Play without model call")

def switch(pw,home,run,**kwargs):
    if sent:
        h.APP=previous
        desktop(pw,home,lambda p:checked(older)(p,home/"workspace/Hive Desk"),**kwargs)
        h.APP=current
        desktop(pw,home,lambda p:checked(lost)(p,home/"workspace/Hive Desk"),**kwargs)
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if "rollback" in sys.argv[4:]:
        previous=Path(sys.argv[sys.argv.index("rollback")+1]).resolve(strict=True)
        assert previous!=h.APP and not (previous/"resources/app/node_modules/ds-bot/src/host/upstream/page-kit/playback.mjs").exists()
        desktop,current=h.desktop,h.APP
        h.desktop=switch
    present="present" in sys.argv[4:]
    cu.PREFIX=""
    cu.decide=deliver if present else record
    cu.exercise=checked(boundaries if "limits" in sys.argv[4:] else delivered if present else first)
    cu.restart=checked(again)
    cu.main()
