"""Loopback model with a cancellable SSE stream. No tool calls or web interception."""
import sys, json, time, io
from pathlib import Path
from threading import Event
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"chat-helpers"))
import desktop as prior
from desktop import checked, click, cu, expect, h, row, send

prior.mode="saved"
waiting=Event()
cancelled=Event()
token="Hold a test stream until cancelled"

class Model(cu.Model):
    def do_POST(self):
        raw=self.rfile.read(int(self.headers["Content-Length"]))
        body=json.loads(raw)
        if waiting.is_set() or not any(m.get("role")=="user" and token in str(m.get("content")) for m in body["messages"]):
            self.rfile=io.BytesIO(raw)
            return super().do_POST()
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        waiting.set()
        print("Local model received continuation")
        try:
            for i in range(300):
                delta={"role":"assistant","content":"Reviewing the notes"} if not i else {"content":"."}
                item=dict(id="replay-live",model="ui-replay",object="chat.completion.chunk",
                          created=int(time.time()),choices=[dict(index=0,delta=delta,finish_reason=None)])
                self.wfile.write(("data: "+json.dumps(item)+"\n\n").encode())
                self.wfile.flush()
                time.sleep(.12)
        except (ConnectionResetError,BrokenPipeError):
            cancelled.set()
            print("Loopback streaming connection closed before completion")

def live(p,root):
    click(p,row(p,"Nova"))
    card=p.locator(".hv-helper")
    expect(card).to_have_attribute("data-state","completed",timeout=13000)
    click(p,card.locator(".hv-helper-select"))
    details=p.locator("#helper-panel")
    expect(details).to_contain_text("Replay complete.")
    h.shot(p,"files")
    click(p,details.get_by_role("button",name="View files in chat"))
    expect(p.locator("[data-helper-files].bt-message-jump")).to_contain_text("review.md",timeout=4000)
    h.shot(p,"jump")
    print("PASS saved deliverable located in the matching child transcript")
    submitted=[]
    def observe(req):
        if req.method=="POST" and req.url.endswith("/api/bot"):
            data=req.post_data_json
            if data.get("endpoint")=="send" and data["payload"].get("text")==token:
                submitted.append(data["payload"])
    p.on("request",observe)
    field=p.locator(".dsb-composer textarea")
    field.fill(token)
    field.press("Enter")
    for _ in range(90):
        if waiting.is_set():break
        p.wait_for_timeout(100)
    assert waiting.is_set(),"child stream absent"
    assert len(submitted)==1
    payload=submitted[0]
    assert payload["helperParent"]==prior.test_parent and payload["sessionId"]=="session-hive-sample"
    assert prior.api(p,"send",**dict(payload,fresh=False)) is True
    expect(p.get_by_text(token,exact=True)).to_have_count(1)
    print("PASS same request retry acknowledged in the child")
    h.shot(p,"stream")
    click(p,p.locator(".dsb-sub-bar").get_by_role("button",name="Back"))
    card=p.locator(".hv-helper")
    expect(card).to_have_attribute("data-state","running",timeout=8000)
    click(p,card.locator(".hv-helper-select"))
    detail=p.locator("#helper-panel")
    expect(detail).to_contain_text("Reviewing the notes",timeout=8000)
    expect(detail.get_by_role("button",name="View files in chat")).to_have_count(0)
    h.shot(p,"active")
    assert not cancelled.is_set()
    click(p,card.get_by_role("button",name="Stop helper",exact=True))
    expect(card).to_have_attribute("data-state","stopped",timeout=12000)
    assert cancelled.wait(3)
    expect(detail).to_have_attribute("data-state","stopped")
    expect(detail).not_to_contain_text("Reviewing the notes")
    h.shot(p,"cancelled")
    click(p,card.locator(".hv-helper-select"))
    send(p,"Continue parent after cancellation")
    expect(p.get_by_text(token,exact=True)).to_have_count(0)
    assert not cu.errors,cu.errors
    print("PASS real child stream interrupted via parent control, aborted confirmed and parent continues")

def restored(p,root):
    click(p,row(p,"Nova"))
    card=p.locator(".hv-helper")
    expect(card).to_have_attribute("data-state","stopped",timeout=15000)
    expect(p.get_by_text("Continue parent after cancellation",exact=True)).to_have_count(1)
    click(p,card.locator(".hv-helper-select"))
    detail=p.locator("#helper-panel")
    click(p,detail.get_by_role("button",name="Open session"))
    expect(p.get_by_text(token,exact=True)).to_have_count(1)
    h.shot(p,"restored")
    assert not cu.errors,cu.errors
    print("PASS cold restart keeps stopped, parent follow-up and exactly one child input")

def sample(home):
    # Append to the same temporary fixture, offline. No workspace path comes from the model.
    import zstandard
    seed(home)
    root=home/"workspace/Hive Desk"
    (root/"review.md").write_text("Review notes")
    path,=(home/".ds-bot/sessions").glob("*/session-hive-sample/session.v4.jsonl.zstd")
    assert path.resolve().is_relative_to(home.resolve())
    with zstandard.open(path,"rt") as source:
        events=[json.loads(line) for line in source if line.strip()]
    turn=next(e["data"]["turn"] for e in reversed(events) if e.get("type")=="turn/end")
    with zstandard.open(path,"at") as target:
        event=dict(seq=events[-1]["seq"]+1,time=int(time.time()*1000),type="deliverables/presented",
                   data=dict(turn=turn,callId="sample",files=[dict(path="review.md",description="Review notes")]))
        target.write(json.dumps(event)+"\n")
    print("Seeded one local file and its delivery event in the offline fixture")

def cold(pw,home,run,**kwargs):
    seeded=prior.sent
    prior.switch(pw,home,run,**kwargs)
    if seeded:
        prior.desktop(pw,home,lambda p:checked(restored)(p,home/"workspace/Hive Desk"),**kwargs)

if __name__=="__main__":
    seed=prior.seed
    prior.seed=sample
    prior.desktop=h.desktop
    h.desktop=cold
    cu.Model=Model
    cu.decide=prior.record
    cu.exercise=checked(prior.first)
    cu.restart=checked(live)
    if sys.argv[3]=="panel":
        import panel
        h.desktop=prior.desktop
        panel.setup(sys.argv[4])
    cu.main()
