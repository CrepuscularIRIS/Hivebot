"""Drive the installed DS-Bot gallery and inspect the private model's image payloads."""
import base64
from pathlib import Path
import sys
import hashlib
import struct
import zlib

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, log

baseline="baseline" in sys.argv[3:]
lost="lost" in sys.argv[3:]
def photo(name,rgb):
    def chunk(k,data):
        return struct.pack(">I",len(data))+k+data+struct.pack(">I",zlib.crc32(k+data))
    data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",640,400,8,2,0,0,0))
    data+=chunk(b"IDAT",zlib.compress((b"\0"+bytes(rgb)*640)*400))+chunk(b"IEND",b"")
    return dict(name=name,mimeType="image/png",buffer=data)

blue=photo("ocean.png",(26,112,212))
gold=photo("sand.png",(245,198,100))
bodies={}
answers={}
def observe(body):
    if body.get("tools"):
        for msg in body["messages"]:
            parts=msg["content"]
            if not isinstance(parts,list):continue
            for part in parts:
                if part.get("type")=="image_url":
                    url=part["image_url"]["url"]
                    bodies[hashlib.sha256(url.encode()).hexdigest()[:12]]=url
    return record(body)

def button(p,name):
    return p.get_by_role("button",name=name,exact=True)

def picture(p,name):
    return p.locator('.dsb-uimg[alt="'+name+'"]').first

def stroke(p,field,x,y,endX,endY):
    box=field.bounding_box()
    def point(a,b):return box["x"]+a*box["width"],box["y"]+b*box["height"]
    p.mouse.move(*point(x,y))
    p.mouse.down()
    p.mouse.move(*point(endX,endY),steps=9)
    p.mouse.up()

def open_photo(p):
    click(p,picture(p,"ocean.png"))
    expect(button(p,"Copy image")).to_be_visible()
    expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","ocean.png")

