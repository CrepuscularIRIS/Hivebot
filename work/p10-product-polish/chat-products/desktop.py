"""Exercise a real local DSH process with a deterministic model and synthetic product photos."""
from pathlib import Path
import base64
import io
import json
import sys
import time
from threading import Lock
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, log

mode=sys.argv[3]
group=mode=="group"
chat="Launch" if group else "Nova"
prompt="Compare the two desk accessories." if mode!="extras" else "Show my saved items."
pending={}
steps=[]
sent=False
photos=[]
guard=Lock()
active=last_write=0
store="https://store.example.com/"
args={"items":[
    dict(title="Orbit desk lamp",variant="Sand",href=store+"lamp",store="Studio",price="$68",rating=4.8,reviews=126,
         images=[store+"lamp.png",store+"side.png",store+"lamp.png"]),
    dict(title="Echo headphones",store="Sound Lab",href="https://audio.example.com/echo",price="$119",rating=4.6,
         reviews=1,images=[store+"headphones.png"]),
]}
if mode=="extras":
    args={"items":[
        dict(title="Dawn clock",inStock=False,price="$24",href=store+"clock#more",variant="White",images=[]),
        dict(title="Lake Hotel",isHotel=True,price="$119",href=store+"hotel",images=[]),
        dict(title="Trail cup",href=store+"cup",orderHref=store+"order",badge="Ordered",images=[]),
    ]}

def respond(body):
    record(dict(body,messages=[m for m in body["messages"] if m.get("content")]))
    last=body["messages"][-1]
    if last["role"]=="tool" and last.get("tool_call_id") in pending:
        pending.pop(last["tool_call_id"])
        raw=last["content"]
        result=json.loads(raw if isinstance(raw,str) else "".join(x.get("text","") for x in raw))
        assert "error" not in result,str(result)[:130]
        md=result["markdown"]
        parsed=json.loads(md.splitlines()[1])
        assert len(parsed["items"])==len(args["items"])
        if mode!="extras":assert len(parsed["items"][0]["images"])==2
        steps.append("cards")
        print("PASS DSH show_products returned",len(parsed["items"]),"products")
        return None,md
    if body.get("tools") and any(prompt in str(m.get("content")) for m in body["messages"] if m["role"]=="user") and not steps and not pending:
        names={x["function"]["name"] for x in body["tools"]}
        if mode=="baseline":
            assert "show_products" not in names
            steps.append("baseline")
            return None,"\x60\x60\x60products\n"+json.dumps(args,separators=(",",":"))+"\n\x60\x60\x60"
        assert "show_products" in names
        return "cards",args
    return None,"[PASS]" if group else "Welcome."

class Model(cu.Model):
    def do_POST(self):
        global active, last_write
        with guard:
            active += 1
        try:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            try:
                op, data = respond(body)
            except Exception as exc:
                cu.errors.append(str(exc))
                print("Model error", repr(exc)[:165])
                op, data = None, "Replay failed."
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            delta = {"role": "assistant"}
            if op:
                key = "call_" + str(time.time_ns())
                pending[key] = op
                delta["tool_calls"] = [
                    dict(
                        index=0,
                        id=key,
                        type="function",
                        function=dict(name="show_products", arguments=json.dumps(data)),
                    )
                ]
            else:
                delta["content"] = data
            for item, reason in [(delta, None), ({}, "tool_calls" if op else "stop")]:
                chunk = dict(
                    id="chatcmpl-test",
                    model="ui-replay",
                    object="chat.completion.chunk",
                    created=int(time.time()),
                    choices=[dict(index=0, delta=item, finish_reason=reason)],
                )
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
        except Exception as exc:
            cu.errors.append(str(exc))
            raise
        finally:
            with guard:
                active -= 1
                last_write = time.monotonic()


def btn(p,label):
    return p.get_by_role("button",name=label,exact=True)

