"""Only through inbox/replay.sh in private Xvfb. No external browser or site."""
from pathlib import Path
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
import shutil
import subprocess
from tempfile import TemporaryDirectory
from threading import Event, Thread
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
prompt="Which documents should I read?"
doc="https://docs.example.test/a?topic=setup#readme"
peer="https://help.example.test/contact"
tenant="https://alice.github.io/demo"
other="https://bob.github.io/project"
long="https://reference.research.example.org:8443/"+"review-notes-"*13
text=f"""Start with [Docs]({doc}) and [Support]({peer}).

| [Reference]({tenant}) | Project |
| --- | --- |
| [Other]({other}) | Tabular |

Try [Appendix]({long}) or `https://notes.example.net/guide`.

[Bad](javascript:alert(1)) must remain plain text.
"""
class Model(h.Replay):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        show=req.get("tools") and prompt in json.dumps(req["messages"])
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for content,reason in ((text if show else "Ready.",None),("","stop")):
            obj=dict(id="chatcmpl-links",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=dict(content=content,role="assistant"),finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(obj)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def arm(p):
    # Record precisely what would have gone to Electron. The document guard
    # also catches the unmodified baseline's native default navigation.
    p.evaluate("""()=>{
      window.calls=[]
      window.open=(...args)=>{window.calls.push(args);return null}
      function fence(e){
        if(!e.target.closest('a[href]'))return
        if(!e.defaultPrevented)window.calls.push(['native-default'])
        e.preventDefault()
      }
      document.addEventListener('click',fence)
      document.addEventListener('auxclick',fence)
    }""")

def calls(p,*urls):
    assert p.evaluate("window.calls.splice(0)")==[[url,"_blank","noopener,noreferrer"] for url in urls]
    expect(p.get_by_role("alertdialog")).to_have_count(0)
    assert not cu.errors,cu.errors

def link(p,label):
    return p.locator("[data-bt-message-role=response]").get_by_role("link",name=label,exact=True)

def button(d,name):
    return d.get_by_role("button",name=name,exact=True)

def settings(p,on):
    h.prefs(p,"General")
    switch=p.get_by_role("switch",name="Open chat links without asking",exact=True)
    expect(switch).to_have_attribute("aria-checked",str(on).lower())
    switch.scroll_into_view_if_needed()
    p.wait_for_timeout(450)
    return switch

def dialog(p,url,zh=False):
    d=p.get_by_role("alertdialog",name="打开外部链接？" if zh else "Open external link?")
    expect(d).to_be_visible()
    expect(d.locator("#hv-link-destination")).to_have_text(url)
    expect(d.locator("strong")).to_have_text(url.split("/")[2])
    expect(button(d,"取消" if zh else "Cancel")).to_be_focused()
    if mode!="native": assert not p.evaluate("window.calls.length")
    p.wait_for_timeout(380)
    return d

def first(p,root):
    appearance(p,"Dark" if mode=="zh" else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(800)
    send(p,prompt)
    expect(link(p,"Docs")).to_be_visible(timeout=15000)
    p.wait_for_timeout(700)
    if mode=="native":
        native(p,root)
        return
    arm(p)
    click(p,link(p,"Docs"))
    if mode=="before":
        assert p.evaluate("window.calls")==[["native-default"]]
        h.prefs(p,"General")
        expect(p.locator('[data-setting=hive-direct-links]')).to_have_count(0)
        h.shot(p,"before")
        print("BEFORE default anchor navigation, no prompt preference")
        return
    calls(p,doc)
    expect(link(p,"Bad")).to_have_count(0)
    expect(p.get_by_text("Bad",exact=True)).to_be_visible()
    h.shot(p,"links")
    print("PASS direct by default, exact URL, unsafe scheme is plain text")
    switch=settings(p,True)
    click(p,switch)
    expect(switch).to_have_attribute("aria-checked","false")
    h.shot(p,"ask")
    if mode=="zh":
        row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        click(p,row.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        p.keyboard.press("Escape")
        p.wait_for_timeout(600)
        p.set_viewport_size({"width":390,"height":710})
        link(p,"Appendix").click()
        d=dialog(p,long,True)
        expect(button(d,"始终打开 example.org")).to_be_visible()
        assert d.evaluate("d=>d.scrollWidth<=d.clientWidth&&d.getBoundingClientRect().right<=innerWidth")
        assert d.evaluate("""d=>{
          const box=d.querySelector('#hv-link-destination').getBoundingClientRect()
          const title=d.querySelector('h2').getBoundingClientRect()
          return Math.abs(box.left-title.left)<2 && box.right<=d.getBoundingClientRect().right-12
        }""")
        h.shot(p,"zh")
        button(d,"取消").click()
        calls(p)
        print("PASS Chinese dark 390 px long link, full hostname with port, cancel")
        return
    h.close(p)
    click(p,link(p,"Docs"))
    d=dialog(p,doc)
    h.shot(p,"confirm")
    click(p,button(d,"Cancel"))
    calls(p)
    expect(link(p,"Docs")).to_be_focused()
    link(p,"Docs").press("Enter")
    d=dialog(p,doc)
    p.keyboard.press("Escape")
    calls(p)
    link(p,"Docs").click(button="middle")
    d=dialog(p,doc)
    click(p,button(d,"Open"))
    calls(p,doc)
    print("PASS Cancel, focus return, Enter, Escape, middle click and Open once")
    click(p,link(p,"Docs"))
    click(p,button(dialog(p,doc),"Always open example.test"))
    click(p,link(p,"Support"))
    calls(p,doc,peer)
    click(p,button(p,"Expand table"))
    panel=p.locator(".hv-table-dialog")
    cell=panel.get_by_role("link",name="Reference",exact=True)
    click(p,cell)
    dialog(p,tenant)
    h.shot(p,"nested")
    p.keyboard.press("Escape")
    calls(p)
    expect(cell).to_be_focused()
    p.keyboard.press("Escape")
    expect(panel).to_have_count(0)
    print("PASS expanded table, Escape returns focus to header link, second Escape closes table")
    click(p,link(p,"Reference"))
    click(p,button(dialog(p,tenant),"Always open alice.github.io"))
    calls(p,tenant)
    click(p,link(p,"Other"))
    dialog(p,other)
    h.shot(p,"tenant")
    p.keyboard.press("Escape")
    calls(p)
    print("PASS subdomains share approval, table links and separate shared-host tenants")
    click(p,link(p,"https://notes.example.net/guide"))
    dialog(p,"https://notes.example.net/guide")
    p.keyboard.press("Escape")
    calls(p)

def again(p,root):
    if mode!="main": return
    expect(link(p,"Docs")).to_have_count(1,timeout=15000)
    arm(p)
    click(p,link(p,"Docs"))
    calls(p,doc)
    settings(p,False)
    sites=p.locator(".hv-link-sites")
    expect(sites.locator("bdi")).to_have_text(["alice.github.io","example.test"])
    sites.scroll_into_view_if_needed()
    p.wait_for_timeout(350)
    h.shot(p,"sites")
    click(p,button(sites,"Remove example.test"))
    expect(sites.locator("bdi")).to_have_text(["alice.github.io"])
    h.close(p)
    click(p,link(p,"Support"))
    dialog(p,peer)
    p.keyboard.press("Escape")
    calls(p)
    print("PASS restart preserved toggle and sorted sites, removal restores confirmation")
    p.evaluate("""()=>{
      const set=Storage.prototype.setItem
      Storage.prototype.setItem=function(key,val){
        if(key==='hivebot.chatLinkSites.v1')throw Error('quota')
        return set.call(this,key,val)
      }
    }""")
    click(p,link(p,"Support"))
    click(p,button(dialog(p,peer),"Always open example.test"))
    calls(p,peer)
    expect(p.get_by_text("Could not save your link preferences.",exact=True).first).to_be_visible()
    h.shot(p,"failure-notice")
    click(p,link(p,"Support"))
    dialog(p,peer)
    p.keyboard.press("Escape")
    calls(p)
    print("PASS failed save opens once with notice and asks next time")
    h.shot(p,"reopened")

def previous(p,root):
    expect(link(p,"Docs")).to_have_count(1,timeout=16000)
    arm(p)
    click(p,link(p,"Docs"))
    assert p.evaluate("window.calls")==[["native-default"]]
    h.shot(p,"rollback")
    print("PASS #136 reopened same profile and message with old direct navigation")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("reopened.png").is_file():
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
if mode=="native":
    # The only change in this expendable copy replaces the last OS handoff.
    # Keep Electron windowOpenAction, event handlers, DS host and preview intact.
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"quiet-replay"))
    from guard import verify
    verify()
    class Page(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path=="/demo": loaded.set()
            self.send_response(200)
            self.send_header("Content-Type","text/html")
            self.end_headers()
            self.wfile.write(b'<title>Project preview</title><h2>Local preview</h2>Read the draft here.')
        def log_message(self,*args): pass

    def native(p,root):
        record=root.parents[1]/".ds-bot/handoff.log"
        def check(expected):
            for _ in range(50):
                lines=record.read_text().splitlines() if record.exists() else []
                if lines==expected: return
                p.wait_for_timeout(80)
            raise AssertionError(lines)
        click(p,link(p,"Docs"))
        check([doc])
        click(p,settings(p,True))
        h.close(p)
        click(p,link(p,"Support"))
        click(p,button(dialog(p,peer),"Cancel"))
        check([doc])
        click(p,link(p,"Support"))
        click(p,button(dialog(p,peer),"Open"))
        check([doc,peer])
        print("PASS Electron openOutside received exactly two URLs, first direct then confirmed")
        click(p,link(p,"Preview"))
        modal=dialog(p,preview)
        assert not loaded.is_set()
        click(p,button(modal,"Open"))
        assert loaded.wait(12)
        p.wait_for_timeout(1300)
        check([doc,peer])
        # The native BrowserView sits above the Electron renderer. Capture
        # the app rectangle on the verified outer Xvfb, including the guest.
        verify()
        w,height,x,y=p.evaluate('[innerWidth,innerHeight,screenX,screenY]')
        assert x>=0 and y>=0
        subprocess.run(['ffmpeg','-loglevel','error','-f','x11grab','-draw_mouse','0',
            '-video_size',f'{w}x{height}','-i',f'{os.environ["DISPLAY"]}+{x},{y}',
            '-frames:v','1','-threads','1',str(h.OUT/'preview.png')],check=True,timeout=10)
        print("PASS no preview load before approval, loopback received GET, no extra external handoff")

    loaded=Event()
    with TemporaryDirectory(prefix="hive-links-") as folder, ThreadingHTTPServer(("127.0.0.1",0),Page) as server:
        preview=f"http://127.0.0.1:{server.server_port}/demo"
        text+=f"\n[Preview]({preview})"
        target=Path(folder)/"trial"
        shutil.copytree(h.APP,target,symlinks=True)
        entry=target/"resources/app/src/main.mjs"
        assert entry.resolve().is_relative_to(target) and not entry.is_symlink()
        src=entry.read_text()
        anchor='void electronShell.openExternal(url)'
        assert src.count(anchor)==1
        entry.write_text(src.replace(anchor,r"""writeFileSync(process.env.DS_BOT_HOME+'/handoff.log',url+'\n',{flag:'a'})"""))
        h.APP=target
        Thread(target=server.serve_forever,daemon=True).start()
        try: cu.main()
        finally: server.shutdown()
else:
    cu.main()
