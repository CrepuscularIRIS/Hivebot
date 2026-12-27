"""Drive only the isolated desktop. All samples below are generated locally."""
from pathlib import Path
import io
import wave
import sys
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, log

mode=sys.argv[3]
baseline=mode=="before"
reads=[]
md="# Project preview\n\n**Owner** · Nova\n\n- Confirm the schedule\n- Review the launch plan\n"
html="""<!doctype html><meta charset="utf-8"><h1>Rendered page</h1><p id="note">Static page</p>
<script>document.getElementById('note').textContent='Script ran'</script>"""

def silent():
    buf=io.BytesIO()
    with wave.open(buf,"wb") as f:
        f.setparams((1,2,8000,0,"NONE","not compressed"))
        f.writeframes(bytes(8000*2*15))
    return buf.getvalue()

def pdf():
    buf=io.BytesIO()
    img=Image.new("RGB",(440,260),"white")
    d=ImageDraw.Draw(img)
    d.rectangle((32,30,405,77),fill="#174c92")
    d.text((52,46),"Delivery summary",fill="white")
    for i,w in enumerate([271,159,328]):
        d.rectangle((52,101+i*34,52+w,121+i*34),fill="#26a574")
    second=Image.new("RGB",(440,260),"white")
    pen=ImageDraw.Draw(second)
    pen.rectangle((32,30,405,77),fill="#bf6321")
    pen.text((52,46),"Review notes",fill="white")
    img.save(buf,"PDF",save_all=True,append_images=[second])
    return buf.getvalue()

def button(p,label):
    return p.get_by_role("button",name=label,exact=True)

def count(req):
    if req.method=="POST" and req.url.endswith("/api/bot"):
        data=req.post_data_json
        if data.get("endpoint")=="file-download":
            reads.append(data["payload"].get("offset"))

def upload(p,*samples):
    files=[dict(name=name,mimeType=mime,buffer=data) for name,mime,data in samples]
    p.locator(".dsb-composer input[type=file]").set_input_files(files)
    for f in files:expect(button(p,"Remove "+f["name"])).to_be_visible()
    expect(p.locator(".dsb-send")).to_be_enabled()
    send(p,"Review "+files[0]["name"])

def download(p,root,area,name,data):
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    p.context.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior",{"behavior":"default"})
    click(p,button(area,"Download "+name))
    save=button(p,"Save")
    expect(save).to_be_visible(timeout=8500)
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

def deny(route):
    req=route.request.post_data_json if route.request.method=="POST" else {}
    if req.get("endpoint")=="file-download":
        route.fulfill(json={"ok":False,"error":{"code":"bot/not-found","message":"Not found"}})
    else:route.continue_()

def preview(p,name):
    click(p,button(p,"Preview "+name))
    dlg=p.get_by_role("dialog",name=name,exact=True)
    expect(dlg).to_be_visible()
    return dlg

