"""Exercise DS-Bot's real local Host, without a login session or live desktop."""
from http.client import HTTPConnection
import json
from pathlib import Path
import socket
import sys
import time
from threading import Event
from urllib.parse import urlsplit
import psutil
from playwright.sync_api import Error

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance,api,click,checked,cu,expect,h,send

mode=sys.argv[3]
zh=mode=="busy"
def l(en,cn):return cn if zh else en
tag="Desktop test"
question="Check the first draft."
draft="Follow-up text, not sent."
pause=Event()
incoming=Event()
last=None

class Model(h.Replay):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        messages=req["messages"]
        direct=bool(req.get("tools")) and messages[-1]["role"]=="user" and question in json.dumps(messages[-1])
        if direct:
            h.Replay.calls+=1
            print("Direct draft request",h.Replay.calls)
            if zh:
                incoming.set()
                pause.wait(65)
        else:print("Other model request",messages[-1]["role"],"tools",len(req.get("tools") or []))
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        answer="Draft checked." if direct else "Ready."
        msg=dict(id="chatcmpl-desk",model="ui-replay",object="chat.completion.chunk",
            created=int(time.time()),choices=[dict(index=0,delta={"role":"assistant","content":answer},finish_reason="stop")])
        self.wfile.write(("data: "+json.dumps(msg)+"\n\ndata: [DONE]\n\n").encode())

def host(home):
    result=[]
    for child in psutil.Process().children(recursive=True):
        try:
            if Path(child.exe())!=h.APP/"resources/primary-runtime/dependencies/node/bin/node":continue
            if (Path(child.cwd())==home/".ds-bot/profiles/ds-bot" and
                str(h.APP/"resources/app/src/host.mjs") in child.cmdline() and
                Path(child.parent().exe())==h.APP/"dsbot" and Path(child.parent().cwd())==home):
                result.append(child.pid)
        except psutil.NoSuchProcess:pass
    return result

def health(p,home):
    addr=urlsplit(p.url)
    assert addr.hostname=="127.0.0.1" and addr.scheme=="http"
    port=addr.port
    assert json.loads((home/"shell/host-port.json").read_text())=={"port":port}
    assert len(host(home))==1
    for path in ["/","/api/bot"]:
        client=HTTPConnection(addr.hostname,port,timeout=3)
        try:
            if path=="/":client.request("GET",path)
            else:client.request("POST",path,'{"endpoint":"state","payload":{"since":0}}',{"Content-Type":"application/json"})
            assert client.getresponse().status==401
        finally:client.close()
    state=api(p,"state",since=0)
    assert state["api"]["enabled"] is False and state["phone"]["on"] is False
    print("PASS one Host, saved loopback port",port,"anonymous HTML and API 401, authenticated state, API and phone off")
    return port

def wait_page(context,predicate):
    end=time.monotonic()+45
    poll=context.browser.new_browser_cdp_session()
    while time.monotonic()<end:
        poll.send("Browser.getVersion")
        for page in context.pages:
            try:
                if predicate(page):
                    page.set_default_timeout(8000)
                    return page
            except Error:pass
        time.sleep(.15)
    raise AssertionError("New view not ready")

def tap(p,label):
    try:click(p,p.get_by_role("button",name=label,exact=True).first)
    except Error:
        if not p.is_closed():raise

def general(p):
    if zh:
        click(p,p.locator(".bt-account").first)
        click(p,p.locator(".bt-menu").get_by_text("设置",exact=True))
        click(p,p.locator(".bt-settings-nav").get_by_text("通用",exact=True))
    else:h.prefs(p,"General")
    p.wait_for_timeout(550)
    btn=p.get_by_role("button",name=l("Stop server","停止服务"),exact=True)
    if mode=="before":
        expect(btn).to_have_count(0)
        return
    expect(btn).to_be_enabled()
    btn.scroll_into_view_if_needed()
    p.wait_for_timeout(400)
    expect(p.get_by_text("127.0.0.1:"+str(urlsplit(p.url).port),exact=True)).to_be_visible()

def verify_history(p,calls,keep_draft):
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=question)).to_have_count(1,timeout=13000)
    expect(p.get_by_text("Draft checked.",exact=True)).to_have_count(1)
    expect(p.locator(".dsb-composer textarea")).to_have_value(draft)
    p.wait_for_timeout(500)
    assert calls==h.Replay.calls==1
    print("PASS one prompt and one reply, no repeated turn, draft retained, same port",keep_draft)

