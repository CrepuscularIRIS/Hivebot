"""Run only through inbox/replay.sh. Real DS-Bot, DSH and temporary X clipboard."""
import json
import re
from pathlib import Path
import subprocess
import sys
from threading import Event
import time
from urllib.parse import unquote

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3] if len(sys.argv)>3 else "flow"
baseline=mode=="before"
prompt="Show the contribution flow."
end="Each step runs in CI."
intro="Here is the contribution flow:"
flow="graph LR\n  A[Clone repo] --> B[Branch] --> C[Tests] --> D[Pull request]"
sequence="""sequenceDiagram
  accTitle: Approval round trip
  participant U as User
  participant B as Bot
  U->>B: Book the flight
  B-->>U: Needs approval
  U->>B: Approve
  Note over B: Books and reports back"""
wide="""graph LR
  A[Collect requirements] --> B[Write the spec] --> C[Review the spec] --> D[Build it]
  D --> E[Test it] --> F[Ship it] --> G[Watch the metrics]"""
bad="graph LR\n  A[Unclosed --> B"
plain="const ok = true;"
def fence(lang,text):
    return "```"+lang+"\n"+text+"\n```"
body="Dear Ana,\nשלום לצוות.\n\n"+"Thanks for the walkthrough on Thursday. "*10
code='expect(await auditTable.page(1).columns()).toContain("actor_id"); // fails: renamed in migration 0187'
bidi="""English intro.

تعمل Typography engines مع النص المختلط.

English and 中文 still read from the left.

`npm install` لتثبيت الحزم.

$x + y$ يساوي الصفر.

- عنصر عربي.
  - عنصر فرعي.
- English item.

1. English first.

2. عنصر عربي ثانٍ.

   English continuation.

> اقتباس عربي.
>
> English inside the quote.

> ```sh
> npm install
> ```
>
> اقتباس بعد الكود."""
prose="\n\n".join([fence("text",body),fence("ts",code),fence("txt","+---+---+\n| A | B |"),bidi])
resume=Event()
finish=Event()
requests=[]
remote=[]

class Model(h.Replay):
    def do_POST(self):
        data=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        active=data.get("tools") and prompt in json.dumps(data["messages"])
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        def chunk(text,done=False):
            obj=dict(id="chatcmpl-local",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=dict(content=text,role="assistant"),
                finish_reason="stop" if done else None)])
            self.wfile.write(("data: "+json.dumps(obj)+"\n\n").encode())
            self.wfile.flush()
        if active:
            if mode=="stream":
                chunk(intro+"\n\n```Mermaid title=\"workflow\"\n"+flow)
                assert resume.wait(48)
                chunk("\n```\n\nWaiting for checks.")
                assert finish.wait(48)
            elif mode=="prose":
                chunk(prose)
            elif mode=="gallery":
                chunk("\n\n".join([fence("mermaid",sequence),fence("mermaid",bad),fence("ts",plain),fence("mermaid",wide)]))
            else:
                chunk(intro+"\n\n"+fence("mermaid",flow))
            chunk("\n\n"+end)
        else: chunk("Ready.")
        chunk("",True)
        self.wfile.write(b"data: [DONE]\n\n")

def read():
    return subprocess.check_output([sys.executable,"-c",
        "import tkinter as t; r=t.Tk(); r.withdraw(); print(r.clipboard_get(),end='')"]).decode()

def shape(image):
    expect(image).to_be_visible(timeout=23000)
    data=image.get_attribute("src")
    assert data.startswith("data:image/svg+xml;")
    assert image.evaluate("async i=>{await i.decode();return i.naturalWidth>0&&i.naturalHeight>0}")
    return unquote(data.split(",",1)[1])

def wire(p):
    def serve(route):
        requests.append(route.request.url)
        if mode=="retry" and len(requests)==1: return route.abort("failed")
        route.continue_()
    p.route("**/viewer/*/diagram",serve)
    p.on("request",lambda r: remote.append(r.url.split("/")[2]) if r.url.startswith(("http:","https:")) and not r.url.startswith("http://127.0.0.1:") else None)
    p.on("console",lambda m:print("renderer diagnostic",m.text[:120]) if "Content Security Policy" in m.text or "integrity" in m.text else None)