def docs(p,root):
    click(p,row(p,"Nova"))
    h.choose(p,mode="Light")
    upload(p,("preview.md","text/markdown",md.encode()),("clip.wav","audio/wav",silent()))
    assert not reads
    if baseline:
        expect(p.locator(".bt-ufile")).to_have_count(2)
        expect(button(p,"Preview preview.md")).to_have_count(0)
        expect(button(p,"Play clip.wav")).to_have_count(0)
        h.shot(p,"before")
        print("PASS #122 ordinary chips")
        return
    before=len(log)
    h.shot(p,"cards")
    hold=[]
    def wait_read(route):
        req=route.request.post_data_json if route.request.method=="POST" else {}
        if req.get("endpoint")=="file-download":hold.append(route)
        else:route.continue_()
    p.route("**/api/bot",wait_read)
    dlg=preview(p,"preview.md")
    expect(dlg.get_by_role("status",name="Loading preview…")).to_be_visible()
    h.shot(p,"loading")
    assert len(hold)==1
    hold[0].continue_()
    p.unroute("**/api/bot",wait_read)
    expect(dlg.get_by_role("heading",name="Project preview")).to_be_visible()
    close=button(dlg,"Close preview")
    copy=button(dlg,"Copy preview.md")
    expect(close).to_be_focused()
    p.keyboard.press("Tab")
    expect(copy).to_be_focused()
    p.keyboard.press("Shift+Tab")
    expect(close).to_be_focused()
    p.keyboard.press("Control+a")
    sel=p.evaluate("()=>window.getSelection().toString()")
    assert "Project preview" in sel and "launch plan" in sel and "clip.wav" not in sel,sel
    h.shot(p,"selection")
    click(p,copy)
    expect(button(dlg,"Copied")).to_be_visible()
    h.shot(p,"markdown")
    print("PASS loading, heading, initial focus, Tab loop, selection confined to body, copy feedback")
    download(p,root,dlg,"preview.md",md.encode())
    assert reads==[0],reads
    p.keyboard.press("Escape")
    expect(dlg).to_have_count(0)
    expect(button(p,"Preview preview.md")).to_be_focused()
    field=p.locator(".dsb-composer textarea")
    field.focus()
    p.keyboard.press("Control+v")
    expect(field).to_have_value(md)
    field.fill("")
    print("PASS one read, Esc, focus return and exact Markdown pasted in private composer")
    audio(p,root)
    assert len(log)==before and not cu.errors

def audio(p,root):
    p.route("**/api/bot",deny)
    play=button(p,"Play clip.wav")
    click(p,play)
    alert=p.locator(".hv-voice-file [role=alert]")
    expect(alert).to_contain_text("Could not load this file.")
    expect(play).to_be_enabled()
    expect(button(p,"Download clip.wav")).to_be_visible()
    h.shot(p,"audio-retry")
    p.unroute("**/api/bot",deny)
    click(p,play)
    a=p.locator('audio[aria-label="clip.wav"]')
    expect(a).to_be_visible()
    expect(a).to_have_js_property("controls",True)
    expect(play).to_have_count(0)
    expect(alert).to_have_count(0)
    p.wait_for_function("a=>a.currentTime>0",arg=a.element_handle(),timeout=7000)
    for old,new in [("1",1.25),("1.25",1.5),("1.5",2),("2",1),("1",1.25)]:
        click(p,button(p,"Playback speed: "+old+"×"))
        expect(a).to_have_js_property("playbackRate",new)
    h.shot(p,"audio")
    handle=a.element_handle()
    assert not handle.evaluate("a=>a.paused")
    click(p,row(p,"Launch"))
    assert handle.evaluate("a=>a.paused&&!a.ended")
    click(p,row(p,"Nova"))
    expect(button(p,"Playback speed: 1.25×")).to_be_visible()
    download(p,root,p,"clip.wav",silent())
    print("PASS audio retry, progress, 1/1.25/1.5/2/1/1.25 speed, pause on leave")