def exercise(p,root):
    global last
    home=root.parents[1]
    assert home.name.startswith("hive-agent-")
    p.wait_for_timeout(900)
    port=health(p,home)
    last=port
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name=tag,model=h.MODEL)
    if mode=="before":
        general(p)
        h.shot(p,"before")
        print("PASS #154 has no server controls")
        return
    appearance(p,"Dark" if zh else "Light")
    if zh:
        h.prefs(p,"General")
        row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(800)
        click(p,row.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
    send(p,question)
    if zh:
        assert incoming.wait(12)
        try:
            general(p)
            tap(p,"停止服务")
            expect(p.get_by_role("alert").filter(has_text="请先处理")).to_be_visible()
            h.shot(p,"busy")
            assert port==health(p,home)
            print("PASS active turn refused")
        finally:pause.set()
        h.close(p)
    expect(p.get_by_text("Draft checked.",exact=True).first).to_be_visible(timeout=18000)
    assert h.Replay.calls==1
    p.locator(".dsb-composer textarea").fill(draft)
    p.wait_for_timeout(1200)
    calls=h.Replay.calls
    general(p)
    h.shot(p,l("running","zh-running"))
    tap(p,l("Stop server","停止服务"))
    confirm=l("Confirm stop","确认停止")
    expect(p.get_by_role("button",name=confirm,exact=True)).to_be_visible()
    h.shot(p,l("confirm","zh-confirm"))
    tap(p,l("Cancel","取消"))
    assert port==health(p,home)
    print("PASS cancel keeps current server")
    tap(p,l("Stop server","停止服务"))
    context=p.context
    tap(p,confirm)
    stopped=wait_page(context,lambda q:q.url.startswith("file:") and q.locator('[data-detail="hive-resume"]').is_visible())
    stopped.wait_for_timeout(850)
    assert p.is_closed() and not host(home)
    with socket.socket() as sock:assert sock.connect_ex(("127.0.0.1",port))!=0
    print("PASS team view destroyed, child exited, TCP port released")
    h.shot(stopped,l("stopped","zh-stopped"))
    with socket.socket() as blocker:
        if mode=="conflict":
            blocker.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            blocker.bind(("127.0.0.1",port))
            blocker.listen(1)
        tap(stopped,l("Start server","启动服务"))
        team=wait_page(context,lambda q:q.url.startswith("http://127.0.0.1:") and q.locator(".bt-side").is_visible())
        last=health(team,home)
        if mode=="conflict":
            assert last!=port
            msg="Port "+str(port)+" was unavailable. Using "+str(last)+" instead."
            expect(team.get_by_text(msg,exact=True).first).to_be_visible(timeout=6500)
            h.shot(team,"changed")
            blocker.settimeout(.25)
            try:blocker.accept()
            except TimeoutError:pass
            else:raise AssertionError("Unexpected connection to occupied port")
            print("PASS occupied port replaced, no requests sent to its listener")
        else:assert last==port
        team.wait_for_timeout(1500)
        verify_history(team,calls,last==port)
        h.shot(team,l("returned","zh-returned"))
        if mode=="conflict":
            general(team)
            expect(team.get_by_text(msg,exact=True).first).to_be_visible()
            h.shot(team,"address")

def again(p,root):
    if mode=="before":return
    assert health(p,root.parents[1])==last
    verify_history(p,1,True)
    print("PASS full application restart reuses saved port")
    if mode=="main":h.shot(p,"restarted")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if (h.OUT/"restarted.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        def previous(p,root):
            assert health(p,home)==last
            verify_history(p,1,True)
            assert p.evaluate("typeof window.dsBotApp.localServer")== "undefined"
            h.shot(p,"rollback")
            print("PASS #154 reopens team, history and unsent text after rollback")
        try:desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:h.APP=current

if mode=="main" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.Model=Model
def watch(p,root):
    try:exercise(p,root)
    except Exception:
        import traceback
        traceback.print_exc()
        for i,page in enumerate(p.context.pages):
            try:
                if page.url.startswith(("http://127.0.0.1:","file:")):
                    h.shot(page,"issue-"+str(i))
                    print(page.locator("body").inner_text()[-350:])
            except Error:pass
        raise
cu.exercise=checked(watch)
cu.restart=checked(again)
cu.main()
