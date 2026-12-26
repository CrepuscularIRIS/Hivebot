"""Exercise real DS-Bot delegation, persisted paired ledgers and the desktop sheet."""
import json
from pathlib import Path
import sys
from threading import Event, Lock
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record

old_app = Path(sys.argv[3]).resolve(strict=True)
desktop, current = h.desktop, h.APP
steps=set()
pending={}
ids={}
ready=False
hold=Event()
release=Event()
late=Event()
guard=Lock()
question="Which quarter should I review?"
answer="Use the first quarter."
report="Desk brief delivered."
slow="Hold for the editorial review."
cancelled="The deadline has passed."
note="Private reminder for Vega."
document=note+"\n"+"".join("Desk item %04d · Ready for editorial review.\n" % i for i in range(540))+"End of review."
first="Please prepare the desk brief."
second="Start the review with Nova."
third="Cancel the review."
fourth="Leave a note for Vega."
title="Units by month"
chart={"spec":{"title":title,"marks":[{"type":"barY","options":{"x":"month","y":"units"}}]},
       "data":[{"month":"Jan","units":12},{"month":"Feb","units":20},{"month":"Mar","units":16}]}
products={"items":[{"title":"Field notebook","store":"Studio","price":"$14",
                    "href":"https://store.example.com/notebook","images":[]}]}
def block(kind,data):
    return "\x60\x60\x60"+kind+"\n"+json.dumps(data,separators=(",",":"))+"\n\x60\x60\x60"


def decide(body):
    record(dict(body,messages=[m for m in body["messages"] if m.get("content")]))
    if not body.get("tools"):
        return None,"Desk brief"
    text="\n".join(str(m.get("content","")) for m in body["messages"])
    last=body["messages"][-1]
    if last["role"]=="tool":
        print("Tool receipt",pending.get(last.get("tool_call_id")),str(last.get("content"))[:115])
    def once(code,op,data):
        steps.add(code)
        if op:
            assert op in [t["function"]["name"] for t in body["tools"]],op
        print("Model",code,op or "reply")
        return op,data
    if "You are Lead, a Bot" in text:
        if first in text and "assign" not in steps:
            return once("assign","delegate_work",dict(to="Nova",goal="Prepare a desk brief for the team."))
        if question in text and "answer" not in steps:
            return once("answer","answer_work",dict(answer=answer))
        if report in text and "done" not in steps:
            return once("done",None,"The brief is ready.")
        if second in text and "slow" not in steps:
            return once("slow","delegate_work",dict(to="Nova",goal=slow))
        if third in text and "cancel" not in steps:
            return once("cancel","cancel_work",dict(target="Nova",reason=cancelled))
        if fourth in text and "note" not in steps:
            return once("note","note_bot",dict(to="Vega",note=document))
    elif "You are Nova, a Bot" in text:
        if slow in text:
            hold.set()
            return "hold",None
        if answer in text and "report" not in steps:
            return once("report",None,report+"\n\n"+block("chart",chart)+"\n\n"+block("products",products))
        if "Prepare a desk brief for the team" in text and "question" not in steps:
            return once("question","ask_back",dict(question=question))
    elif "You are Vega, a Bot" in text and note in text:
        steps.add("unexpected-wake")
    return None,"Replay complete."


