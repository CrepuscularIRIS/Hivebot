"""Real desktop and DSH, disposable local model. Only via inbox/replay.sh."""
import json
import errno
import socket
import subprocess
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
prompt="Create a QA bot named Finch." if mode=="tool" else "Check release notes."
later="Summarize the update."
state={"code":401 if mode=="auth" else 0 if mode=="network" else 400,"calls":[]}
gateway_cases = {
    "timeout": (504, "server_error", "SERVER"),
    "timeout-mixed": (504, "invalid_request_error", "INVALID_REQUEST"),
    "bad-gateway-mixed": (502, "invalid_request_error", "INVALID_REQUEST"),
}
if mode in gateway_cases:
    state["code"] = gateway_cases[mode][0]

class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        history=json.dumps(req["messages"],ensure_ascii=False)
        active=req.get("tools") and prompt in history
        create=mode=="tool" and active and not state["calls"]
        if active:
            code=200 if create else state["code"]
            state["calls"].append(code)
            print("MODEL",code,"source prompt count",history.count(prompt),"newer",history.count(later))
            if not code:
                self.connection.shutdown(socket.SHUT_RDWR)
                self.connection.close()
                return
            if mode=="auth" and code==200:
                state['repaired']=self.headers.get('Authorization')=='Bearer local-repair-only'
            if code!=200:
                self.send_response(code)
                self.send_header("Content-Type","application/json")
                self.send_header("x-request-id","local-probe")
                self.end_headers()
                kind = gateway_cases[mode][1] if mode in gateway_cases else "invalid_request_error"
                self.wfile.write(json.dumps({"error":{"message":"Fixture request rejected. PRIVATE-FIXTURE-DETAIL","type":kind}}).encode())
                return
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        text=("Recovered reply "+str(len(state["calls"]))) if active else "Ready."
        delta={"role":"assistant","content":text}
        if create:
            args=dict(name="Finch",role="QA",instructions="Check installation notes only.")
            delta={"role":"assistant","tool_calls":[dict(index=0,id="call_create",type="function",
                function=dict(name="create_bot",arguments=json.dumps(args)))]}
        for obj,reason in [(delta,None),({},"tool_calls" if create else "stop")]:
            msg=dict(id="chatcmpl-retry",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=obj,finish_reason=reason)])
            self.wfile.write(("data: "+json.dumps(msg)+"\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")

def chinese(p):
    h.prefs(p,"General")
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    p.wait_for_timeout(1050)
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    h.close(p)

def test_address(action):
    ip="/usr/sbin/ip"
    # Explicitly verify network isolation even when run manually.
    if len(sys.argv)!=5 or not sys.argv[4].startswith("net:[") or str(Path("/proc/self/ns/net").readlink())==sys.argv[4]:
        raise RuntimeError("Offline tests require a private network namespace")
    links=json.loads(subprocess.check_output([ip,"-j","-d","link","show"]))
    if {link["ifname"] for link in links}!={"lo","replay0"} or not any(
        l["ifname"]=="replay0" and l.get("linkinfo",{}).get("info_kind")=="dummy" for l in links
    ):
        raise RuntimeError("Use offline.sh with a private dummy adapter")
    if action:
        (h.OUT/(action+".request")).touch(exist_ok=False)
        for _ in range(50):
            if (h.OUT/(action+".ready")).exists():
                return
            time.sleep(.1)
        raise TimeoutError("network transition failed")


def first(p,root):
    appearance(p,"Dark" if mode=="zh" else "Light")
    if mode in ("zh","gateway","timeout-mixed"):chinese(p)
    current = api(p, "state", since=0)
    if mode in gateway_cases:
        assert current["computer"]["enabled"] is False
    lead=current["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(900)
    requests=[]
    def observe(r):
        if r.method=="POST" and r.url.endswith("/api/bot") and r.post_data_json.get("endpoint")=="resume":
            requests.append(r.post_data_json["payload"])
    p.on("request",observe)
    if mode=="gateway":
        expect(p.get_by_text("Ready.",exact=True).first).to_be_visible(timeout=18000)
        server=local[0]
        address=server.server_address
        assert address[0]=="127.0.0.1" and address[1]>0
        server.shutdown()
        server.server_close()
        with socket.socket() as probe:
            assert probe.connect_ex(address)==errno.ECONNREFUSED
        print("PASS loopback model gateway stopped, TCP connection refused")
    if mode=="offline":
        expect(p.get_by_text("Ready.",exact=True).first).to_be_visible(timeout=18000)
        server=local[0]
        address=server.server_address
        test_address("del")
        with socket.socket() as probe:
            assert probe.connect_ex(address)==errno.ENETUNREACH
        assert server.socket.getsockopt(socket.SOL_SOCKET,socket.SO_ACCEPTCONN)
        print("PASS ENETUNREACH on a private dummy interface, gateway still listening")
    start=time.monotonic()
    send(p,prompt)
    card=p.locator(".bt-fail").last
    expect(card).to_be_visible(timeout=90000)
    p.wait_for_timeout(1200)
    bot=api(p,"state",since=0)["bots"][0]
    failure=bot["failures"][lead]
    print("failure",failure["turn"],failure["code"],failure.get("retryScope"),"text",card.inner_text())
    if mode!="before":
        assert "PRIVATE-FIXTURE" not in card.inner_text()
        if mode=="tool":
            assert failure["retryScope"]["retryable"] is False
            assert sum(b["name"]=="Finch" for b in api(p,"state",since=0)["bots"])==1
            expect(card.get_by_role("button",name="Retry",exact=True)).to_have_count(0)
            expect(card).to_contain_text("Check the work already done")
            h.shot(p,"tool")
            print("PASS created Finch once, subsequent failure has review hint and no Retry")
            return
        if mode=="zh":
            p.set_viewport_size({"width":390,"height":710})
            p.emulate_media(reduced_motion="reduce")
            p.wait_for_timeout(700)
            assert card.evaluate("el=>getComputedStyle(el).animationName==='none' && el.scrollWidth<=el.clientWidth")
            h.shot(p,"narrow")
            card.get_by_role("button",name="收起错误提示").click()
            expect(p.locator(".dsb-composer textarea")).to_be_focused()
            print("PASS Chinese narrow dark 390px, reduced motion, focus")
            return
        if mode in ("network","gateway","offline") or mode in gateway_cases:
            zh=mode in ("gateway","timeout-mixed")
            if mode in gateway_cases:
                expected, _, classification = gateway_cases[mode]
                assert failure["code"] == classification and failure["status"] == expected
                if expected == 504:
                    expect(card).to_contain_text("等待模型网关响应超时（504）。" if zh else "The model gateway timed out (504).")
                else:
                    expect(card).to_contain_text("Model request failed at the gateway (502).")
                assert state["calls"] and set(state["calls"]) == {expected}
                detail = card.locator(".bt-fail-tech")
                detail.locator("summary").click()
                expect(detail.locator("dl")).to_contain_text(str(expected))
                assert "PRIVATE-FIXTURE" not in card.text_content()
                # Capture the copy payload inside this temporary renderer only.
                # Never read or write the machine clipboard during an acceptance run.
                copied = detail.evaluate("""async el => {
                  const original = Object.getOwnPropertyDescriptor(navigator, 'clipboard')
                  let text
                  Object.defineProperty(navigator, 'clipboard', {
                    configurable: true, value: {writeText: async value => { text = value }}
                  })
                  try { el.querySelector('button.bt-fail-copy').click(); return text }
                  finally {
                    if (original) Object.defineProperty(navigator, 'clipboard', original)
                    else delete navigator.clipboard
                  }
                }""")
                assert f"HTTP status: {expected}" in copied and "PRIVATE-FIXTURE" not in copied
                assert "Message:" not in copied
                print("PASS gateway card, details and captured copy payload omit provider text, status", expected)
                h.shot(p,"details")
                detail.locator("summary").click()
            elif mode=="offline":
                # The built-in proxy maps the unreachable upstream to HTTP 502.
                assert failure["code"]=="SERVER" and failure["status"]==502
                expect(card).to_contain_text("Model request failed at the gateway (502).")
                expect(card).not_to_contain_text("Local replay failed")
            else:
                assert failure["code"]=="TRANSPORT"
            expect(card).to_contain_text("请检查网络和模型网关" if zh else "Check your network and model gateway.")
            print("Visible after seconds",round(time.monotonic()-start,2))
            h.shot(p,mode)
            if mode=="gateway":
                assert not state["calls"]
                recovery=original_server(address,Model)
                local.append(recovery)
                h.Thread(target=recovery.serve_forever,daemon=True).start()
                print("Loopback model gateway restarted on the same port")
            if mode=="offline":
                assert not state["calls"]
                test_address("add")
                with socket.create_connection(address,timeout=2):
                    print("PASS network restored with same listening socket")
            count=len(state["calls"])
            state["code"]=200
            click(p,card.get_by_role("button",name="重试" if zh else "Retry",exact=True))
            expect(p.get_by_text("Recovered reply "+str(count+1),exact=True)).to_be_visible(timeout=16000)
            assert state["calls"] == [gateway_cases[mode][0] if mode in gateway_cases else 0]*count+[200]
            expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=prompt)).to_have_count(1)
            h.shot(p,"recovered")
            print("PASS",mode,"failed requests received",count,"one original prompt, one recovery")
            return
        click(p,card.locator("summary"))
        if mode=="auth":
            assert failure["code"]=="AUTH" and "PRIVATE-FIXTURE" not in card.inner_text()
            expect(card.get_by_role("button",name="Retry",exact=True)).to_have_count(0)
            h.shot(p,"auth")
            click(p,card.get_by_role("button",name="Enter the key again",exact=True))
            h.shot(p,"repair")
            p.locator(".bt-model-key input").first.fill("local-repair-only")
            state["code"]=200
            click(p,p.locator(".bt-model-key").get_by_role("button",name="Save",exact=True))
            p.wait_for_timeout(2500)
            if len(state["calls"])==1:
                click(p,card.get_by_role("button",name="Retry",exact=True))
            expect(p.get_by_text("Recovered reply 2",exact=True)).to_be_visible(timeout=15000)
            print("credential replaced on loopback",state.get("repaired"))
            assert state["repaired"] and state["calls"]==[401,200]
            print("PASS 401, no raw error or premature retry, saved replacement used once")
            return
        expect(card.locator("details")).to_contain_text("PRIVATE-FIXTURE-DETAIL")
        h.shot(p,"details")
        click(p,card.locator("summary"))
        click(p,card.get_by_role("button",name="Dismiss error"))
        expect(p.locator(".dsb-composer textarea")).to_be_focused()
        expect(p.locator(".bt-run-expand")).to_be_visible()
        h.shot(p,"collapsed")
        click(p,p.locator(".bt-run-expand"))
        expect(card).to_be_visible()
        print("PASS details, dismiss, composer focus and reopen")
        if mode=="resume":return
    h.shot(p,"error")
    state["code"]=200
    click(p,card.get_by_role("button",name="Retry",exact=True))
    expect(p.get_by_text("Recovered reply 2",exact=True).last).to_be_visible(timeout=16000)
    p.wait_for_timeout(1300)
    print("attempts",requests)
    h.shot(p,"retried")
    send(p,later)
    expect(p.get_by_text("Recovered reply 3",exact=True).last).to_be_visible(timeout=16000)
    p.wait_for_timeout(1500)
    replay=p.evaluate("""payload=>fetch('/api/bot',{method:'POST',
      headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:'resume',payload})}).then(r=>r.json())""",requests[0])
    print("replay",replay)
    p.wait_for_timeout(3900)
    print("model calls after delayed retry",state['calls'])
    h.shot(p,"late")
    if mode=="before":
        assert replay["ok"] and state["calls"]==[400,200,200,200]
    else:
        assert replay["error"]["code"]=="bot/stale" and state["calls"]==[400,200,200]
        assert len([r for r in requests if r==requests[0]])==2
        assert p.locator("[data-bt-message-role=prompt]").filter(has_text=prompt).count()==1
        print("PASS late retry refused, single original prompt and no fourth invocation")

