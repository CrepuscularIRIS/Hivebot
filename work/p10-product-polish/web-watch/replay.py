"""Private TLS server + real DS-Bot/DSH/CuaDriver. Never use the login desktop."""
from pathlib import Path
import sys
import io
import json
import socket
import ssl
import subprocess
import tempfile
from threading import Thread
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"inbox"))
from inbox import api,checked,click,cu,expect,h,tab

stock="stock" in sys.argv[3:]
faults="faults" in sys.argv[3:]
title="Shirt alerts" if stock else "Release alerts"
prompt="Notify me when Blue is back." if stock else "Tell me when the release changes."
host="203.0.113.10"
base="https://"+host
url=base+("/shirt" if stock else "/releases")
state={"turns":0,"errors":[],"phase":0,"reads":[]}

class Site(h.BaseHTTPRequestHandler):
    def log_message(self,*a):
        pass

    def do_GET(self):
        state["reads"].append(self.path)
        if any(key in self.headers for key in ("Authorization","Cookie","Proxy-Authorization")):
            state["errors"].append("credentialed request")
        n=state["phase"]
        if n in (503,302):
            self.send_response(n)
            if n==302:
                self.send_header("Location",base+"/not-followed")
            self.send_header("Content-Length","0")
            self.end_headers()
            return
        if self.path=="/shirt":
            data={"@context":"https://schema.org","@type":"Product","name":"Field Shirt",
                "offers":[{"@type":"Offer","name":color,"availability":"https://schema.org/"+availability,
                    "price":28,"priceCurrency":"USD"} for color,availability in [
                    ("Blue","InStock" if n>=2 else "OutOfStock"),("Red","InStock" if n==1 else "OutOfStock")]]}
        elif self.path in ("/releases","/releases?view=final"):
            data={"id":"linux","status":"ready" if n>=2 else "pending","untracked":n}
        else:
            self.send_error(404)
            return
        data["privateMarker"]="NEVER-SEND-THIS-BODY"
        body=json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)

class Model(h.Replay):
    def do_POST(self):
        payload=self.rfile.read(int(self.headers["Content-Length"]))
        observed=b"source_input_json" in payload and prompt.encode() in payload
        if observed:
            state["turns"]+=1
            for token in ([b"Field Shirt",b"back in stock",b"USD 28"] if stock else [b"HTTPS content changed."]):
                if token not in payload:
                    state["errors"].append("missing "+str(token))
            if b"NEVER-SEND-THIS-BODY" in payload or host.encode() in payload:
                state["errors"].append("unexpected response or URL")
        h.REPLIES=["Blue is available." if stock else "Release changed."] if observed else ["Ready."]
        self.rfile=io.BytesIO(payload)
        super().do_POST()

def press(p,text):
    item=p.get_by_role("button",name=text,exact=True).first
    expect(item).to_be_enabled(timeout=10000)
    click(p,item)

def open_tasks(p):
    tab(p,"Computer")
    click(p,p.locator(".hv-desk").get_by_text("Schedule",exact=True))

def dialog(p):
    dlg=p.get_by_role("dialog",name="Web watch")
    expect(dlg).to_be_visible()
    return dlg

def panel(p):
    row=p.locator(".bt-task-copy").filter(has_text=title)
    expect(row).to_be_visible()
    if row.get_attribute("aria-expanded")!="true":
        click(p,row)
    press(p,"Web watch")
    return dialog(p)

def task(p):
    tasks=api(p,"schedules")["tasks"]
    assert len(tasks)==1 and tasks[0]["trigger"]=="web" and not tasks[0].get("scheduledAt")
    return tasks[0]

def verify(p):
    entry=task(p)
    records=api(p,"hive-routine",action="history",id=entry["id"],sessionId=entry["sessionId"])["records"]
    assert len(records)==state["turns"]==1 and not state["errors"],state["errors"]
    return records[0]["messageId"]

