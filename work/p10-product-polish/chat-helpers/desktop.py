"""Private Electron DM. Only the helper streams, their stop replies and model are fixtures."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record

mode=sys.argv[3]
sent=False
test_parent=None
prompt="Can I mention sandbox-3 or stopped without triggering controls?"

def fixture(p,restarted):
    bot=next(b for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")
    parent=bot.get("sessionId") or bot["id"]
    p.evaluate(Path(__file__).with_name("frames.js").read_text(),dict(parent=parent,restarted=restarted))
    click(p,row(p,"Nova"))
    p.wait_for_function("window.snapshots>0",timeout=9000)
    expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=prompt)).to_be_visible()
    return parent

def old_view(p,root):
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True))
    fixture(p,False)
    p.wait_for_timeout(800)
    expect(p.locator(".hv-helper")).to_have_count(0)
    print("PASS #125 same synthetic catalog, original real history, no helper shelf")
    h.shot(p,"before")

def first(p,root):
    global sent,test_parent
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1550)
    h.choose(p,mode="Light")
    click(p,row(p,"Nova"))
    send(p,prompt)
    sent=True
    expect(p.locator(".hv-helper")).to_have_count(0)
    assert api(p,"stop-subagent",sessionId="sandbox-3",parentSessionId=lead) is False
    print("PASS real host refuses unknown child. Plain DM text gives no controls.")
    if mode=="saved":
        nova=next(b for b in api(p,"state",since=0)["bots"] if b["name"]=="Nova")
        test_parent=nova.get("sessionId") or nova["id"]
        return
    if mode=="baseline":return old_view(p,root)
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True))
    parent=fixture(p,False)
    cards=p.locator(".hv-helper")
    expect(cards).to_have_count(3)
    for i,state in enumerate(["completed","failed","running"]):
        expect(cards.nth(i)).to_have_attribute("data-state",state)
    click(p,cards.first.locator(".hv-helper-toggle"))
    expect(cards.first.locator("strong").filter(has_text="Ready")).to_be_visible()
    assert "hidden fixture" not in cards.first.inner_text()
    click(p,cards.last.locator(".hv-helper-toggle"))
    activity=cards.last.get_by_role("button",name="Tool activity · 2")
    if activity.count() and activity.get_attribute("aria-expanded")=="false":click(p,activity)
    expect(cards.last).to_contain_text("read_file × 2")
    expect(cards.last).to_contain_text("Checking the second option.")
    h.shot(p,"helpers")
    print("PASS simulated child streams: markdown report, error, live activity, no reasoning")
    stop=p.get_by_role("button",name="Stop helper",exact=True)
    expect(stop).to_have_count(1)
    click(p,stop)
    expect(cards.last.get_by_role("alert")).to_be_visible()
    click(p,stop)
    expect(stop).to_be_disabled()
    expect(cards.last).to_have_attribute("data-state","running")
    assert p.evaluate("window.attempts")==[dict(sessionId="sandbox-3",parentSessionId=parent)]*2
    p.evaluate("window.confirmEnd()")
    expect(cards.last).to_have_attribute("data-state","stopped")
    expect(stop).to_have_count(0)
    expect(cards.last).not_to_contain_text("Checking the second option.")
    print("PASS simulated refusal, retry, disabled pending, stopped only on aborted, exact child and parent")
    h.shot(p,"stopped")
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True))
    expect(cards).to_have_count(0)
    click(p,row(p,"Nova"))
    send(p,"Continue the real parent DM")
    print("PASS no cards on Lead; real parent accepts follow-up")
    assert not cu.errors,cu.errors

def again(p,root):
    if mode=="saved":
        click(p,row(p,"Nova"))
        card=p.locator(".hv-helper")
        expect(card).to_have_count(1,timeout=13000)
        diagnostic=p.evaluate("""async parent=>{
          const c=new AbortController()
          const response=await fetch('api/bot/session?'+new URLSearchParams({id:'session-hive-sample',parent,mode:'continuable'}),{signal:c.signal})
          const first=await response.body.getReader().read()
          c.abort()
          return [response.status,new TextDecoder().decode(first.value).slice(0,440)]
        }""",test_parent)
        if 'event: error' in diagnostic[1]:print(diagnostic)
        expect(card).to_have_attribute("data-state","completed",timeout=10000)
        click(p,card.locator(".hv-helper-toggle"))
        expect(card).to_contain_text("Replay complete.")
        h.shot(p,"persisted")
        click(p,card.get_by_role("button",name="Open session"))
        expect(card).to_have_count(0)
        expect(p.get_by_text("Replay complete.",exact=True).last).to_be_visible()
        h.shot(p,"lineage")
        assert not cu.errors,cu.errors
        print("PASS persisted synthetic child via real DSH catalog, session follow, report and DS-Bot child viewer")
        return
    if mode=="baseline":return old_view(p,root)
    h.choose(p,mode="Dark")
    click(p,p.locator(".bt-side").get_by_text("Lead",exact=True))
    fixture(p,True)
    cards=p.locator(".hv-helper")
    expect(cards.last).to_have_attribute("data-state","stopped")
    click(p,cards.nth(1).locator(".hv-helper-toggle"))
    expect(cards.nth(1)).to_contain_text("could not finish")
    h.shot(p,"dark")
    print("PASS restart with replayed terminal frames, dark theme, original DM retained")
    assert not cu.errors,cu.errors

def seed(home):
    # Offline only, between launches, using only the empty HOME created by cu.main.
    import json,time,zstandard
    assert home.name.startswith("hive-agent-") and home.resolve()!=Path.home().resolve()
    sessions=home/".ds-bot/sessions"
    paths=list(sessions.glob("*/"+test_parent+"/session.v4.jsonl.zstd"))
    assert len(paths)==1 and paths[0].resolve().is_relative_to(home.resolve()),[x.name for x in sessions.glob("*/*/*")][:6]
    path=paths[0]
    with zstandard.open(path,"rt") as source:
        rows=[json.loads(line) for line in source if line.strip()]
    header=rows[0]
    assert header["id"]==test_parent
    child="session-hive-sample"
    destination=path.parent.with_name(child)/path.name
    destination.parent.mkdir()
    with zstandard.open(destination,"wt") as target:
        target.write(json.dumps(dict(header,id=child,parentSession=test_parent,origin="subagent",delegationDepth=1))+"\n")
    with zstandard.open(destination,"at") as target:
        descriptor=dict(seq=rows[1]["seq"],time=header["createdAt"],type="subagent/descriptor",
                        data=dict(version=3,mode="continuable",provider="local",label="Review delivery notes"))
        target.write(json.dumps(descriptor)+"\n")
        for entry in rows[1:]:
            target.write(json.dumps(dict(entry,seq=entry["seq"]+1))+"\n")
    with zstandard.open(path,"at") as target:
        event=dict(seq=rows[-1]["seq"]+1,time=int(time.time()*1000),type="subagent/catalog",
                   data=dict(version=3,childId=child,childCreatedAt=header["createdAt"],
                             mode="continuable",name="reviewer",label="Review delivery notes"))
        target.write(json.dumps(event)+"\n")
    print("Seeded isolated copy of completed test conversation as a child while app closed")

def switch(pw,home,run,**kwargs):
    if sent and mode=="saved":
        seed(home)
    elif sent:
        h.APP=previous
        desktop(pw,home,lambda p:checked(old_view)(p,home/"workspace/Hive Desk"),**kwargs)
        h.APP=current
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if mode=="saved":
        desktop=h.desktop
        h.desktop=switch
    if mode=="rollback":
        previous=Path(sys.argv[4]).resolve(strict=True)
        assert previous!=h.APP
        desktop,current=h.desktop,h.APP
        h.desktop=switch
    cu.decide=record
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