def first(p,root):
    wire(p)
    appearance(p,"Dark" if mode=="gallery" else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(900)
    assert not requests
    send(p,prompt)
    chat=p.locator("[data-bt-message-role=response]")
    image=chat.locator(".hv-diagram figure img")
    if mode=="stream":
        expect(chat.locator("pre").first).to_contain_text("Clone repo",timeout=15000)
        p.wait_for_timeout(800)
        assert not requests and image.count()==0
        h.shot(p,"open")
        print("PASS partial diagram readable, renderer not requested")
        resume.set()
        expect(p.get_by_text("Waiting for checks.",exact=True)).to_be_visible(timeout=15000)
        shape(image.first)
        h.shot(p,"closed")
        print("PASS closing fence draws before the rest of the reply finishes")
        finish.set()
    expect(p.get_by_text(end,exact=True)).to_be_visible(timeout=18000)
    p.wait_for_timeout(850)
    if baseline:
        expect(chat.locator("pre").first).to_contain_text(flow)
        expect(image).to_have_count(0)
        h.shot(p,"before")
        print("BEFORE plain mermaid fence, no diagram")
        return
    if mode=="prose":
        check_prose(p,chat)
        assert not requests
        return
    if mode=="gallery":
        check_gallery(p,chat,image)
    else:
        if mode=="retry":
            action=p.get_by_role("button",name="Retry diagram")
            expect(action).to_be_visible(timeout=23500)
            expect(chat.locator("pre").first).to_contain_text(flow)
            h.shot(p,"unavailable")
            click(p,action)
        light=shape(image.first)
        drawn=re.sub(r'<[^>]+>', '', light)
        assert all(label in drawn for label in ["Clone repo","Branch","Tests","Pull request"])
        assert image.count()==1 and chat.locator("pre").count()==0
        expect(image).to_have_attribute("alt","Diagram")
        h.shot(p,mode)
        print("PASS flowchart in place, decoded SVG contains all four labels")
        if mode=="flow":
            copy=p.get_by_role("button",name="Copy diagram source")
            click(p,copy)
            expect(p.get_by_role("button",name="Copied",exact=True)).to_be_visible()
            assert read()==flow
            click(p,p.get_by_role("button",name="Show source",exact=True))
            expect(chat.locator("pre")).to_contain_text(flow)
            h.shot(p,"source")
            click(p,p.get_by_role("button",name="Show diagram",exact=True))
            assert shape(image)==light
            appearance(p,"Dark")
            p.wait_for_timeout(750)
            dark=shape(image)
            assert dark!=light
            def colors(svg):
                return set(re.findall(r'fill:\s*(#[0-9a-fA-F]{6})',svg))
            assert colors(light)!=colors(dark),(colors(light),colors(dark))
            h.shot(p,"dark")
            print("PASS actual clipboard source, source toggle, light to dark changed SVG fills")
    frame=p.locator("iframe.hv-diagram-measure")
    expect(frame).to_have_count(1)
    assert frame.get_attribute("sandbox")=="allow-scripts"
    assert p.locator("body > [id^=rk-mermaid-]").count()==0
    assert len(requests)==(2 if mode=="retry" else 1),len(requests)
    assert not remote,remote
    print("PASS requests for local measuring frame",len(requests),"no remote HTTP(S) requests observed")
    assert not cu.errors,cu.errors

def again(p,root):
    expect(p.get_by_text(end,exact=True)).to_have_count(1,timeout=16000)
    if baseline or mode=="prose":return
    images=p.locator(".hv-diagram figure img")
    expect(images).to_have_count(2 if mode=="gallery" else 1,timeout=23000)
    shape(images.first)
    assert not cu.errors,cu.errors
    h.shot(p,"reopened")
    print("PASS cold reopen, no duplicate reply or diagram")

def check_gallery(p,chat,image):
    expect(image).to_have_count(2,timeout=20000)
    expect(image.first).to_have_attribute("alt","Approval round trip")
    assert "Book the flight" in shape(image.first)
    image.first.scroll_into_view_if_needed()
    h.shot(p,"sequence")
    expect(chat.locator("pre").first).to_contain_text(bad)
    expect(chat.locator("pre").last).to_contain_text(plain)
    print("PASS sequence title, invalid source and following code intact")
    p.set_viewport_size({"width":390,"height":710})
    image.last.scroll_into_view_if_needed()
    p.wait_for_timeout(530)
    shape(image.last)
    metrics=image.last.evaluate("""i=>{
      const s=i.closest('figure'),chat=i.closest('[data-bt-scroll]')
      return [i.naturalWidth,i.clientWidth,s.clientWidth,s.scrollWidth,chat.scrollWidth-chat.clientWidth]
    }""")
    print("narrow layout",metrics)
    natural,shown,width,content,extra=metrics
    assert shown>=int(natural*.8)-1 and content>width and extra<=1
    h.shot(p,"wide")
    image.last.evaluate("i=>i.closest('figure').scrollLeft=i.width")
    h.shot(p,"right")
    print("PASS 390 px viewport, horizontal scrolling confined to wide diagram")

def check_prose(p,chat):
    p.set_viewport_size({"width":640,"height":730})
    p.wait_for_timeout(520)
    blocks=chat.locator(".md-code pre")
    blocks.first.scroll_into_view_if_needed()
    h.shot(p,"prose")
    view=blocks.evaluate_all("""a=>a.map(pre=>{
      const font=x=>getComputedStyle(x).fontFamily
      return [pre.scrollWidth-pre.clientWidth,getComputedStyle(pre).unicodeBidi,
        font(pre.querySelector("code"))===font(pre.closest(".md_markdown"))]
    })""")
    print("overflow, bidi, body font",view)
    assert view[0][0]<=1 and view[0][1:]==["plaintext",True] and view[1][0]>1 and not view[1][2] and not view[2][2]
    print("PASS text wraps with body font, program and ASCII drawing retain mono")
    last=chat.locator(".md_markdown").last
    last.locator("blockquote").last.scroll_into_view_if_needed()
    h.shot(p,"bidi")
    dirs=last.evaluate("""b=>{
      const dir=n=>getComputedStyle(n).direction
      return {
        items:[...b.querySelectorAll("li")].map(dir),
        quotes:[...b.querySelectorAll("blockquote")].map(q=>[getComputedStyle(q).borderLeftWidth,getComputedStyle(q).borderRightWidth]),
        code:[...b.querySelectorAll("p code,p .dsb-math-inline")].map(q=>[dir(q.closest("p")),dir(q)]),
        prose:[...b.querySelectorAll(":scope > p")].map(dir)
      }
    }""")
    print("directions",dirs)
    assert dirs["items"]==["rtl","rtl","ltr","ltr","rtl"]
    assert dirs["quotes"]==[["0px","3px"],["3px","0px"]]
    assert dirs["code"]==[["rtl","ltr"],["rtl","ltr"]]
    assert dirs["prose"][:3]==["ltr","rtl","ltr"]
    assert not cu.errors,cu.errors
    print("PASS independent paragraph, list marker, quote, code and math directions")

def previous(p,root):
    expect(p.get_by_text(end,exact=True)).to_have_count(1,timeout=16000)
    expect(p.locator("[data-bt-message-role=response] pre").first).to_contain_text(flow)
    expect(p.locator(".hv-diagram")).to_have_count(0)
    h.shot(p,"rollback")
    print("PASS #135 reopened same profile with original source")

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

if mode=="flow" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.Model=Model
cu.exercise=checked(first)
cu.restart=checked(again)
try:cu.main()
finally:
    resume.set()
    finish.set()