def first(p,root):
    h.choose(p,mode="Dark" if stock else "Light")
    bot=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=bot,name="Lead",model=h.MODEL)
    open_tasks(p)
    press(p,"New task")
    form=p.locator(".bt-task-form")
    form.get_by_placeholder("Morning briefing").fill(title)
    form.locator("textarea").fill(prompt)
    click(p,form.get_by_role("button",name="Web",exact=True))
    h.shot(p,"new")
    press(p,"Set up watch")
    dlg=dialog(p)
    if stock:
        press(p,"Product restock")
    address=dlg.get_by_label("Public URL")
    address.fill("https://127.0.0.1/blocked")
    press(p,"Review")
    expect(dlg.get_by_role("alert")).to_contain_text("public HTTPS")
    h.shot(p,"private")
    address.fill(url)
    dlg.get_by_label("Variant" if stock else "JSON fields").fill("Blue" if stock else "id, status")
    minutes=dlg.get_by_role("spinbutton")
    minutes.fill("4")
    expect(dlg.get_by_role("button",name="Review",exact=True)).to_be_disabled()
    minutes.fill("5")
    press(p,"Review")
    expect(dlg).to_contain_text(url)
    press(p,"Back")
    h.shot(p,"source")
    press(p,"Review")
    expect(dlg).to_contain_text(url)
    assert not state["reads"] and not api(p,"schedules")["tasks"]
    print("PASS private address rejected, back and review without any GET or saved task")
    h.shot(p,"review")
    press(p,"Start watching")
    expect(dlg).to_have_count(0,timeout=18000)
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 0")
    if stock:
        expect(dlg).to_contain_text("Out of stock")
    assert len(state["reads"])==1
    if faults:
        state["phase"]=503
        press(p,"Check now")
        expect(dlg).to_contain_text("retry automatically")
        assert task(p)["status"]=="active" and len(state["reads"])==2
        h.shot(p,"retry")
        state["phase"]=302
        press(p,"Check now")
        expect(dlg).to_contain_text("Redirects are blocked")
        expect(dlg).to_contain_text("Paused")
        assert task(p)["status"]=="paused" and len(state["reads"])==3 and not state["turns"]
        h.shot(p,"paused")
        press(p,"Change")
        dlg.get_by_label("Public URL").fill(url+"?view=final")
        state["phase"]=0
        press(p,"Review")
        press(p,"Start watching")
        expect(dlg).to_have_count(0)
        assert task(p)["status"]=="active" and len(state["reads"])==4
        assert state["reads"][-1]=="/releases?view=final"
        dlg=panel(p)
        expect(dlg).to_contain_text("Deliveries 0")
        h.shot(p,"corrected")
        print("PASS 503 leaves task active, 302 refused without follow, visible pause, explicit correction resumed with fresh baseline")
        return
    state["phase"]=1
    press(p,"Check now")
    expect(dlg.get_by_role("button",name="Check now")).to_be_enabled()
    expect(dlg).to_contain_text("Watching for changes")
    assert len(state["reads"])==2 and state["turns"]==0
    h.shot(p,"quiet")
    print("PASS real public-check transport over isolated TLS, ignored untracked change or different variant")
    state["phase"]=2
    if "auto" in sys.argv:
        print("Waiting for a real five-minute check without input")
    else:
        press(p,"Check now")
    expect(dlg).to_contain_text("Delivered to chat",timeout=350000 if "auto" in sys.argv else 15000)
    expect(dlg).to_contain_text("Deliveries 1")
    expect(dlg).to_contain_text("Field Shirt" if stock else "HTTPS content changed.")
    h.shot(p,"changed")
    press(p,"Close")
    press(p,"Deliveries")
    expect(p.get_by_role("button",name="Show reply",exact=True)).to_be_visible(timeout=20000)
    state["receipt"]=verify(p)
    press(p,"Show reply")
    expect(p.get_by_text("Blue is available." if stock else "Release changed.",exact=True).first).to_be_visible()
    h.shot(p,"reply")
    print("PASS single real DSH turn and chat receipt, no URL or raw response in replay request")

def again(p,root):
    open_tasks(p)
    dlg=panel(p)
    if faults:
        expect(dlg).to_contain_text("view=final")
        press(p,"Check now")
        expect(dlg).to_contain_text("Watching for changes")
        press(p,"Close")
        press(p,"Delete task")
        press(p,"Click again to delete")
        expect(p.locator(".bt-task-copy")).to_have_count(0)
        assert len(state["reads"])==5 and not state["turns"] and not state["errors"] and not cu.errors
        print("PASS corrected URL persisted over restart, zero DSH calls for recovery or unchanged content")
        return
    expect(dlg).to_contain_text("Deliveries 1")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for changes")
    assert len(state["reads"])==4 and verify(p)==state["receipt"]
    press(p,"Change")
    expect(dlg.get_by_label("Public URL")).to_have_value(url)
    dlg.get_by_role("spinbutton").fill("10")
    press(p,"Review")
    press(p,"Start watching")
    expect(dlg).to_have_count(0)
    dlg=panel(p)
    expect(dlg).to_contain_text("Every 10 min")
    assert verify(p)==state["receipt"] and len(state["reads"])==5
    h.shot(p,"revised")
    press(p,"Close")
    press(p,"Pause task")
    expect(p.get_by_role("button",name="Resume task",exact=True)).to_be_visible()
    item=task(p)
    assert item["status"]=="paused"
    press(p,"Delete task")
    press(p,"Click again to delete")
    expect(p.locator(".bt-task-copy")).to_have_count(0)
    assert len(state["reads"])==5 and not cu.errors and not state["errors"]
    print("PASS restart quiet, change with new consent, receipt retained, pause and delete. TLS GETs:",state["reads"])

def main():
    assert socket.if_nameindex()==[(1,"lo")],"requires private network namespace"
    with tempfile.TemporaryDirectory() as home:
        key,cert=Path(home)/"key.pem",Path(home)/"cert.pem"
        subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1","-subj","/CN="+host,
            "-addext","subjectAltName=IP:"+host,"-keyout",key,"-out",cert],stderr=subprocess.DEVNULL,check=True)
        tls=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls.load_cert_chain(cert,key)
        server=h.ThreadingHTTPServer((host,443),Site)
        server.socket=tls.wrap_socket(server.socket,server_side=True)
        Thread(target=server.serve_forever,daemon=True).start()
        # Limit trust to the fixture's Electron child. No TLS checks disabled.
        original=subprocess.Popen
        def spawn(args,*a,**kw):
            if isinstance(args,list) and args and args[0]==h.APP/"dsbot":
                kw["env"]={**kw["env"],"NODE_EXTRA_CA_CERTS":str(cert)}
            return original(args,*a,**kw)
        cu.Model=Model
        cu.exercise=checked(first)
        cu.restart=checked(again)
        print("PASS loopback only, private TLS server, no external route")
        try:
            with patch("subprocess.Popen",spawn):
                cu.main()
        finally:
            server.shutdown()
            server.server_close()

if __name__=="__main__":
    main()
