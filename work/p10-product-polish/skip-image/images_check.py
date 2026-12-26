"""Real image chips, DSH history and offline model requests on private displays."""
import sys, json, hashlib, zlib, struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"inbox"))
from inbox import api, checked, click, cu, expect, h, row
from threading import Lock
log=[]
state={}
baseline="baseline" in sys.argv[3:]
upgrade="upgrade" in sys.argv[3:]
lock=Lock()

def sample(name,color):
    def chunk(k,data):
        return struct.pack(">I",len(data))+k+data+struct.pack(">I",zlib.crc32(k+data))
    data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",96,64,8,2,0,0,0))
    data+=chunk(b"IDAT",zlib.compress((b"\0"+bytes(color)*96)*64))+chunk(b"IEND",b"")
    return dict(name=name,mimeType="image/png",buffer=data)

a=sample("amber.png",(230,156,35))
b=sample("blue.png",(30,127,230))
def record(body):
    images=[]
    text=[]
    for msg in body["messages"]:
        content=msg["content"]
        for x in content if isinstance(content,list) else [content]:
            if isinstance(x,str):text.append(x)
            elif x.get("type")=="image_url":
                images.append(hashlib.sha256(x["image_url"]["url"].encode()).hexdigest()[:12])
            elif "text" in x:text.append(x["text"])
    with lock:
        if body.get("tools"): log.append((images,"\n".join(text)))
    return None

def send(p,text,pics=()):
    if pics:
        p.locator(".dsb-composer input[type=file]").set_input_files(list(pics))
        for f in pics:expect(p.locator(".dsb-attach-rail").get_by_role("button",name=f["name"],exact=True)).to_be_visible()
        expect(p.locator(".dsb-send")).to_be_enabled()
    field=p.locator(".dsb-composer textarea")
    field.fill(text)
    before=len(log)
    field.press("Enter")
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=text).last).to_be_visible(timeout=14000)
    for _ in range(150):
        if any(text in t for _,t in log[before:]):break
        p.wait_for_timeout(100)
    p.wait_for_timeout(2200)
    data=[pair for pair in log[before:] if text in pair[1]]
    assert data,(text,len(log)-before)
    imgs,t=data[-1]
    for ids,body in data:
        print(text,"images",ids,"skipped",body.count("skipped by the sender"),
              "amber headers",body.count('[Image "amber.png"'),"blue headers",body.count('[Image "blue.png"'))
    if not baseline and text in {"Direct followup","Group followup","After restart","Group restart","Old direct","Old room"}:
        for ids,body in data:
            assert ids==[state["blue"]],ids
            assert "[image: amber.png (skipped by the sender)]" in body
            assert '[Image "amber.png"' not in body and "9b7c9f5a" not in body
        print("PASS only blue reaches the model, amber has marker and no original path or OCR header")
    return imgs,t

def change(p,name):
    trigger=p.get_by_role("button",name="Images for the model",exact=True).first
    expect(trigger).to_be_visible()
    click(p,trigger)
    action=p.get_by_role("button",name="Skip amber.png for the model",exact=True)
    expect(action).to_be_visible()
    h.shot(p,name+"-menu")
    p.keyboard.press("Escape")
    expect(action).not_to_be_visible()
    click(p,trigger)
    click(p,action)
    expect(trigger).to_contain_text("Skipped 1 / 2",timeout=7000)
    h.shot(p,name+"-skipped")
    click(p,trigger)
    expect(p.get_by_role("button",name="amber.png will be skipped in future turns",exact=True)).to_be_disabled()
    expect(p.get_by_role("button",name="Skip blue.png for the model",exact=True)).to_be_enabled()
    p.keyboard.press("Escape")
    image=p.locator('.dsb-uimg[alt="amber.png"]').first
    expect(image).to_be_visible()
    click(p,image)
    expect(p.get_by_role("button",name="Copy image",exact=True)).to_be_visible()
    h.shot(p,name+"-original")
    p.keyboard.press("Escape")
    print("PASS Escape, single attachment skip, remaining action active, original visible",name)

def first(p,root):
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1600)
    bots=api(p,"state",since=0)["bots"]
    api(p,"create-room",name="Launch",members=[r["id"] for r in bots],admin=lead,greet=False,workDir=str(root))
    h.choose(p,mode="Light")
    click(p,row(p,"Nova"))
    ids,_=send(p,"Compare samples",[a,b])
    assert len(set(ids))==2
    state["amber"],state["blue"]=ids
    h.shot(p,"private")
    if not baseline:change(p,"private")
    after,_=send(p,"Direct followup")
    if baseline:assert after==ids
    click(p,row(p,"Launch"))
    h.choose(p,mode="Dark")
    group,_=send(p,"Group samples",[a,b])
    assert group==ids,group
    h.shot(p,"team")
    if not baseline:change(p,"team")
    after,_=send(p,"Group followup")
    if baseline:assert after==ids
    assert not cu.errors

def again(p,root):
    click(p,row(p,"Nova"))
    if not baseline:expect(p.locator(".hv-image-access").first).to_contain_text("Skipped 1 / 2")
    ids,_=send(p,"After restart")
    again,_=send(p,"Second upload",[a])
    assert again==ids+[state["amber"]],again
    h.shot(p,"resend")
    click(p,row(p,"Launch"))
    if not baseline:expect(p.locator(".hv-image-access").first).to_contain_text("Skipped 1 / 2")
    group,_=send(p,"Group restart")
    assert group==ids,group
    print("PASS restart and new copy of same bytes is independently visible")
    assert not cu.errors

def migrate(p,root):
    for name,tag,case in (("Nova","private","Old direct"),("Launch","team","Old room")):
        click(p,row(p,name))
        change(p,tag)
        send(p,case)
    print("PASS skipped images posted before the upgrade, both chat types")

def rollback(p,root):
    count=len(log)
    for name in ("Nova","Launch"):
        click(p,row(p,name))
        expect(p.locator('.dsb-uimg[alt="amber.png"]').first).to_be_visible()
        expect(p.locator(".hv-image-access")).to_have_count(0)
    assert len(log)==count
    print("PASS #119 reopened both histories offline without sending a turn. It cannot enforce skipped images.")

def switch(pw,home,run,**kwargs):
    global baseline
    if not state:
        h.APP=old
        baseline=True
        desktop(pw,home,run,**kwargs)
        return
    baseline=False
    for app,test in [(new,migrate),(old,rollback)]:
        h.APP=app
        desktop(pw,home,lambda p:checked(test)(p,home/"workspace/Hive Desk"),**kwargs)
    h.APP=new
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if upgrade:
        old=Path(sys.argv[sys.argv.index("upgrade")+1]).resolve(strict=True)
        assert old!=h.APP and not (old/"resources/app/node_modules/ds-bot/src/host/skip-image.mjs").exists()
        desktop,new=h.desktop,h.APP
        h.desktop=switch
    cu.decide=record
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
