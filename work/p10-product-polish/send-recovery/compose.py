"""Empty-home send faults on a private DS-Bot desktop. All tasks and messages are fixtures."""
from pathlib import Path
from datetime import datetime,timedelta,timezone
import sys
import io

p10=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p10/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h

mode=sys.argv[3] if len(sys.argv)>3 else "recover"
baseline=mode=="baseline"
text="请保留这份周报说明。"
prompt="Summarize this week's field notes."
summary="Summary delivered."
title="Weekly review"
jobs={}
requests=[]
class Model(h.Replay):
    def do_POST(self):
        data=self.rfile.read(int(self.headers["Content-Length"]))
        self.rfile=io.BytesIO(data)
        h.REPLIES=[summary if prompt.encode() in data else "Noted."]
        super().do_POST()

def records(p):
    job=jobs["Nova"]
    return api(p,"hive-routine",action="history",id=job["id"],sessionId=job["sessionId"])["records"]

def btn(p,name):
    return p.get_by_role("button",name=name,exact=True).first

def setup(p):
    appearance(p,"Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1400)
    nova=next(b["id"] for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True).first)
    return lead,nova

def first(p,root):
    lead,nova=setup(p)
    jobs["Lead"]=lead
    later=(datetime.now(timezone.utc)+timedelta(hours=6)).strftime("%H:%M")
    tasks=api(p,"schedule-create",title=title,prompt=prompt,target=nova,
              when=dict(kind="daily",time=later,timeZone="UTC"))["tasks"]
    jobs["Nova"]=next(t for t in tasks if t["title"]==title)
    field=p.locator(".dsb-composer textarea")
    field.fill("@wee")
    field.press("End")
    click(p,p.get_by_role("option").filter(has_text=title))
    field.fill(text)
    if mode=="draft":
        h.shot(p,"selected")
        return
    field.press("Enter")
    modal=p.get_by_role("dialog",name="Run scheduled tasks once?")
    expect(modal).to_contain_text("Nova")
    expect(modal).to_contain_text(prompt)
    assert not records(p)
    if mode=="changed":
        job=jobs["Nova"]
        api(p,"hive-routine",action="edit",sessionId=job["sessionId"],id=job["id"],
            updatedAt=job["updatedAt"],title="Revised weekly review")
        click(p,btn(p,"Run tasks and send message"))
        expect(p.locator(".dsb-composer-error")).to_contain_text("select them again")
        expect(p.locator(".hv-send-recovery")).to_have_count(0)
        expect(field).to_have_value(text)
        expect(p.locator("[data-bt-message-role=prompt]")).to_have_count(0)
        h.shot(p,"changed")
        assert not records(p) and not cu.errors
        print("PASS changed task refused before dispatch, no misleading receipt notice or send")
        return
    def lose(route):
        body=route.request.post_data_json
        req=body.get("payload") or {}
        if req.get("action")!="mention-run":return route.continue_()
        requests.append(req)
        response=route.fetch()
        assert response.json()["value"]=={"state":"delivered","sent":1}
        route.abort("connectionclosed")
    p.route("**/api/bot",lose)
    click(p,btn(p,"Run tasks and send message"))
    expect(modal).to_contain_text("Try again",timeout=16000)
    expect(field).to_have_value(text)
    assert len(requests)==len(records(p))==1
    expect(p.locator('[data-bt-message-role=prompt]')).to_have_count(0)
    h.shot(p,"lost")
    print("PASS one DSH receipt despite lost response, original message unsent and still in composer")
    assert not cu.errors,cu.errors

def again(p,root):
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True).first)
    field=p.locator(".dsb-composer textarea")
    expect(field).to_have_value(text,timeout=12500)
    if mode=="changed":
        expect(p.locator(".hv-send-recovery")).to_have_count(0)
        assert not records(p) and not cu.errors
        print("PASS cold reopen preserved text without stale tasks")
        return
    if mode=="draft":
        restore=btn(p,"Restore tasks")
        expect(restore).to_be_visible()
        h.shot(p,"draft")
        click(p,p.locator(".bt-side").get_by_text("Nova",exact=True).first)
        expect(restore).to_have_count(0)
        expect(field).to_have_value("")
        click(p,p.locator(".bt-side").get_by_text("Lead",exact=True).first)
        click(p,restore)
        expect(p.locator(".dsb-quote-chip")).to_contain_text(title)
        expect(field).to_have_value(text)
        h.shot(p,"restored")
        field.press("Enter")
        expect(p.get_by_role("dialog",name="Run scheduled tasks once?")).to_contain_text(prompt)
        click(p,btn(p,"Cancel"))
        click(p,btn(p,"Remove Nova · "+title))
        expect(restore).to_have_count(0)
        expect(field).to_have_value(text)
        assert not records(p) and not cu.errors
        print("PASS restored only in original chat, fresh review, cancelled, text intact, zero runs")
        return
    assert len(records(p))==1
    h.shot(p,"restart")
    check=btn(p,"Check delivery")
    if baseline:
        expect(check).to_have_count(0)
        expect(p.locator(".dsb-quote-chip")).to_have_count(0)
        expect(p.get_by_role("dialog",name="Run scheduled tasks once?")).to_have_count(0)
        print("BEFORE one receipt, text restored but no delivery status in original chat")
        return
    expect(check).to_be_visible()
    seen=[]
    def observe(req):
        if req.method=="POST" and req.url.endswith("/api/bot"):
            data=req.post_data_json
            action=(data.get("payload") or {}).get("action","")
            if action in {"mention-run","mention-status"}:seen.append(data["payload"])
    p.on("request",observe)
    click(p,check)
    expect(p.locator(".hv-send-recovery")).to_contain_text("1/1")
    assert len(seen)==1 and seen[0]["action"]=="mention-status"
    assert seen[0]["clientNonce"]==requests[0]["clientNonce"] and "confirm" not in seen[0]
    print("PASS status query used original request ID without a run or confirmation")
    h.shot(p,"confirmed")
    expect(field).to_have_value(text)
    click(p,btn(p,"Dismiss receipt"))
    expect(check).to_have_count(0)
    field.press("Enter")
    expect(p.locator('[data-bt-message-role=prompt]').filter(has_text=text)).to_have_count(1)
    expect(p.locator("[data-bt-message-role=response]").filter(has_text="Noted.")).to_have_count(2,timeout=16000)
    click(p,p.locator(".bt-side").get_by_text("Nova",exact=True).first)
    expect(p.locator("[data-bt-message-role=response]").filter(has_text=summary)).to_have_count(1,timeout=14000)
    h.shot(p,"one-result")
    assert len(records(p))==1 and len(seen)==1
    print("PASS recovered and checked one receipt, message sent separately, no repeated task")
    assert not cu.errors,cu.errors

