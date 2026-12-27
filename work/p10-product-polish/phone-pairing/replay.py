"""Run only under quiet-replay. Never write the QR pixels or URI to disk."""
import io
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import time
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance,api,click,checked,cu,expect,h

mode=sys.argv[3]
if len(sys.argv)>4:sys.path.insert(0,sys.argv[4])
import zxingcpp
zh=mode=="zh"
node=h.APP/"resources/primary-runtime/dependencies/node/bin/node"
if mode in ("lan","https"):
    assert {line.split(":")[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]}=={"lo","wifi-test"}
    assert not subprocess.check_output(["ip","route","show","default"])
    assert subprocess.check_output(["ip","-d","link","show","wifi-test"]).find(b"dummy")>=0
    print("PASS private dummy IPv4 and loopback only, no default route")
def l(en,cn):return cn if zh else en

def shot(p,name):
    p.wait_for_timeout(380)
    p.screenshot(path=h.OUT/(name+".png"),mask=[p.locator(".bt-phone-qr")],mask_color="#777")
h.shot=shot

def view(p):
    return api(p,"state",since=0)["phone"]

def open_phone(p):
    if zh:
        click(p,p.locator(".bt-account").first)
        click(p,p.locator(".bt-menu").get_by_text("设置",exact=True))
        click(p,p.locator(".bt-settings-nav").get_by_text("连接",exact=True))
    else:h.prefs(p,"Connect")
    click(p,p.locator("#bt-anchor-phone"))
    expect(p.locator(".bt-phone")).to_be_visible()
    p.wait_for_timeout(650)

def button(p,name):
    return p.locator(".bt-phone").get_by_role("button",name=name,exact=True).first

def switch(p):
    click(p,p.locator(".bt-phone").get_by_role("switch",name=l("Phone access","手机访问"),exact=True))

def scan(p,first=False):
    click(p,button(p,l("Turn on & pair","开启并配对") if first else l("Show QR code","显示二维码")))
    qr=p.locator(".bt-phone-qr")
    expect(qr).to_be_visible(timeout=15000)
    qr.scroll_into_view_if_needed()
    p.wait_for_timeout(650)
    info=view(p)
    assert info["listening"]["host"]==("192.168.77.1" if mode=="lan" else "127.0.0.1")
    assert info["status"]=="online"
    image=Image.open(io.BytesIO(qr.screenshot())).convert("RGB")
    result=zxingcpp.read_barcode(image)
    if not result:result=zxingcpp.read_barcode(image.resize((736,736),Image.Resampling.NEAREST))
    assert result and result.text==info["pairing"]["uri"]
    remaining=info["pairing"]["expiresAt"]-time.time()*1000
    assert 270000<remaining<=300000
    print("PASS scanned rendered QR, 5 minute window",mode)
    return result.text

def exercise(p,root):
    if mode!="https":return connect(p,root,None,None)
    home=root.parents[1]
    assert home.name.startswith("hive-agent-")
    cert=home/"test.crt"
    key=home/"test.key"
    subprocess.run(["openssl","req","-x509","-newkey","rsa:2048","-nodes","-days","1","-subj",
                    "/CN=127.0.0.1","-addext","subjectAltName=IP:127.0.0.1",
                    "-keyout",key,"-out",cert],check=True,stderr=subprocess.DEVNULL)
    with subprocess.Popen([node,Path(__file__).with_name("proxy.mjs"),cert,key],
                          stdout=subprocess.PIPE,text=True) as proxy:
        try:connect(p,root,str(int(proxy.stdout.readline())),cert)
        finally:proxy.terminate()