def fixture(route):
    req=route.request
    body=(req.post_data_json or {}).get("payload") if req.method=="POST" else None
    if not body or body.get("op")!="shop-photo":return route.continue_()
    photos.append((body["index"],body["photo"]))
    if mode=="edit" and photos[-1]==(0,0) and photos.count((0,0))==1:return route.fulfill(json={"ok":True,"value":{"shopError":"photo"}})
    pic=Image.new("RGB",(480,300),"#f4f2ee")
    draw=ImageDraw.Draw(pic)
    if body["index"]==0:
        tint="#ba9066" if not body["photo"] else "#c4633b"
        draw.ellipse((144,236,336,263),fill="#dbd7ce")
        draw.rounded_rectangle((176,222,304,245),10,tint)
        draw.rounded_rectangle((231,109,249,233),7,tint)
        draw.pieslice((135,48,345,231),180,360,tint)
        draw.ellipse((135,130,345,150),fill="#f8db9b")
    else:
        draw.arc((132,48,348,259),165,375,fill="#293651",width=18)
        for x in (135,285):
            draw.rounded_rectangle((x,137,x+60,241),24,"#536481")
            draw.rounded_rectangle((x+9,143,x+47,234),18,"#313f58")
    data=io.BytesIO()
    pic.save(data,format="PNG")
    route.fulfill(json={"ok":True,"value":{"image":"data:image/png;base64,"+base64.b64encode(data.getvalue()).decode()}})

def old_view(p,root):
    before=len(log)
    if mode!="baseline":click(p,row(p,chat))
    expect(p.locator(".bt-msg .md-code").filter(has_text="Orbit desk lamp").last).to_be_visible()
    expect(p.locator(".hv-shop")).to_have_count(0)
    h.shot(p,"before" if mode=="baseline" else "rollback")
    assert len(log)==before
    print("PASS #124 keeps product text without resending")

def extras(p):
    field=p.locator(".dsb-composer textarea")
    expect(btn(p,"Buy Dawn clock")).to_have_count(0)
    expect(btn(p,"Add to cart Lake Hotel")).to_have_count(0)
    expect(btn(p,"Buy Trail cup")).to_have_count(0)
    click(p,btn(p,"Notify me"))
    expect(field).to_have_value('Notify me when "Dawn clock" (White) is back in stock: '+store+'clock')
    h.shot(p,"restock")
    field.fill("")
    click(p,btn(p,"Book Lake Hotel"))
    assert "Ask for my approval before booking or paying." in field.input_value()
    h.shot(p,"booking")
    click(p,btn(p,"Next products"))
    click(p,btn(p,"View order"))
    expect(p.get_by_role("alertdialog")).to_contain_text(store+"order")
    h.shot(p,"order")
    click(p,btn(p,"Cancel"))
    print("PASS restock draft without fragment, booking draft, order confirmation, no purchase")

def edit(p):
    first=p.locator(".hv-shop-item").first
    field=p.locator(".dsb-composer textarea")
    field.fill("Please check the lead time.")
    field.select_text()
    click(p,btn(p,"Buy Orbit desk lamp"))
    assert field.input_value().startswith("Please check the lead time.")
    assert "Orbit desk lamp" in field.input_value() and "Echo headphones" not in field.input_value()
    h.shot(p,"buy")
    field.fill("")
    click(p,btn(p,"Show photos"))
    if mode=="edit":
        expect(btn(first,"Retry")).to_be_visible()
        h.shot(p,"photo-retry")
        click(p,btn(first,"Retry"))
    expect(p.locator(".hv-shop-photo img")).to_have_count(2)
    click(p,btn(p,"Add to cart Echo headphones"))
    click(p,btn(p,"In cart Echo headphones"))
    expect(p.locator(".hv-cart-button")).to_have_count(0)
    click(p,btn(p,"Add to cart Orbit desk lamp"))
    click(p,btn(p,"Add to cart Echo headphones"))
    click(p,btn(p,"Shopping cart · 2"))
    click(p,btn(p,"Remove Orbit desk lamp"))
    expect(p.locator(".hv-cart-row")).to_have_count(1)
    expect(p.locator(".hv-cart-row")).to_contain_text("Echo headphones")
    h.shot(p,"removed")
    click(p,btn(p,"Clear cart"))
    expect(p.locator(".hv-cart-button")).to_have_count(0)
    expect(field).to_have_value("")
    click(p,btn(p,"Show source"))
    expect(p.locator(".hv-shop .md-code")).to_contain_text("Orbit desk lamp")
    print("PASS single purchase draft, toggled cart, removed one entry and cleared remaining selection")