proposal="本周路线草案"
next_text="下一条先保留"
other="Nova draft"
done="Receipt lost while away."
def chat(p,name):
    click(p,p.locator(".bt-side").get_by_text(name,exact=True).first)

def normal(p,root):
    setup(p)
    field=p.locator(".dsb-composer textarea")
    offers=[]
    queue=[]
    def interrupt(route):
        req=route.request.post_data_json
        if req["endpoint"]!="send":return route.continue_()
        item=req["payload"]
        offers.append(item)
        print("send",len(offers),item.get("fresh",False),len(item.get("files",[])))
        if len(offers)==1:return route.fulfill(status=503,body="Unavailable")
        if item["text"]==done:
            queue.append(route)
            return
        route.continue_()
    p.route("**/api/bot",interrupt)
    field.fill("本周路线")
    ime=p.context.new_cdp_session(p)
    ime.send("Input.imeSetComposition",dict(text="caoan",selectionStart=5,selectionEnd=5))
    expect(field).to_have_value("本周路线caoan")
    field.evaluate("""e=>e.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',bubbles:true,cancelable:true,isComposing:true}))""")
    ime.send("Input.insertText",dict(text="草案"))
    ime.detach()
    field.evaluate("""e=>e.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',keyCode:229,bubbles:true,cancelable:true}))""")
    expect(field).to_have_value(proposal)
    p.wait_for_timeout(350)
    assert not offers
    h.shot(p,"ime")
    print("PASS composition and keyCode 229 did not submit")
    field.press("Enter")
    retry=btn(p,"Retry send")
    expect(retry).to_be_visible(timeout=12000)
    field.fill(next_text)
    h.shot(p,"failed")
    chat(p,"Nova")
    expect(retry).to_have_count(0)
    expect(field).to_have_value("")
    field.fill(other)
    chat(p,"Lead")
    expect(field).to_have_value(next_text)
    click(p,retry)
    expect(retry).to_have_count(0,timeout=14000)
    assert len(offers)==2 and offers[0]["requestId"]==offers[1]["requestId"] and not offers[1].get("fresh")
    prompts=p.locator("[data-bt-message-role=prompt]")
    expect(prompts.filter(has_text=proposal)).to_have_count(1)
    expect(field).to_have_value(next_text)
    print("PASS 503 retry same request ID, one prompt, independent draft unchanged")
    field.fill(done)
    field.press("Enter")
    expect(field).to_have_value("")
    for _ in range(80):
        if queue:break
        p.wait_for_timeout(100)
    assert len(queue)==1
    chat(p,"Nova")
    expect(field).to_have_value(other)
    route=queue.pop()
    assert route.fetch().json()["value"] is True
    route.abort("connectionclosed")
    p.wait_for_timeout(1800)
    expect(field).to_have_value(other)
    chat(p,"Lead")
    expect(prompts.filter(has_text=done)).to_have_count(1,timeout=18000)
    expect(retry).to_have_count(0,timeout=8000)
    expect(field).to_have_value("")
    h.shot(p,"reconciled")
    assert len(offers)==3 and not cu.errors,cu.errors
    print("PASS lost accepted response during chat switch, cleared recovered text with no redispatch")

def normal_again(p,root):
    chat(p,"Lead")
    expect(p.locator("[data-bt-message-role=prompt]")).to_have_count(2,timeout=13000)
    expect(btn(p,"Retry send")).to_have_count(0)
    field=p.locator(".dsb-composer textarea")
    expect(field).to_have_value("")
    chat(p,"Nova")
    expect(field).to_have_value(other)
    assert not cu.errors,cu.errors
    print("PASS cold reopen kept exactly two sent messages and the other draft")

def previous(p,root):
    chat(p,"Lead")
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=text)).to_have_count(1,timeout=14000)
    expect(p.locator(".dsb-composer textarea")).to_have_value("")
    chat(p,"Nova")
    expect(p.locator("[data-bt-message-role=response]").filter(has_text=summary)).to_have_count(1,timeout=14000)
    assert len(records(p))==1 and not cu.errors
    print("PASS #133 reopened the same temporary profile with one task and one message")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("one-result.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:
            h.APP=current

if __name__=="__main__":
    if mode=="recover" and len(sys.argv)>4:
        old=Path(sys.argv[4]).resolve(strict=True)
        desktop=h.desktop
        h.desktop=rollback
    cu.Model=Model
    cu.exercise=checked(normal if mode=="normal" else first)
    cu.restart=checked(normal_again if mode=="normal" else again)
    cu.main()
