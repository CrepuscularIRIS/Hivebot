"""Compare the same controlled SSE stream through two desktop builds in private Xvfb."""
import json
from pathlib import Path
import sys
from threading import Event
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"inbox"))
from inbox import api, checked, click, cu, expect, h

baseline="baseline" in sys.argv[3:]
reconnect="reconnect" in sys.argv[3:]
pause=Event()
resume=Event()
headline="Field notes for the spring survey"
tail="End of the field notes."
brief="Brief received."
prompt="Write the field notes."
short="Confirm receipt."
class Model(h.Replay):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        text=json.dumps(req["messages"],ensure_ascii=False)
        stream=req.get("tools") and prompt in text and not short in text
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        def write(content,finish=None):
            delta={"content":content,"role":"assistant"} if not finish else {}
            chunk=dict(id="chatcmpl-field",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=delta,finish_reason=finish)])
            self.wfile.write(("data: "+json.dumps(chunk)+"\n\n").encode())
            self.wfile.flush()
        if stream:
            write("## "+headline+"\n\n")
            for i in range(1,37):
                write(f"**Site {i:02d}** · Survey log\n\nVerify the depth gauge and record any change since yesterday.\n\n")
                if i==20:
                    pause.set()
                    if not resume.wait(45): print("stream resumed by timeout")
                time.sleep(.09)
            write(tail)
        else:
            write(brief if short in text else "Local replay.")
        write("", "stop")
        self.wfile.write(b"data: [DONE]\n\n")

def send(p,text):
    field=p.locator(".dsb-composer textarea")
    field.fill(text)
    field.press("Enter")
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=text)).to_be_visible(timeout=12000)

def metrics(p,stage):
    value=p.locator(".dsb-scroll[data-bt-scroll]").evaluate("""s=>{
      const v=s.getBoundingClientRect(),d=s.querySelectorAll('[data-bt-message-role=response]')
      const row=[...d].find(x=>x.innerText.includes('Field notes'))
      return [Math.round(s.scrollHeight-s.clientHeight-s.scrollTop),row&&Math.round(row.getBoundingClientRect().top-v.top),s.dataset.btFollowingTail,
        [...s.querySelectorAll('[data-bt-message-role]')].map(x=>[x.dataset.btMessageRole,x.dataset.btMessageId,x.dataset.btMessageTurn,x.className]),getComputedStyle(s).scrollPaddingTop]
    }""")
    print(stage,value)
    return value[:3]

def appearance(p,mode):
    # A fresh profile can open the settings coach after its first paint.
    skip=p.locator(".bt-tour-layer").get_by_role("button",name="Skip",exact=True)
    p.add_locator_handler(skip,lambda:skip.click())
    p.locator(".bt-account").first.click()
    p.locator(".bt-menu").get_by_text("Settings",exact=True).click()
    p.locator(".bt-settings-nav").get_by_text("Appearance",exact=True).click()
    p.locator("button.bt-look-theme").filter(has_text="Hivebot Sand").click()
    p.get_by_text(mode+" mode",exact=True).first.click()
    p.wait_for_timeout(350)
    h.close(p)

def first(p,root):
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    appearance(p,"Light")
    p.wait_for_timeout(1200)
    try:
        send(p,prompt)
        expect(p.get_by_text("Site 20",exact=True).first).to_be_visible(timeout=20000)
        p.wait_for_timeout(600)
        assert pause.is_set()
        during=metrics(p,"streaming")
        h.shot(p,"stream")
        if reconnect:
            # Only abort the isolated renderer's own session feed. Never change host networking.
            scroll=p.locator(".dsb-scroll[data-bt-scroll]")
            scroll.evaluate("s=>s.scrollTop+=225")
            p.wait_for_timeout(250)
            reading=metrics(p,"manual scroll")
            assert reading[1]<during[1]-180
            with p.expect_response(lambda r:"/api/bot/session?" in r.url and r.status==200, timeout=13000):
                p.evaluate("window.dispatchEvent(new Event('offline'))")
                p.wait_for_timeout(120)
                p.evaluate("window.dispatchEvent(new Event('online'))")
            expect(p.get_by_text("Site 20",exact=True)).to_have_count(1)
            p.wait_for_timeout(700)
            after=metrics(p,"after reconnect")
            assert abs(reading[1]-after[1])<=3
            h.shot(p,"resumed")
    finally:
        resume.set()
    expect(p.get_by_text(tail,exact=True).first).to_be_visible(timeout=15000)
    p.wait_for_timeout(1150)
    end=metrics(p,"settled")
    h.shot(p,"complete")
    if baseline:
        assert end[0]<2 and end[1]<0
        print("BEFORE long reply opens at end, heading above viewport")
        return
    assert during[0]>250 and during[2]=="false" and -1<=during[1]<=115
    assert abs((reading if reconnect else during)[1]-end[1])<=3 and end[0]>during[0]
    expect(p.get_by_text(headline,exact=True)).to_have_count(1)
    for i in range(1,37):
        expect(p.get_by_text(f"Site {i:02d}",exact=True)).to_have_count(1)
    print("PASS all 36 streamed headings appeared once")
    jump=p.locator("[data-bt-to-bottom]")
    click(p,jump)
    expect(jump).to_have_count(0)
    p.wait_for_timeout(1400)
    assert metrics(p,"return")[0]<=1
    h.shot(p,"latest")
    send(p,short)
    expect(p.get_by_text(brief,exact=True).first).to_be_visible(timeout=16000)
    p.wait_for_timeout(800)
    assert metrics(p,"short")[0]<=1
    expect(jump).to_have_count(0)
    assert not cu.errors,cu.errors
    print("PASS reading position held, click reaches latest and short reply follows")

def again(p,root):
    expect(p.get_by_text(tail,exact=True)).to_be_visible(timeout=17000)
    expect(p.get_by_text(headline,exact=True)).to_have_count(1)
    if not baseline: expect(p.get_by_text(brief,exact=True)).to_have_count(1)
    assert metrics(p,"reopen")[0]<=1
    assert not cu.errors,cu.errors
    print("PASS restart at latest, no repeated title or reply")

if __name__=="__main__":
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
