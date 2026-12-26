"""Use inbox/replay.sh only. Real DS-Bot cards with deterministic local DSH tool calls."""
import json
from pathlib import Path
import sys
from threading import Lock
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
issued=set()
lock=Lock()
asks={
    "Choose the region.":("Where should we start?", ["Europe","Asia"], False, False),
    "Choose the release checks.":("What should we test?",["Install","Restart","Upgrade"],True,True),
    "Review the release plan.":("Which build?",["Stable","Preview"],False,True),
    "Pick a workspace.":("Which folder?",["Notes","Reports"],False,False),
    "Choose an export format.":("Export as",["PDF","HTML"],False,False),
    "Choose the report language.":("Report language",["French","Spanish"],False,False),
}
def decide(req):
    if not req.get('tools'):return None,"Ready."
    history=json.dumps(req['messages'],ensure_ascii=False)
    for prompt,(title,labels,multi,other) in asks.items():
        if prompt not in history or prompt in issued:continue
        issued.add(prompt)
        options=[dict(label=item) for item in labels]
        if title in ("Export as","Report language"):
            op="show_view"
            data=dict(title=title,view=dict(type="options",id="pick",options=options))
        else:
            op="ask_user"
            data=dict(question=title,options=options,multiSelect=multi,allowCustom=other)
        available=[t['function']['name'] for t in req['tools']]
        if op not in available:
            print("Unavailable",op,[t for t in available if "ask" in t or "view" in t])
            cu.errors.append("Missing "+op)
            return None,"No form."
        print("MODEL",op,title)
        return op,data
    return None,"Ready."

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock: op,data=decide(req)
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        delta={"role":"assistant"}
        if op:
            delta["tool_calls"]=[dict(index=0,id="call_"+str(time.time_ns()),type="function",
                function=dict(name=op,arguments=json.dumps(data)))]
        else: delta["content"]=data
        for obj,reason in [(delta,None),({},"tool_calls" if op else "stop")]:
            msg=dict(id="chatcmpl-asks",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def cards(p,kind):
    return api(p,"state",since=0).get(kind+"s",{})

def ask(p,index):
    prompt=list(asks)[index]
    title=asks[prompt][0]
    kind="question" if index<4 else "view"
    send(p,prompt)
    for _ in range(90):
        for session,q in cards(p,kind).items():
            if q.get("question",q.get("title"))==title:
                p.wait_for_timeout(1050)
                return session,q
        p.wait_for_timeout(160)
    raise AssertionError("missing "+title)

def request(p,endpoint,**data):
    return p.evaluate("""async body=>(await fetch('/api/bot',{method:'POST',
      headers:{'content-type':'application/json'},body:JSON.stringify(body)})).json()""",
      dict(endpoint=endpoint,payload=data))

def btn(p,name):
    return p.get_by_role("button",name=name,exact=True)

def choice(p,label):
    return p.locator("button.bt-q-opt").filter(has=p.get_by_text(label,exact=True))

def rejected(result,code):
    assert not result["ok"] and result["error"]["code"]==code, result

def answered(p,session,q,labels,typed=""):
    return request(p,"answer-question",sessionId=session,questionId=q["id"],
                   answer={"selected":labels,"custom":typed})

def assert_closed(p,session,kind):
    for _ in range(50):
        if session not in cards(p,kind):
            p.wait_for_timeout(950)
            return
        p.wait_for_timeout(130)
    raise AssertionError("card not closed")

def multi(p,session,q):
    rejected(answered(p,session,q,["Restart","Missing"]),"bot/invalid")
    rejected(answered(p,session,q,["Install","Install"]),"bot/invalid")
    rejected(answered(p,"unused-session",q,["Install"]),"bot/stale")
    assert cards(p,"question")[session]["id"]==q["id"]
    pick=choice(p,"Something else")
    submit=btn(p,"Submit")
    expect(submit).to_be_disabled()
    for name in ["Restart","Upgrade","Upgrade","Install"]:
        click(p,choice(p,name))
    expect(choice(p,"Restart")).to_have_attribute("aria-pressed","true")
    expect(choice(p,"Upgrade")).to_have_attribute("aria-pressed","false")
    expect(submit).to_be_enabled()
    click(p,pick)
    entry=p.locator(".bt-q-input")
    expect(entry).to_be_focused()
    entry.fill("  ")
    expect(submit).to_be_disabled()
    entry.fill("  Recovery  ")
    expect(submit).to_be_enabled()
    click(p,pick)
    expect(entry).to_have_count(0)
    click(p,pick)
    expect(entry).to_have_value("  Recovery  ")
    h.shot(p,"selection")
    click(p,submit)
    assert_closed(p,session,"question")
    rejected(answered(p,session,q,["Upgrade"]),"bot/stale")
    receipt=p.locator(".bt-q-summary .bt-q-label")
    expect(receipt).to_have_text(["Install","Restart","Recovery"])
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text="Recovery")).to_have_count(0)
    print("PASS one receipt in original option order, hidden draft restored, no duplicate chat message")
    h.shot(p,"receipt")
    print("PASS multi-select, toggle, custom input, stale replay and wrong session")

def single(p):
    session,q=ask(p,2)
    rejected(answered(p,session,q,["Stable","Preview"]),"bot/invalid")
    rejected(answered(p,session,q,["Stable"],"Conflict"),"bot/invalid")
    other=choice(p,"Something else")
    click(p,other)
    entry=p.locator(".bt-q-input")
    expect(entry).to_be_focused()
    entry.fill("Not sent")
    entry.press("Escape")
    expect(entry).to_have_count(0)
    expect(other).to_be_focused()
    click(p,other)
    expect(entry).to_have_value("")
    entry.fill("Nightly")
    h.shot(p,"typed")
    entry.press("Enter")
    assert_closed(p,session,"question")
    expect(p.locator(".bt-q-summary .bt-q-label")).to_have_text(["Nightly"])
    print("PASS single custom Escape, focus return, empty draft and Enter")