def again(p,root):
    if mode in ("auth","gateway","network","offline") or mode in gateway_cases:
        expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=prompt)).to_have_count(1)
        expect(p.locator("[data-bt-message-role=response]").filter(has_text="Recovered reply "+str(len(state["calls"])))).to_have_count(1)
        assert state["calls"].count(200)==1
        print("PASS restart retained a single reply without replay")
    if mode=="resume":
        p.wait_for_timeout(850)
        h.shot(p,"reopened")
        if p.locator(".bt-run-expand").count():click(p,p.locator(".bt-run-expand"))
        card=p.locator(".bt-fail").last
        state["code"]=200
        click(p,card.get_by_role("button",name="Retry",exact=True))
        expect(p.get_by_text("Recovered reply 2",exact=True).last).to_be_visible(timeout=15000)
        print("PASS cold retry recovered after restart")
    if mode=="tool":
        assert sum(b["name"]=="Finch" for b in api(p,"state",since=0)["bots"])==1
        assert state["calls"]==[200,400]
        print("PASS one Finch and no replay after restart")
    if mode=="main":
        expect(p.get_by_text("Recovered reply 3",exact=True)).to_have_count(1)
        assert state["calls"]==[400,200,200]
        print("PASS restart with one copy of newer reply")
    h.shot(p,"restart")
    assert not cu.errors,cu.errors
def previous(p,root):
    expect(p.get_by_text("Recovered reply 3",exact=True)).to_have_count(1)
    assert state["calls"]==[400,200,200]
    h.shot(p,"rollback")
    print("PASS previous application same temporary home, no extra reply")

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
if mode in ("gateway","offline"):
    local=[]
    original_server=h.ThreadingHTTPServer
    def capture(address,handler):
        if mode=="offline":
            test_address(None)
            address=("192.0.2.1",0)
        server=original_server(address,handler)
        local.append(server)
        return server
    h.ThreadingHTTPServer=capture
    try:
        cu.main()
    finally:
        for replacement in local[1:]:
            replacement.shutdown()
            replacement.server_close()
else:
    cu.main(start_desk=mode not in gateway_cases)