def exercise(p,name,room):
    tag="team" if room else "private"
    click(p,row(p,name))
    h.choose(p,mode="Dark" if room else "Light")
    ids,_=send(p,"Show these colours "+name,[blue,gold])
    assert len(ids)==2 and len(set(ids))==2
    open_photo(p)
    if baseline:
        expect(button(p,"Mark up")).to_have_count(0)
        expect(button(p,"Next image")).to_have_count(0)
        h.shot(p,"before-"+tag)
        p.keyboard.press("Escape")
        return
    img=p.locator(".dsb-lightbox-img")
    expect(button(p,"Mark up")).to_be_visible()
    h.shot(p,"gallery-"+tag)
    strip=p.locator(".hv-gallery-thumb").first
    expect(strip).to_have_css("transition-duration","0.3s, 0.3s")
    p.emulate_media(reduced_motion="reduce")
    expect(strip).to_have_css("transition-duration","0s")
    p.emulate_media(reduced_motion="no-preference")
    old_node=strip.element_handle()
    p.keyboard.press("Control+ArrowRight")
    expect(img).to_have_attribute("alt","ocean.png")
    p.keyboard.press("ArrowLeft")
    expect(img).to_have_attribute("alt","sand.png")
    assert old_node.evaluate("e=>e.isConnected")
    print("PASS carousel same DOM node, 300 ms transform and opacity, reduced motion 0 ms")
    click(p,button(p,"Next image"))
    expect(img).to_have_attribute("alt","ocean.png")
    click(p,button(p,"Show sand.png"))
    expect(img).to_have_attribute("alt","sand.png")
    click(p,button(p,"Previous image"))
    expect(img).to_have_attribute("alt","ocean.png")
    click(p,button(p,"Zoom in"))
    expect(button(p,"Reset zoom")).to_have_text("150%")
    stroke(p,img,.5,.5,.57,.47)
    assert "translate(0px, 0px)" not in img.get_attribute("style")
    click(p,button(p,"Reset zoom"))
    expect(button(p,"Reset zoom")).to_have_text("100%")
    print("PASS arrows wrap, modified keys ignored, thumbnails, zoom, drag and reset",tag)
    field=p.get_by_role("application",name="Mark a spot")
    note=lambda n:p.get_by_role("textbox",name="Note "+str(n),exact=True)
    count=len(log)
    click(p,button(p,"Mark up"))
    expect(field).to_be_visible()
    field.focus()
    p.keyboard.press("ArrowLeft")
    p.keyboard.press("Enter")
    expect(note(1)).to_be_focused()
    note(1).fill("Discarded")
    p.keyboard.press("Escape")
    expect(img).to_have_attribute("alt","ocean.png")
    assert len(log)==count
    click(p,button(p,"Mark up"))
    expect(field).to_be_visible()
    expect(note(1)).to_have_count(0)
    submit=p.locator(".hv-mark-bar .bt-primary")
    expect(submit).to_be_disabled()
    stroke(p,field,.2,.2,.2,.2)
    expect(note(1)).to_have_count(0)
    stroke(p,field,.2,.24,.44,.35)
    expect(note(1)).to_be_focused()
    expect(submit).to_be_disabled()
    note(1).fill("Follow line "+tag)
    click(p,button(p,"Box"))
    stroke(p,field,.85,.8,.55,.46)
    expect(note(2)).to_be_focused()
    click(p,button(p,"Pin"))
    click(p,field)
    expect(note(3)).to_be_focused()
    click(p,button(p,"Undo"))
    expect(note(3)).to_have_count(0)
    field.focus()
    p.keyboard.press("ArrowDown")
    p.keyboard.press("Space")
    expect(note(3)).to_be_focused()
    note(3).fill("Check pin @Nova")
    expect(submit).to_be_enabled()
    h.shot(p,"marks-"+tag)
    print("PASS Esc discards, tiny mark ignored, stroke, box, pin, undo, keyboard pin and note focus",tag)
    start=len(log)
    attempts=[]
    prepared=[]
    def intercept(route):
        data=route.request.post_data_json if route.request.method=="POST" else {}
        if data.get("endpoint")=="image-markup" and data["payload"]["op"]=="prepare":
            prepared.append(True)
        if data.get("endpoint")=="send":
            payload=data["payload"]
            attempts.append((payload["requestId"],payload["images"]))
            if len(attempts)==1:
                response=route.fetch()
                assert response.json()["value"] is True
                route.abort("connectionclosed")
                return
        route.continue_()
    if lost:p.route("**/api/bot",intercept)
    click(p,submit)
    if lost:
        expect(p.locator(".hv-mark-note[role=alert]")).to_be_visible()
        expect(note(1)).to_have_value("Follow line "+tag)
        h.shot(p,"retry-"+tag)
        click(p,submit)
        p.unroute("**/api/bot",intercept)
        assert len(prepared)==1 and len(attempts)==2 and attempts[0]==attempts[1]
        print("PASS retry after host accepted but response dropped, same request and one image pair",tag)
    expect(field).to_have_count(0,timeout=12000)
    for _ in range(150):
        if any("Follow line "+tag in s for _,s in log[start:]):break
        p.wait_for_timeout(100)
    p.wait_for_timeout(1900)
    texts=[(i,t) for i,t in log[start:] if "Follow line "+tag in t]
    assert texts,(len(log)-start,cu.errors)
    for imgs,txt in texts:
        print("model",tag,imgs,"numbered notes", "3. Check pin" in txt, "escaped mention","@\u200bNova" in txt)
        assert "1. Follow line "+tag in txt and "3. Check pin" in txt and "Discarded" not in txt
        assert ("@\u200bNova" if room else "@Nova") in txt
        assert imgs[:2]==ids and len(imgs)==4 and imgs[2]==ids[0] and imgs[3] not in ids
        data=base64.b64decode(bodies[imgs[3]].split(",",1)[1])
        assert data.startswith(b"\x89PNG") and struct.unpack(">II",data[16:24])==(640,400)
    expect(p.locator('.dsb-uimg[alt="ocean-marked.png"]')).to_have_count(1)
    answers[name]=texts[-1][0]
    h.shot(p,"sent-"+tag)
    print("PASS original bytes reused, distinct marked PNG and notes 1 + 3 in one message",tag)
    assert not cu.errors