def race(p):
    session,q=ask(p,3)
    expect(choice(p,"Something else")).to_have_count(0)
    rejected(answered(p,session,q,[],"Unsupported"),"bot/invalid")
    data=dict(endpoint="answer-question",payload=dict(sessionId=session,questionId=q["id"],answer={"selected":["Notes"]}))
    pair=p.evaluate("""body=>Promise.all([1,2].map(async ()=>(await fetch('/api/bot',{
      method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)
    })).json()))""",data)
    assert sum(r["ok"] for r in pair)==1,pair
    rejected(next(r for r in pair if not r["ok"]),"bot/stale")
    assert_closed(p,session,"question")
    print("PASS concurrent replies, exactly one accepted, unoffered custom text rejected")

def chinese(p):
    h.prefs(p,"General")
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    # Let the native settings transition settle before hitting the selector.
    p.wait_for_timeout(1050)
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    h.close(p)
    session,q=ask(p,1)
    p.set_viewport_size({"width":390,"height":710})
    p.emulate_media(reduced_motion="reduce")
    p.wait_for_timeout(600)
    choice(p,"Install").click()
    choice(p,"其他答案").click()
    field=p.locator(".bt-q-input")
    expect(field).to_be_focused()
    field.fill("回退验证")
    field.evaluate("""node=>node.dispatchEvent(new KeyboardEvent("keydown",{
       key:"Enter",code:"Enter",isComposing:true,bubbles:true,cancelable:true}))""")
    p.wait_for_timeout(400)
    assert cards(p,"question")[session]["id"]==q["id"]
    expect(btn(p,"提交")).to_be_enabled()
    h.shot(p,"zh")
    bounds=field.evaluate("""node=>{
      const card=node.closest('.bt-q')
      return [card.scrollWidth-card.clientWidth,card.getBoundingClientRect().right-innerWidth]
    }""")
    assert max(bounds)<=1,bounds
    field.press("Escape")
    expect(field).to_have_count(0)
    expect(choice(p,"Install")).to_have_attribute("aria-pressed","true")
    choice(p,"其他答案").click()
    expect(field).to_have_value("")
    field.fill("回退验证")
    btn(p,"提交").click()
    assert_closed(p,session,"question")
    expect(p.locator(".bt-q-summary .bt-q-label")).to_have_text(["Install","回退验证"])
    h.shot(p,"zh-receipt")
    print("PASS dark Chinese 390 px, reduced motion, composing Enter ignored, Esc preserves picks, submit")

def first(p,root):
    appearance(p,"Dark" if mode=="zh" else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(900)
    if mode=="zh":
        chinese(p)
        return
    if mode=="typed":
        single(p)
        race(p)
        return
    if mode=="resume":
        ask(p,1)
        h.shot(p,"pending")
        return
    for kind,base in [("question",0),("view",4)]:
        session,old=ask(p,base)
        h.shot(p,kind+"-one")
        current,q=ask(p,base+1)
        assert session==current and old["id"]!=q["id"]
        h.shot(p,kind+"-two")
        res=request(p,"dismiss-"+kind,sessionId=session,**{kind+"Id":old["id"]})
        p.wait_for_timeout(700)
        print("Delayed",kind,res,"current card present",session in cards(p,kind))
        h.shot(p,kind+"-late")
        if mode=="before":
            assert res["ok"] and session not in cards(p,kind)
            continue
        rejected(res,"bot/stale")
        rejected(request(p,"dismiss-"+kind,sessionId=session),"bot/stale")
        assert cards(p,kind)[session]["id"]==q["id"]
        if kind=="question":
            rejected(answered(p,session,old,["Asia"]),"bot/stale")
            multi(p,session,q)
        else:
            click(p,btn(p,"Dismiss view"))
            assert_closed(p,session,kind)
            rejected(request(p,"dismiss-view",sessionId=session,viewId=q["id"]),"bot/stale")
            h.shot(p,"dismissed")
            print("PASS native dismiss, old and missing form IDs cannot dismiss a replacement")
    assert not cu.errors,cu.errors

def again(p,root):
    if mode=="before": return
    if mode=="resume":
        expect(choice(p,"Install")).to_be_visible(timeout=14000)
        session,q=next(iter(cards(p,"question").items()))
        h.shot(p,"reopened")
        click(p,btn(p,"Dismiss question"))
        assert_closed(p,session,"question")
        rejected(answered(p,session,q,["Restart"]),"bot/stale")
        h.shot(p,"skipped")
        print("PASS pending survived restart, real dismiss and late answer refused")
        return
    assert not cards(p,"question") and not cards(p,"view")
    if mode=="main":
        expect(p.locator(".bt-q-summary .bt-q-label")).to_have_text(["Install","Restart","Recovery"])
    h.shot(p,"restart")
    assert not cu.errors,cu.errors
    print("PASS no reopened questions or views after restart")

def previous(p,root):
    expect(p.get_by_text("What should we test?",exact=True)).to_have_count(1,timeout=15000)
    expect(p.locator(".bt-q-summary .bt-q-label")).to_have_text(["Restart","Install","Recovery"])
    assert not cards(p,"question") and not cards(p,"view")
    h.shot(p,"rollback")
    print("PASS #137 reopened same profile, preserved original answer, no pending cards")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("restart.png").is_file():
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
cu.main()