def group(p,root):
    click(p,row(p,"Launch"))
    h.choose(p,mode="Dark")
    data=pdf()
    upload(p,("page.html","text/html",html.encode()),("report.pdf","application/pdf",data))
    assert not reads,reads
    h.shot(p,"group")
    if mode!="pdf":
        dlg=preview(p,"page.html")
        frame=dlg.frame_locator('iframe[title="page.html"]')
        expect(frame.get_by_role("heading",name="Rendered page")).to_be_visible()
        expect(frame.get_by_text("Static page")).to_be_visible()
        assert frame.locator("body").evaluate("()=>window.origin")=="null"
        expect(dlg.locator("iframe")).to_have_attribute("sandbox","")
        h.shot(p,"static")
        click(p,button(dlg,"Enable interactive scripts"))
        inner=frame.frame_locator("iframe#preview")
        expect(inner.get_by_text("Script ran")).to_be_visible()
        expect(dlg.locator("iframe")).to_have_attribute("sandbox","allow-scripts")
        assert inner.locator("body").evaluate("()=>window.origin")=="null"
        assert inner.locator("body").evaluate("""()=>{
            try{localStorage.getItem("example");return false}catch{return true}
        }""")
        h.shot(p,"interactive")
        click(p,button(dlg,"Close preview"))
        dlg=preview(p,"page.html")
        expect(dlg.frame_locator("iframe").get_by_text("Static page")).to_be_visible()
        print("PASS HTML scripts off, explicit opt-in isolated origin, resets on close")
        click(p,button(dlg,"Close preview"))
    dlg=preview(p,"report.pdf")
    frame=dlg.locator(".hv-pdf-stage canvas")
    expect(frame).to_be_visible()
    # The original Chromium shell could appear without painting the page.
    # Require both wide colored bars inside the viewer, not the toolbar alone.
    for _ in range(22):
        pixels=Image.open(io.BytesIO(frame.screenshot())).convert("RGB")
        palette=pixels.getcolors(pixels.width*pixels.height)
        def near(color):
            return sum(n for n,c in palette if max(abs(x-y) for x,y in zip(c,color))<16)
        blue,green=near((23,76,146)),near((38,165,116))
        if min(blue,green)>1500:break
        p.wait_for_timeout(450)
    print("PDF fixture pixels",blue,green)
    h.shot(p,"pdf")
    assert min(blue,green)>1500
    width=frame.bounding_box()["width"]
    click(p,button(dlg,"Zoom in"))
    expect(frame).to_be_visible()
    assert frame.get_attribute("data-zoom")!="fit" and frame.bounding_box()["width"]>width
    h.shot(p,"zoom")
    click(p,button(dlg,"Reset zoom"))
    expect(frame).to_have_attribute("data-zoom","fit")
    expect(frame).to_be_visible()
    click(p,button(dlg,"Next page"))
    expect(frame).to_have_attribute("aria-label","report.pdf · 2")
    expect(frame).to_be_visible()
    palette=Image.open(io.BytesIO(frame.screenshot())).convert("RGB").getcolors(9000000)
    assert near((191,99,33))>1500 and near((38,165,116))<100
    h.shot(p,"page-two")
    click(p,button(dlg,"Previous page"))
    expect(frame).to_have_attribute("aria-label","report.pdf · 1")
    expect(frame).to_be_visible()
    print("PASS page 2 painted orange header, back to page 1")
    download(p,root,dlg,"report.pdf",data)
    click(p,button(dlg,"Close preview"))
    assert not cu.errors
    print("PASS PDF fixture pixels, zoom, reset and original download",reads)

def fallback(p,root):
    click(p,row(p,"Nova"))
    data=b"\xff\xfeinvalid"
    opaque=bytes(range(51))
    upload(p,("broken.txt","text/plain",data),("sample.bin","application/octet-stream",opaque),
           ("notes.txt","text/plain","Launch checklist\n第二行".encode()),
           ("broken.pdf","application/pdf",b"not a PDF"))
    dlg=preview(p,"broken.txt")
    expect(dlg.get_by_role("alert")).to_contain_text("not valid UTF-8")
    h.shot(p,"utf8")
    download(p,root,dlg,"broken.txt",data)
    click(p,button(dlg,"Close preview"))
    expect(button(p,"Preview sample.bin")).to_have_count(0)
    download(p,root,p,"sample.bin",opaque)
    dlg=preview(p,"notes.txt")
    expect(dlg.locator("pre")).to_contain_text("第二行")
    h.shot(p,"text")
    click(p,button(dlg,"Close preview"))
    dlg=preview(p,"broken.pdf")
    expect(dlg.get_by_role("alert")).to_be_visible()
    h.shot(p,"invalid-pdf")
    click(p,button(dlg,"Close preview"))
    print("PASS UTF-8 validation, lossless recovery, download-only file, plain text and broken PDF")
    assert not cu.errors

def deliver(body):
    if not body.get("tools") or body["messages"][-1]["role"]!="user":return None
    record(body)
    if "Present my notes" in str(body["messages"][-1]["content"]):
        assert "present" in [t["function"]["name"] for t in body["tools"]]
        return "files","present",{"files":[{"path":str(sample),"description":"Weekly summary"}]}