def stack(p,name,restarted=False):
    click(p,row(p,name))
    if not restarted:
        pictures=[blue,gold,photo("green.png",(0,117,97)),photo("violet.png",(130,71,200))]
        ids,_=send(p,"Gallery "+name,pictures)
        assert len(set(ids))==4
    top=button(p,"Show all 4 pictures")
    expect(top).to_be_visible()
    assert top.get_attribute("data-hv-more")=="+2"
    expect(p.locator(".dsb-uimg")).to_have_count(3)
    h.shot(p,"four-"+name)
    click(p,top)
    expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","green.png")
    p.keyboard.press("ArrowRight")
    expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","violet.png")
    expect(p.locator(".hv-gallery-bottom")).to_contain_text("4 / 4")
    p.wait_for_timeout(400)
    h.shot(p,"fourth-"+name)
    print("PASS fourth image reachable from third +2 tile", name,"restart",restarted)
    if not restarted:
        count=len(log)
        click(p,button(p,"Mark up"))
        area=p.get_by_role("application",name="Mark a spot")
        for n in range(1,21):
            area.focus()
            p.keyboard.press("Enter")
            expect(p.get_by_role("textbox",name="Note "+str(n),exact=True)).to_be_focused()
        area.focus()
        p.keyboard.press("Enter")
        inputs=p.locator(".hv-mark-notes input")
        expect(inputs).to_have_count(20)
        inputs.last.fill("x"*501)
        assert len(inputs.last.input_value())==500
        click(p,button(p,"Cancel"))
        expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","violet.png")
        assert len(log)==count
        print("PASS 20 mark cap, 500 character limit, cancel kept gallery selection and did not send")
    p.keyboard.press("Escape")
    expect(p.locator(".dsb-lightbox-img")).to_have_count(0)
    assert not cu.errors

def first(p,root):
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1600)
    bots=api(p,"state",since=0)["bots"]
    api(p,"create-room",name="Launch",members=[r["id"] for r in bots],admin=lead,greet=False,workDir=str(root))
    if "stack" in sys.argv[3:]:
        for name in ("Nova","Launch"):stack(p,name)
    else:
        exercise(p,"Launch",True)
        exercise(p,"Nova",False)

def again(p,root):
    if "stack" in sys.argv[3:]:
        for name in ("Nova","Launch"):stack(p,name,True)
        return
    for name in ("Nova","Launch"):
        click(p,row(p,name))
        if baseline:
            expect(picture(p,"ocean.png")).to_be_visible()
            continue
        click(p,picture(p,"ocean-marked.png"))
        expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","ocean-marked.png")
        expect(p.locator(".hv-gallery-bottom")).to_contain_text("3 / 3")
        h.shot(p,"restart-"+name)
        p.keyboard.press("Escape")
        ids,_=send(p,"Review "+name)
        assert ids==answers[name]
        print("PASS restart kept both uploads and one marked copy, deduplicated carousel",name)
    assert not cu.errors

def old_view(p,root):
    before=len(log)
    for name in ("Nova","Launch"):
        click(p,row(p,name))
        click(p,picture(p,"ocean-marked.png"))
        expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","ocean-marked.png")
        expect(button(p,"Mark up")).to_have_count(0)
        h.shot(p,"old-"+name)
        p.keyboard.press("Escape")
    assert len(log)==before and not cu.errors
    print("PASS #120 can reopen marked PNG in both chats without another send")

def missing_image(p,root):
    click(p,row(p,"Nova"))
    count=len(log)
    def deny(route):
        req=route.request.post_data_json if route.request.method=="POST" else {}
        if req.get("endpoint")=="image" and not req["payload"].get("preview"):
            route.fulfill(json={"ok":False,"error":{"code":"bot/not-found","message":"Not found"}})
        else:route.continue_()
    p.route("**/api/bot",deny)
    click(p,picture(p,"ocean-marked.png"))
    retry=button(p,"Retry image")
    expect(retry).to_be_visible()
    expect(button(p,"Mark up")).to_have_count(0)
    h.shot(p,"load-error")
    p.unroute("**/api/bot",deny)
    click(p,retry)
    expect(p.locator(".dsb-lightbox-img")).to_have_attribute("alt","ocean-marked.png")
    expect(button(p,"Mark up")).to_be_visible()
    p.keyboard.press("Escape")
    assert len(log)==count
    print("PASS missing image recovered via Retry image, no model request")

def switch(pw,home,run,**kwargs):
    if answers:
        h.APP=old
        desktop(pw,home,lambda p:checked(old_view)(p,home/"workspace/Hive Desk"),**kwargs)
        h.APP=new
        desktop(pw,home,lambda p:checked(missing_image)(p,home/"workspace/Hive Desk"),**kwargs)
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if "rollback" in sys.argv[3:]:
        old=Path(sys.argv[sys.argv.index("rollback")+1]).resolve(strict=True)
        assert old!=h.APP and not (old/"resources/app/node_modules/ds-bot/src/host/image-markup.mjs").exists()
        desktop,new=h.desktop,h.APP
        h.desktop=switch
    cu.decide=observe
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