class Model(cu.Model):
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            with guard:
                op,data=decide(body)
        except Exception as exc:
            print("Model error",repr(exc)[:120])
            cu.errors.append(exc)
            op,data=None,"Replay error."
        delayed=op=="hold"
        if delayed:
            release.wait(65)
            op,data=None,"LATE-REVIEW-4289"
        try:
            self.send_response(200)
            self.send_header("Content-Type","text/event-stream")
            self.end_headers()
            delta={"role":"assistant"}
            if op:
                key="call_"+str(time.time_ns())
                pending[key]=op
                delta["tool_calls"]=[dict(index=0,id=key,type="function",
                    function=dict(name=op,arguments=json.dumps(data)))]
            else:
                delta["content"]=data
            for data,reason in [(delta,None),({},"tool_calls" if op else "stop")]:
                chunk={"id":"chatcmpl-peer","model":"ui-replay","object":"chat.completion.chunk",
                       "created":int(time.time()),"choices":[{"index":0,"delta":data,"finish_reason":reason}]}
                self.wfile.write(("data: "+json.dumps(chunk)+"\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
        except (ConnectionResetError,BrokenPipeError):
            if not delayed:
                raise
        finally:
            if delayed:
                late.set()


def exchange(p,name="Nova"):
    return api(p,"exchange",a=ids["Lead"],b=ids[name])


def until(p,fn):
    for _ in range(140):
        if fn():
            return
        p.wait_for_timeout(130)
    raise AssertionError((sorted(steps),[r["role"] for r in exchange(p)],cu.errors))


def first_pass(p,root):
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    for name in ["Nova","Vega"]:
        api(p,"create-bot",name=name,role="Research",instructions="Reply briefly.",model=h.MODEL)
    p.wait_for_timeout(1200)
    ids.update({b["name"]:b["id"] for b in api(p,"state",since=0)["bots"]})
    h.choose(p,mode="Light")
    expect(p.locator(".bt-pill")).to_contain_text("Lead")
    send(p,first)
    until(p,lambda:"done" in steps)
    rows=exchange(p)
    print("Delivered",[(m["role"],m.get("workRef")) for m in rows])
    assert [r["role"] for r in rows]==["request","ask_back","answer","reply"]
    assert len({m["workRef"] for m in rows})==1
    print("PASS delegate, ask back, answer and terminal reply shared one work reference")
    try:
        send(p,second)
        until(p,hold.is_set)
        send(p,third)
        until(p,lambda:any(r["role"]=="cancelled" for r in exchange(p)))
    finally:
        release.set()
    until(p,late.is_set)
    send(p,fourth)
    until(p,lambda:bool(exchange(p,"Vega")))
    print("After cancellation",[(m["role"],m.get("workRef")) for m in exchange(p)])
    check_history(p)
    print("PASS second work cancelled with in-flight model, delayed response absent, one-way note stayed separate")
    click(p,p.locator(".bt-pill"))
    peers=p.locator(".hv-peers")
    expect(peers.locator(".bt-row-title")).to_have_text(["Vega","Nova"])
    h.shot(p,"list")
    click(p,peers.locator(".bt-row").filter(has_text="Nova"))
    view=p.locator(".bt-exchange")
    expect(view).to_contain_text(question)
    expect(view).to_contain_text(answer)
    expect(view).to_contain_text(report)
    expect(view).to_contain_text(cancelled)
    expect(view).not_to_contain_text(note)
    expect(view.locator(".hv-peer-products")).to_contain_text("Field notebook")
    expect(view.locator(".hv-peer-products button")).to_have_count(0)
    plot=view.frame_locator(".hv-plot-view iframe").frame_locator("iframe")
    expect(plot.locator("h1")).to_have_text(title,timeout=14000)
    expect(plot.locator("#plot svg").first).to_be_visible()
    view.locator(".hv-plot").scroll_into_view_if_needed()
    h.shot(p,"report")
    view.locator(".bt-event").filter(has_text=cancelled).scroll_into_view_if_needed()
    view.locator(".bt-dialog-log").evaluate("node=>{node.scrollTop=node.scrollHeight}")
    h.shot(p,"cancel")
    print("PASS pair drawer, native dialogue, interactive plot and read-only listing")
    await_failure(p,view)


def check_history(p):
    rows=exchange(p)
    assert len({r["id"] for r in rows})==len(rows)==6
    assert rows[4]["workRef"]==rows[5]["workRef"]!=rows[0]["workRef"]
    assert len(exchange(p,"Vega"))==1 and exchange(p,"Vega")[0]["role"]=="note"
    assert "unexpected-wake" not in steps
    assert "LATE-REVIEW-4289" not in str(rows) and note not in str(rows)
    assert not cu.errors,cu.errors


def await_failure(p,view):
    seen=[]
    def route(r):
        body=r.request.post_data_json
        if body.get("endpoint")=="peer-history" and body["payload"].get("op")=="page":
            seen.append(True)
            return r.fulfill(status=503,body="Unavailable")
        return r.continue_()
    p.route("**/api/bot",route)
    expect(view.locator(".hv-peer-error")).to_be_visible(timeout=10000)
    assert seen
    expect(view).to_contain_text(report)
    expect(view).not_to_contain_text("No messages yet")
    expect(view.get_by_role("button",name="Retry")).to_be_in_viewport()
    h.shot(p,"retry")
    p.unroute("**/api/bot",route)
    click(p,view.get_by_role("button",name="Retry"))
    expect(view.locator(".hv-peer-error")).to_have_count(0)
    p.wait_for_timeout(2400)
    expect(view.locator(".hv-peer-error")).to_have_count(0)
    expect(view).to_contain_text(report)
    print("PASS 503 kept complete history and exposed Retry")


def button(p,label):
    return p.get_by_role("button",name=label,exact=True)

def download(p,root,area,name,data):
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    p.context.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior",{"behavior":"default"})
    click(p,button(area,"Save text copy"))
    save=button(p,"Save")
    expect(save).to_be_visible(timeout=8500)
    path=next(f for f in p.locator("input").all() if f.is_visible() and f.input_value().startswith("/"))
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,button(p,"Go"))
    expect(path).to_have_value(str(folder))
    h.shot(p,"save")
    click(p,save)
    expect(save).not_to_be_visible()
    for _ in range(80):
        if (folder/name).exists() and (folder/name).read_bytes()==data:break
        p.wait_for_timeout(100)
    assert (folder/name).read_bytes()==data,[f.name for f in folder.iterdir()]
    print("PASS original name and bytes",name,len(data))

def again(p,root):
    global ready
    check_history(p)
    h.choose(p,mode="Dark")
    click(p,p.locator(".bt-pill"))
    peers=p.locator(".hv-peers")
    expect(peers.locator(".bt-row-title")).to_have_text(["Vega","Nova"])
    click(p,peers.locator(".bt-row").filter(has_text="Vega"))
    view=p.locator(".bt-exchange")
    expect(view).to_contain_text(note)
    expect(view).not_to_contain_text(report)
    expect(view.get_by_role("button",name="Save text copy")).to_be_visible()
    h.shot(p,"note")
    download(p,root,view,"Conversation.txt",document.encode())
    click(p,view.get_by_role("button",name="Close Chat"))
    expect(view).to_have_count(0)
    print("PASS cold restart preserved both pairs, silent note visible without unrelated report")
    ready=True


def previous(p,root):
    check_history(p)
    print("PASS #131 reopened same profile with original delivered records")


def launch(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if ready:
        assert current!=old_app and home.name.startswith("hive-agent-")
        h.APP=old_app
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:
            h.APP=current


if __name__=="__main__":
    h.desktop=launch
    cu.Model=Model
    cu.exercise=checked(first_pass)
    cu.restart=checked(again)
    cu.main()