def connect(p,root,port,cert):
    home=root.parents[1]
    assert home.name.startswith("hive-agent-")
    p.wait_for_timeout(950)
    initial=api(p,"state",since=0)
    assert not initial["phone"]["on"] and not initial["api"]["enabled"]
    from urllib.parse import urlsplit
    from http.client import HTTPConnection
    addr=urlsplit(p.url)
    assert addr.hostname=="127.0.0.1"
    client=HTTPConnection(addr.hostname,addr.port,timeout=3)
    try:
        client.request("GET","/")
        assert client.getresponse().status==401
    finally:client.close()
    print("PASS local team anonymous 401, authenticated state, default API and phone off")
    assert not initial["phone"]["phones"]
    appearance(p,"Dark" if zh else "Light")
    if zh:
        h.prefs(p,"General")
        row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(800)
        click(p,row.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
    open_phone(p)
    direct=button(p,l("Direct","直连"))
    if mode=="before":
        expect(direct).to_have_count(0)
        shot(p,"before")
        print("PASS #155 desktop, default off, no direct mode")
        return
    click(p,direct)
    expect(direct).to_have_attribute("aria-pressed","true")
    expect(p.get_by_text(l("This computer only","仅此电脑"),exact=True).first).to_be_visible()
    assert not view(p)["on"] and view(p)["mode"]=="direct"
    shot(p,l("direct","zh-direct"))
    env=dict(os.environ)
    if mode in ("lan","https"):
        click(p,p.get_by_label("Connect via",exact=True).first)
        option="Same network · 192.168.77.1" if mode=="lan" else "HTTPS address"
        click(p,p.get_by_role("option",name=option,exact=True))
        if cert:
            field=p.locator("input[aria-label='HTTPS address']")
            field.fill("http://invalid.example")
            switch(p)
            expect(p.locator(".bt-phone-error")).to_be_visible()
            assert not view(p)["on"]
            shot(p,"bad-https")
            field.fill("https://127.0.0.1:"+port)
            expect(p.locator(".bt-phone-error")).to_have_count(0)
            env["NODE_EXTRA_CA_CERTS"]=str(cert)
        shot(p,mode)
    with subprocess.Popen([node,Path(__file__).with_name("peer.mjs"),h.APP,mode,port or ""],env=env,
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True) as child:
        def peer(op,name,uri=None):
            child.stdin.write(json.dumps(dict(op=op,name=name,uri=uri))+"\n")
            child.stdin.flush()
            assert select.select([child.stdout],[],[],14)[0]
            result=child.stdout.readline().strip()
            assert result=="pass",op+" "+result
            print("PASS peer",op,name)
        try:
            link=scan(p,True)
            if mode=="expiry":
                deadline=view(p)["pairing"]["expiresAt"]
                p.wait_for_timeout(max(0,deadline-time.time()*1000)+1600)
                expect(p.locator(".bt-phone-qr")).to_have_count(0)
                peer("reject","Expired",link)
                shot(p,"expired")
                print("PASS elapsed real 5 minute expiry")
                switch(p)
                return
            if mode=="main":
                click(p,button(p,"Copy phone link"))
                expect(button(p,"Copied")).to_be_visible()
                assert p.evaluate("navigator.clipboard.readText()")==link
                print("PASS private clipboard matches decoded DS Bot link")
                shot(p,"code")
                click(p,button(p,"Cancel"))
                expect(p.locator(".bt-phone-qr")).to_have_count(0)
                peer("reject","Cancelled",link)
                link=scan(p)
            peer("pair","Desk phone",link)
            peer("reject","Repeat",link)
            expect(p.locator(".bt-phone-qr")).to_have_count(0)
            who=p.locator(".bt-set-row").filter(has_text="Desk phone")
            expect(who).to_contain_text(l("Connected","已连接"))
            who.scroll_into_view_if_needed()
            shot(p,l("paired","zh-paired"))
            if mode=="main":
                peer("rejoin","Desk phone",link)
                second=scan(p)
                peer("pair","Travel phone",second)
                expect(p.get_by_text("Travel phone",exact=True)).to_be_visible()
                click(p,who.get_by_role("button",name="Remove",exact=True))
                expect(who).to_have_count(0)
                peer("disconnect","Desk phone")
                peer("revoked","Desk phone",link)
                peer("check","Travel phone")
                link=scan(p)
                peer("pair","Home phone",link)
                expect(p.get_by_text("Home phone",exact=True)).to_be_visible()
                both=p.locator(".bt-phone [data-setting='phone-devices']")
                both.scroll_into_view_if_needed()
                for label in ["Travel phone","Home phone"]:
                    expect(both.locator(".bt-set-row").filter(has_text=label)).to_contain_text("Connected")
                shot(p,"two")
            switch(p)
            confirm=button(p,l("Turn off and remove all","关闭并全部移除"))
            expect(confirm).to_be_visible()
            shot(p,l("confirm","zh-confirm"))
            click(p,button(p,l("Cancel","取消")))
            names=["Desk phone"] if mode!="main" else ["Travel phone","Home phone"]
            for name in names:peer("check",name)
            switch(p)
            click(p,confirm)
            expect(confirm).to_have_count(0)
            p.wait_for_timeout(750)
            off=view(p)
            assert not off["on"] and not off["phones"] and off["pairing"] is None and "listening" not in off
            for name in names:peer("disconnect",name)
            shot(p,l("off","zh-off"))
            print("PASS cancelled and confirmed disconnect, all removed, no listener")
            assert not cu.errors
        finally:
            child.stdin.close()
            try:child.wait(timeout=2)
            except subprocess.TimeoutExpired:child.kill()

def again(p,root):
    info=view(p)
    assert not info["on"] and not info["phones"] and not info["pairing"]
    if mode!="before":assert info["mode"]=="direct"
    print("PASS restart off, no retained pairing, no paired devices")
    if mode=="main":
        open_phone(p)
        shot(p,"restart")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if not (h.OUT/"restart.png").is_file():return
    assert home.name.startswith("hive-agent-") and old!=h.APP
    current=h.APP
    h.APP=old
    def previous(p,root):
        state=view(p)
        assert not state["on"] and not state["phones"] and not state["pairing"]
        open_phone(p)
        expect(button(p,"Direct")).to_have_count(0)
        shot(p,"rollback")
        print("PASS #155 reopens same team, no listener or automatic pairing")
    try:desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
    finally:h.APP=current

if mode=="main" and len(sys.argv)>5:
    old=Path(sys.argv[5]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.Model=h.Replay
cu.exercise=checked(exercise)
cu.restart=checked(again)
cu.main()
