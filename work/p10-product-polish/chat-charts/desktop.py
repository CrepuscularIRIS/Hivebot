"""DSH chart roundtrip on two private displays. No real gateway or user keys."""
from pathlib import Path
import json
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record, log

mode=sys.argv[3]
group=mode=="group"
chat="Launch" if group else "Nova"
prompt="Plot quarterly sales by region." if group else "Plot the quarterly sales figures."
pending={}
steps=[]
sent=False
title="Sales by quarter and region" if group else "Sales by quarter"
spec={"title":title,"marks":[{"type":"barY","options":{"x":"quarter","y":"sales"}}]}
data=[dict(quarter="Q"+str(i+1),sales=v,region="east") for i,v in enumerate([120,185,143,210])]
if group:
    spec["marks"][0]["options"]["fill"]="region"
    data+=[dict(quarter="Q"+str(i+1),sales=v,region="west") for i,v in enumerate([90,132,166,158])]
args=dict(spec=spec,data=data)

def respond(body):
    record(dict(body,messages=[m for m in body['messages'] if m.get('content')]))
    last=body["messages"][-1]
    if last["role"]=="tool" and last.get("tool_call_id") in pending:
        action=pending.pop(last["tool_call_id"])
        raw=last["content"]
        result=json.loads(raw if isinstance(raw,str) else "".join(x.get("text","") for x in raw))
        assert "error" not in result,str(result)[:130]
        print("DSH render_plot OK",action)
        steps.append(action)
        if action=="catalog":
            assert any(s["spec"]["title"]==title for s in result["charts"])
            return "chart",args
        md=result["markdown"]
        assert json.loads(md.splitlines()[1])==args
        return None,md
    if body.get("tools") and any(prompt in str(m.get("content")) for m in body["messages"] if m["role"]=="user") and not steps and not pending:
        names={x["function"]["name"] for x in body["tools"]}
        if mode=="baseline":
            assert "render_plot" not in names
            steps.append("baseline")
            return None,"\x60\x60\x60chart\n"+json.dumps(args,ensure_ascii=False,separators=(",",":"))+"\n\x60\x60\x60"
        assert "render_plot" in names
        return "catalog",{"charts":"bar"}
    if body.get("tools") and "Show invalid data" in str(last["content"]):
        return None,'\x60\x60\x60chart\n{"spec":{"marks":[{"type":"invalid"}]}}\n\x60\x60\x60'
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
                        function=dict(name="render_plot", arguments=json.dumps(data)),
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


from threading import Lock
guard=Lock()
active=last_write=0

def btn(p,text):
    return p.get_by_role("button",name=text,exact=True)

def plot(scope):
    frame=scope.frame_locator(".hv-plot-view iframe").frame_locator("iframe")
    expect(frame.locator("h1")).to_have_text(title,timeout=13000)
    expect(frame.locator("#plot svg").first).to_be_visible()
    assert frame.locator("html").evaluate("el=>el.style.colorScheme")==("dark" if group else "light")
    bars=frame.locator('g[aria-label="bar"] :is(rect,path)')
    expect(bars).to_have_count(len(data))
    return frame,bars

def old_view(p,root):
    n=len(log)
    if mode!="baseline":click(p,row(p,chat))
    expect(p.locator(".bt-msg .md-code").filter(has_text=title).last).to_be_visible()
    expect(p.locator(".hv-plot")).to_have_count(0)
    h.shot(p,"before" if mode=="baseline" else "rollback")
    assert len(log)==n and not cu.errors
    print("PASS #123 original data as DS code, no new model request")

def deny(route):
    req=route.request
    if req.method=="POST" and (req.post_data_json.get("payload") or {}).get("op")=="chart-viewer":
        route.abort()
    else:route.continue_()

def first(p,root):
    global sent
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
    card=p.locator(".hv-plot")
    expect(card).to_have_count(1,timeout=17000)
    assert steps==["catalog","chart"],steps
    expect(row(p,chat).locator(".bt-row-preview")).to_contain_text("Chart")
    frame,bars=plot(card)
    expect(btn(card,"Expand")).to_be_visible()
    if group:expect(frame.locator("li")).to_have_count(2)
    h.shot(p,"group" if group else "inline")
    print("PASS DSH render_plot catalog, markup and sandboxed bars",chat,len(data))
    bars.first.hover()
    tip=frame.locator('g[aria-label="tip"]')
    expect(tip).to_contain_text("120",timeout=4500)
    h.shot(p,"dark-tip" if group else "tip")
    before=frame.locator("svg").first.bounding_box()["width"]
    click(p,btn(card,"Expand"))
    dlg=p.get_by_role("dialog",name=title)
    full,marks=plot(dlg)
    assert full.locator("svg").first.bounding_box()["width"]>before
    marks.last.hover()
    h.shot(p,"dark-full" if group else "expanded")
    if group:
        marks.last.click()
        p.keyboard.press("Escape")
    else:click(p,btn(dlg,"Close chart"))
    expect(dlg).to_have_count(0)
    click(p,btn(card,"Show source"))
    expect(card.locator(".md-code")).to_contain_text(title)
    expect(card.locator("iframe")).to_have_count(0)
    h.shot(p,"dark-source" if group else "source")
    click(p,btn(card,"Show source"))
    plot(card)
    print("PASS tooltip, expanded viewport, close, DS source and return")
    if mode=="error":
        send(p,"Show invalid data")
        expect(card.last.get_by_role("alert")).to_be_visible()
        h.shot(p,"invalid")
        click(p,btn(card.last,"Show source"))
        expect(card.last.locator(".md-code")).to_contain_text("invalid")
        print("PASS invalid mark keeps original code")
    assert not cu.errors,cu.errors

def again(p,root):
    if mode=="baseline":
        click(p,row(p,chat))
        return old_view(p,root)
    n=len(log)
    if mode=="rollback":p.route("**/api/bot",deny)
    click(p,row(p,chat))
    card=p.locator(".hv-plot").first
    if mode=="rollback":
        expect(card.get_by_role("alert")).to_be_visible(timeout=18000)
        h.shot(p,"retry")
        p.unroute("**/api/bot",deny)
        click(p,btn(card,"Try again"))
    plot(card)
    assert n==len(log) and not cu.errors,cu.errors
    print("PASS restored after restart without model call",mode)

def switch(pw,home,run,**kwargs):
    if sent:
        h.APP=previous
        desktop(pw,home,lambda p:checked(old_view)(p,home/"workspace/Hive Desk"),**kwargs)
        h.APP=current
    desktop(pw,home,run,**kwargs)

if __name__=="__main__":
    if mode=="rollback":
        previous=Path(sys.argv[4]).resolve(strict=True)
        assert previous!=h.APP and not (previous/"resources/app/node_modules/ds-bot/src/host/upstream/page-kit/chart.js").exists()
        desktop,current=h.desktop,h.APP
        h.desktop=switch
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
