"""Only via inbox/replay.sh. Real DSH and tools, disposable loopback model."""
import json
from pathlib import Path
import sys
from threading import Event
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3]
prompt="Review the release files and present the checklist."
answer="Release checklist ready."
steps=[]
arrived=Event()
finish=Event()
calls=[]
class Model(cu.Model):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        active=req.get("tools") and prompt in json.dumps(req["messages"])
        delta={"role":"assistant"}
        if active and len(calls)<len(steps):
            name,args=steps[len(calls)]
            assert name in [t["function"]["name"] for t in req["tools"]]
            calls.append(name)
            print("DSH request",len(calls),name)
            delta["tool_calls"]=[dict(index=0,id="call_"+str(len(calls)),type="function",
                function=dict(name=name,arguments=json.dumps(args)))]
        else:
            if active:
                arrived.set()
                if not finish.wait(45):print("fixture pause timed out")
            delta["content"]=answer if active else "Ready."
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        for obj,reason in [(delta,None),({},"tool_calls" if "tool_calls" in delta else "stop")]:
            msg=dict(id="chatcmpl-steps",model="ui-replay",object="chat.completion.chunk",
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

def toggle(p,was):
    h.prefs(p,"General")
    control=p.get_by_role("switch",name="Show tool steps",exact=True)
    expect(control).to_have_attribute("aria-checked",str(was).lower())
    control.scroll_into_view_if_needed()
    p.wait_for_timeout(950)
    assert control.evaluate("""el=>{const b=el.getBoundingClientRect()
      return el.contains(document.elementFromPoint(b.left+b.width/2,b.top+b.height/2))}""")
    click(p,control)
    expect(control).to_have_attribute("aria-checked",str(not was).lower())
    if not was:h.shot(p,"setting")
    h.close(p)

def first(p,root):
    appearance(p,"Dark" if mode=="zh" else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(900)
    watch=p.locator(".hv-tool-steps")
    if mode in ("main","zh","ask"):
        toggle(p,False)
        if mode=="zh":
            chinese(p)
            p.set_viewport_size({"width":390,"height":844})
            p.emulate_media(reduced_motion="reduce")
    if mode=="ask":
        steps.append(("ask_user",dict(question="Which checks?",multiSelect=True,
            allowCustom=False,options=[dict(label="Install"),dict(label="Restart")])))
        finish.set()
        send(p,prompt)
        option=p.locator("button.bt-q-opt").filter(has=p.get_by_text("Install",exact=True))
        expect(option).to_be_visible(timeout=18000)
        expect(watch).to_have_attribute("data-phase","waiting")
        expect(watch).to_contain_text("Waiting for your answer")
        btn=watch.locator(".hv-tool-steps-toggle")
        if btn.get_attribute("aria-expanded")=="false":click(p,btn)
        expect(watch).to_contain_text("Ask user")
        h.shot(p,"waiting")
        click(p,watch.locator(".hv-tool-steps-toggle"))
        expect(option).to_be_visible()
        click(p,option)
        click(p,p.get_by_role("button",name="Submit",exact=True))
        expect(p.get_by_text(answer,exact=True)).to_be_visible(timeout=16000)
        expect(watch.locator(".hv-tool-steps-toggle")).to_have_attribute("aria-expanded","false")
        assert calls==["ask_user"]
        expect(watch).to_have_attribute("data-phase","done")
        print("PASS waiting until answered, folding leaves question usable, answered once")
        return
    file=root/"release.md"
    file.write_text("# June review\n\nConfirm installer and recovery.")
    (root/"reference.txt").write_text("CONTEXT-ONLY-5512")
    steps.extend([("list_bots",{}),("job_list",{}),
        ("read",{"file_path":str(file)}),("read",{"file_path":str(root/"reference.txt")}),
        ("list_bot_models",{}),("list_bots",{}),("read",{"file_path":str(root/"missing.txt")}),
        ("job_list",{}),("present",{"files":[{"path":str(file),"description":"Release checklist"}]})])
    try:
        send(p,prompt)
        for i in range(360):
            if arrived.is_set():break
            p.wait_for_timeout(250)
        assert arrived.is_set(),calls
        p.wait_for_timeout(900)
        h.shot(p,"live")
        if mode in ("main","zh"):
            print("live",watch.all_inner_texts())
            expect(watch).to_have_count(1)
            btn=watch.locator(".hv-tool-steps-toggle")
            expect(btn).to_have_attribute("aria-expanded","true")
            expect(watch.locator(".hv-tool-step")).to_have_count(6)
            expect(watch.locator("small").first).to_contain_text("2")
            assert "CONTEXT-ONLY" not in watch.inner_text()
            if mode=="main":
                click(p,btn)
                expect(btn).to_have_attribute("aria-expanded","false")
                p.wait_for_timeout(650)
                expect(btn).to_have_attribute("aria-expanded","false")
                click(p,btn)
                expect(btn).to_have_attribute("aria-expanded","true")
                print("PASS live 6 visible, 2 earlier groups, manual collapse and expand")
        else:
            expect(watch).to_have_count(0)
    finally:
        finish.set()
    expect(p.get_by_text(answer,exact=True)).to_be_visible(timeout=18000)
    p.wait_for_timeout(1300)
    h.shot(p,"done")
    if mode in ("before","off"):
        expect(watch).to_have_count(0)
        expect(p.get_by_role("button",name="Preview release.md",exact=True)).to_be_visible()
        print("PASS only delivery and answer, no extra disclosure")
        return
    expect(btn).to_have_attribute("aria-expanded","false")
    if mode=="zh":btn.click()
    else:click(p,btn)
    expect(watch.locator(".hv-tool-step")).to_have_count(8)
    expect(watch.locator('[data-state=error]')).to_have_count(1)
    expect(btn.locator("time")).to_be_visible()
    expect(watch).to_contain_text("×2")
    assert "CONTEXT-ONLY" not in watch.inner_text()
    expect(watch).to_contain_text("文件不存在" if mode=="zh" else "File not found")
    assert watch.evaluate("""el=>el.querySelector('.hv-tool-steps-toggle').getBoundingClientRect().bottom<=
        el.querySelector('.hv-tool-steps-body').getBoundingClientRect().top+1""")
    print("settled",watch.inner_text())
    h.shot(p,"expanded")
    if mode=="zh":
        assert watch.evaluate("el=>el.scrollWidth<=el.clientWidth && getComputedStyle(el.querySelector('svg')).transitionDuration==='0s'")
        expect(btn).to_contain_text("9 次调用")
        print("PASS Chinese 390px dark reduced motion")
        return
    click(p,watch.get_by_role("button",name="Preview release.md",exact=True))
    dialog=p.get_by_role("dialog",name="release.md",exact=True)
    expect(dialog.get_by_role("heading",name="June review")).to_be_visible()
    h.shot(p,"preview")
    p.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()
    toggle(p,True)
    expect(watch).to_have_count(0)
    expect(p.get_by_text(answer,exact=True)).to_have_count(1)
    expect(p.get_by_role("button",name="Preview release.md",exact=True)).to_be_visible()
    h.shot(p,"disabled")
    toggle(p,False)
    expect(btn).to_have_attribute("aria-expanded","false")
    print("PASS 9 tools, 8 groups, failed read, preview, toggle off preserves reply and delivery, re-enable")

def again(p,root):
    expect(p.get_by_text(answer,exact=True)).to_have_count(1)
    if mode in ("main","zh","ask"):
        btn=p.locator(".hv-tool-steps-toggle")
        expect(btn).to_have_attribute("aria-expanded","false")
        btn.focus()
        btn.press("Enter")
        expect(p.locator(".hv-tool-step")).to_have_count(1 if mode=="ask" else 8)
        print("PASS restart with preference, keyboard expansion and history")
    else:expect(p.locator(".hv-tool-steps")).to_have_count(0)
    h.shot(p,"restart")
    assert not cu.errors,cu.errors

def previous(p,root):
    expect(p.get_by_text(answer,exact=True)).to_have_count(1)
    expect(p.locator(".hv-tool-steps")).to_have_count(0)
    expect(p.get_by_role("button",name="Preview release.md",exact=True)).to_be_visible()
    h.shot(p,"rollback")
    print("PASS rollback to previous desktop, single reply and original delivery")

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
