"""Only intercept the test window's session SSE and pagination responses."""
import json
from urllib.parse import parse_qs, urlsplit
from desktop import api, checked, click, cu, expect, h, Model, baseline, appearance

def records(start,end,base):
    out=[]
    for seq in range(start,end+1):
        data={"turn":seq,"step":1,"message":{"content":[{"type":"text","text":f"Survey station {seq:02d} · Reading confirmed."}]}}
        stamp=base+seq*60000+(14*60000 if seq>=32 else 0)
        out.append(dict(type="event",event=dict(type="assistant/message",seq=seq,time=stamp,data=data)))
    return out

def check(p,root):
    base=p.evaluate("new Date(2026,11,23,23,32).getTime()")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    appearance(p,"Dark")
    connections=[]
    pages=[]
    pending=[]
    def follow(route):
        query=parse_qs(urlsplit(route.request.url).query)
        connections.append(query.get("after",["-"])[0])
        end=35 if len(connections)==1 else 37 if pending or len(pages)>1 else 36
        snapshot=dict(type="snapshot",header={"id":query["id"][0],"cwd":"/tmp/survey"},
            cursor=end,hasMore=True,records=records(17,end,base))
        route.fulfill(content_type="text/event-stream",body="event: frame\ndata: "+json.dumps(snapshot)+"\n\n")
    def earlier(route):
        req=route.request.post_data_json
        if req["endpoint"]!="session-page":return route.continue_()
        cursor=req["payload"]["beforeSeq"]
        pages.append(cursor)
        print("page request",cursor)
        if len(pages)==1:return route.fulfill(status=503,body="try later")
        pending.append(route)
    p.route("**/api/bot/session?*",follow)
    p.route("**/api/bot",earlier)
    p.reload(wait_until="domcontentloaded")
    scroll=p.locator(".dsb-scroll[data-bt-scroll]")
    rows=scroll.locator('[data-bt-message-role=response]')
    def ids():
        return rows.evaluate_all("xs=>xs.map(x=>Number(x.dataset.btMessageId.split(':')[1]))")
    def offset():
        return scroll.evaluate("""s=>Math.round(s.querySelector('[data-bt-message-id="event:19"]').getBoundingClientRect().top-s.getBoundingClientRect().top)""")
    expect(scroll).to_contain_text("Survey station 36",timeout=18000)
    p.wait_for_timeout(500)
    print("reconnect",connections[:5],ids())
    assert len(connections)>=2 and ids()==list(range(17,37))
    def markers():
        return scroll.evaluate("""s=>{
          const list=[...s.querySelectorAll('.bt-time-sep,[data-bt-message-role=response]')]
          return list.flatMap((x,i)=>x.classList.contains('bt-time-sep') ?
            [[list.slice(i+1).find(y=>y.dataset.btMessageId)?.dataset.btMessageId,x.innerText]] : [])
        }""")
    labels=markers()
    print("local midnight and 15 minute boundary",labels)
    assert [m[0] for m in labels]==(["event:17"] if baseline else ["event:17","event:28","event:32"])
    scroll.locator('[data-bt-message-id="event:29"]').evaluate("r=>r.scrollIntoView({block:'center'})")
    p.wait_for_timeout(500)
    h.shot(p,"connected")
    scroll.evaluate("s=>s.scrollTop=0")
    retry=scroll.get_by_role("button",name="Couldn’t load earlier messages · Retry")
    expect(retry).to_be_visible(timeout=8000)
    assert ids()==list(range(17,37))
    h.shot(p,"retry")
    click(p,retry)
    for _ in range(70):
        if pending:break
        p.wait_for_timeout(80)
    assert pending and pages==[17,17],pages
    p.wait_for_timeout(400)
    first=offset()
    h.shot(p,"loading")
    expect(scroll).to_contain_text("Survey station 37",timeout=9000)
    assert ids()==list(range(17,38)) and abs(first-offset())<=2
    print("PASS new tail while page pending, row 19 offset",first,offset())
    pending.pop().fulfill(json={"ok":True,"value":{"records":records(1,16,base),"hasMore":False}})
    expect(scroll).to_contain_text("Survey station 01",timeout=8000)
    p.wait_for_timeout(850)
    last=offset()
    print("after prepend",first,last,ids())
    h.shot(p,"earlier")
    assert ids()==list(range(1,38))
    if not baseline:
        assert abs(first-last)<=2,(first,last)
        assert [m[0] for m in markers()]==["event:1","event:28","event:32"]
    jump=p.locator("[data-bt-to-bottom]")
    click(p,jump)
    p.wait_for_timeout(1400)
    expect(jump).to_have_count(0)
    assert scroll.evaluate("s=>s.scrollHeight-s.clientHeight-s.scrollTop")<=1
    assert ids()==list(range(1,38))
    assert not cu.errors,cu.errors
    print("PASS overlapping SSE reconnect, 503 retry, history and return to latest, exactly 37 unique rows")

def again(p,root):
    expect(p.locator(".dsb-scroll[data-bt-scroll]")).to_be_visible(timeout=15000)
    expect(p.get_by_text("Survey station",exact=False)).to_have_count(0)
    print("PASS synthetic stream absent after restart")

if __name__=="__main__":
    cu.Model=Model
    cu.exercise=checked(check)
    cu.restart=checked(again)
    cu.main()