def presentation(p,root):
    global sample
    sample=root/"notes.md"
    sample.write_text(md+"\n![External chart](https://preview.invalid/sample.png)\n\n![Local figure](figure.png)\n")
    images=[]
    def block(route):
        images.append(True)
        route.abort()
    p.route("https://preview.invalid/**",block)
    p.on("request",lambda req:images.append(True) if req.method=="POST" and req.url.endswith("/api/bot")
         and req.post_data_json.get("endpoint")=="markdown-image" else None)
    click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
    send(p,"Present my notes")
    expect(button(p,"Preview notes.md")).to_be_visible()
    assert not reads,reads
    h.shot(p,"delivery")
    dlg=preview(p,"notes.md")
    expect(dlg.get_by_role("heading",name="Project preview")).to_be_visible()
    h.shot(p,"delivered")
    print("automatic image requests",len(images))
    assert not images
    expect(dlg.get_by_text("External chart",exact=True)).to_be_visible()
    expect(dlg.get_by_text("Local figure",exact=True)).to_be_visible()
    print("PASS local and remote images left as descriptions without requests")
    click(p,button(dlg,"Close preview"))
    sample.write_text("# Updated notes")
    dlg=preview(p,"notes.md")
    expect(dlg.get_by_role("heading",name="Updated notes")).to_be_visible()
    assert reads==[0,0],reads
    print("PASS DSH present with explicit preview, no prefetch, second open reads latest")
    assert not cu.errors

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
    {"group":group,"pdf":group,"fallback":fallback,"present":presentation}.get(mode,docs)(p,root)
    sent=True

def again(p,root):
    if mode=="present":
        click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
        dlg=preview(p,"notes.md")
        expect(dlg.get_by_role("heading",name="Updated notes")).to_be_visible()
        print("PASS delivered document reopened after restart")
        return
    if mode in ("group","pdf"):
        click(p,row(p,"Launch"))
        dlg=preview(p,"page.html")
        expect(dlg.frame_locator("iframe").get_by_text("Static page")).to_be_visible()
        print("PASS group HTML defaults to static after restart")
        return
    click(p,row(p,"Nova"))
    if mode=="fallback":
        dlg=preview(p,"notes.txt")
        expect(dlg.locator("pre")).to_contain_text("第二行")
        print("PASS plain text reopened after restart")
        return
    if baseline:
        expect(p.locator(".bt-ufile")).to_have_count(2)
        return
    expect(button(p,"Playback speed: 1.25×")).to_be_visible()
    expect(button(p,"Play clip.wav")).to_be_visible()
    expect(p.locator("audio")).to_have_count(0)
    p.route("**/api/bot",deny)
    dlg=preview(p,"preview.md")
    expect(dlg.get_by_role("alert")).to_contain_text("Could not load this file.")
    h.shot(p,"retry")
    p.unroute("**/api/bot",deny)
    click(p,button(dlg,"Retry"))
    expect(dlg.get_by_role("heading",name="Project preview")).to_be_visible()
    click(p,button(dlg,"Close preview"))
    expect(dlg).to_have_count(0)
    assert not cu.errors
    print("PASS saved rate, no autoplay, document retry after restart")

def old_view(p,root):
    n=len(log)
    click(p,row(p,"Nova"))
    expect(p.locator(".bt-ufile")).to_have_count(2)
    expect(button(p,"Preview preview.md")).to_have_count(0)
    expect(button(p,"Play clip.wav")).to_have_count(0)
    h.shot(p,"rollback")
    assert len(log)==n and not cu.errors
    print("PASS #122 reopens both file chips without resend")

def switch(pw,home,run,**kwargs):
    if sent:
        h.APP=previous
        desktop(pw,home,lambda p:checked(old_view)(p,home/"workspace/Hive Desk"),**kwargs)
        h.APP=current
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if mode=="rollback":
        previous=Path(sys.argv[4]).resolve(strict=True)
        assert previous!=h.APP and not (previous/"resources/app/node_modules/ds-bot/src/host/upstream/page-kit/attachments.mjs").exists()
        desktop,current=h.desktop,h.APP
        h.desktop=switch
    cu.PREFIX=""
    cu.decide=deliver if mode=="present" else record
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