def first(p,root):
    global sent
    p.route("**/api/bot",fixture)
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1550)
    if group:
        bots=api(p,"state",since=0)["bots"]
        api(p,"create-room",name=chat,members=[b["id"] for b in bots],admin=lead,greet=False,workDir=str(root))
    h.choose(p,mode="Dark" if group else "Light")
    click(p,row(p,chat))
    send(p,prompt)
    sent=True
    if mode=="baseline":return old_view(p,root)
    expect(p.locator(".hv-shop-item")).to_have_count(len(args["items"]),timeout=14000)
    assert steps==["cards"] and not photos
    before=len(log)
    if mode=="extras":
        extras(p)
        assert len(log)==before and not cu.errors
        return
    expect(row(p,chat).locator(".bt-row-preview")).to_contain_text("Products")
    h.shot(p,"dark" if group else "products")
    if mode=="edit":
        edit(p)
        assert len(log)==before and not cu.errors
        return
    if not group:
        click(p,btn(p,"Orbit desk lamp"))
        expect(p.get_by_role("alertdialog")).to_contain_text(store+"lamp")
        h.shot(p,"confirm")
        click(p,btn(p,"Cancel"))
    assert not photos
    click(p,btn(p,"Show photos"))
    expect(p.locator(".hv-shop-photo img")).to_have_count(2)
    h.shot(p,"dark-photos" if group else "photos")
    click(p,btn(p,"Photo 2 / 2"))
    expect(btn(p,"Photo 2 / 2")).to_have_attribute("aria-pressed","true")
    assert sorted(photos)==[(0,0),(0,1),(1,0)],photos
    print("PASS photo consent, dedupe and navigation with intercepted PNG fixtures")
    click(p,btn(p,"Add to cart Orbit desk lamp"))
    expect(btn(p,"Shopping cart · 1")).to_be_visible()
    click(p,btn(p,"Add to cart Echo headphones"))
    expect(btn(p,"Shopping cart · 2")).to_be_visible()
    click(p,btn(p,"Shopping cart · 2"))
    expect(p.locator(".hv-cart-row")).to_have_count(2)
    h.shot(p,"dark-cart" if group else "cart")
    if group:
        click(p,btn(p,"Checkout"))
        expect(p.locator(".hv-shop-dialog [role=alert]")).to_contain_text("Mention one bot")
        h.shot(p,"recipient")
        print("PASS no checkout without explicit group recipient")
    p.keyboard.press("Escape")
    expect(p.locator(".hv-shop-dialog")).to_have_count(0)
    if group:click(p,row(p,"Nova"))
    else:click(p,p.locator(".bt-side .bt-tile").filter(has_text="Lead").first)
    expect(p.locator(".hv-cart-button")).to_have_count(0)
    click(p,row(p,chat))
    expect(btn(p,"Shopping cart · 2")).to_be_visible()
    assert len(log)==before and not cu.errors,cu.errors
    print("PASS cart isolated by chat, no model action")

def again(p,root):
    before=len(log)
    click(p,row(p,chat))
    if mode=="baseline":return old_view(p,root)
    expect(p.locator(".hv-shop-item")).to_have_count(len(args["items"]))
    if mode=="edit":
        expect(btn(p,"Add to cart Orbit desk lamp")).to_be_visible()
        expect(p.locator(".hv-cart-button")).to_have_count(0)
        print("PASS clear persisted")
        return
    if mode=="extras":
        expect(btn(p,"View order")).to_be_visible()
        return
    expect(btn(p,"Shopping cart · 2")).to_be_visible()
    expect(p.locator(".hv-shop-photo img")).to_have_count(0)
    field=p.locator(".dsb-composer textarea")
    draft="@Nova Check first." if group else "Keep the budget below $200."
    field.fill(draft)
    click(p,btn(p,"Shopping cart · 2"))
    click(p,btn(p,"Checkout"))
    expect(p.locator(".hv-shop-dialog")).to_have_count(0)
    text=field.input_value()
    assert text.startswith(draft) and "Orbit desk lamp" in text and "Echo headphones" in text
    assert "Ask me before placing an order." in text
    expect(p.locator(".hv-cart-button")).to_have_count(0)
    h.shot(p,"dark-checkout" if group else "checkout")
    assert len(log)==before and not cu.errors
    print("PASS restart, draft appended, only acknowledged items cleared, no auto-send",chat)


def switch(pw,home,run,**kwargs):
    if sent:
        h.APP=previous
        desktop(pw,home,lambda p:checked(old_view)(p,home/"workspace/Hive Desk"),**kwargs)
        h.APP=current
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if mode=="rollback":
        previous=Path(sys.argv[4]).resolve(strict=True)
        assert previous!=h.APP and not (previous/"resources/app/node_modules/ds-bot/src/host/chat-products.mjs").exists()
        desktop,current=h.desktop,h.APP
        h.desktop=switch
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
