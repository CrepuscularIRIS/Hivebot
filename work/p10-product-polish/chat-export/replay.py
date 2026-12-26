"""Export via the real DS-Bot sidebar, Electron download and save dialog."""
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "inbox"))
from inbox import api, checked, click, cu, expect, h, row

saved = {}
attach = "file" in sys.argv[3:]
private = "Release notes for Friday" + (" · 发布记录" if attach else "")
group = "Team only: launch Monday"

def send(p, text):
    field = p.locator(".dsb-composer textarea")
    field.fill(text)
    field.press("Enter")
    expect(p.locator('[data-bt-message-role=prompt]').filter(has_text=text).last).to_be_visible()
    expect(p.locator('[data-bt-message-role=response]').filter(has_text="Replay complete.").last).to_be_visible(timeout=20000)
    p.wait_for_timeout(2400)

def export(p,root,name,stage,cancel=False):
    # Leave downloads with Electron. CDP clients may redirect them to test storage.
    session=p.context.browser.new_browser_cdp_session()
    session.send("Browser.setDownloadBehavior",{"behavior":"default"})
    session.detach()
    folder = root.parents[1] / "Downloads"
    dest = folder / (name.lower()+"-chat.md")
    before = dest.read_bytes() if dest.exists() else None
    click(p,row(p,name).first,"right")
    action = p.get_by_role("menuitem",name="Export chat",exact=True)
    expect(action).to_be_visible()
    expect(p.get_by_role("menuitem",name="Copy conversation as Markdown",exact=True)).to_be_visible()
    h.shot(p,stage+"-menu")
    click(p,action)
    save = p.get_by_role("button",name="Save",exact=True)
    expect(save).to_be_visible(timeout=10000)
    inputs=[f for f in p.locator("input").all() if f.is_visible()]
    assert any(field.input_value()==dest.name for field in inputs)
    path=next(f for f in inputs if f.input_value().startswith("/"))
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,p.get_by_role("button",name="Go",exact=True))
    expect(path).to_have_value(str(folder))
    h.shot(p,stage+"-picker")
    if cancel:
        click(p,p.get_by_role("button",name="Cancel",exact=True))
        expect(save).not_to_be_visible()
        p.wait_for_timeout(500)
        assert (dest.read_bytes() if dest.exists() else None)==before
        print("PASS cancel kept the previous destination unchanged",name)
        return
    click(p,save)
    expect(save).not_to_be_visible()
    for _ in range(80):
        if dest.exists() and dest.stat().st_size:break
        p.wait_for_timeout(100)
    if not dest.exists():
        print([s[:280] for s in (folder.parent/"log").read_text(errors="replace").splitlines() if "download" in s.lower()][-4:])
        print(list(folder.parent.rglob("*-chat.md")))
    assert dest.exists(),list(folder.iterdir())
    result=dest.read_text()
    assert result.startswith("# "+name+"\n") and " UTC" in result,result[:280]
    assert "Replay complete." in result and "**You**" in result,result[:280]
    assert (private in result)==(name=="Nova"),result[:280]
    assert (group in result)==(name=="Launch"),result[:280]
    assert not re.search(r'ui-replay|litellm|<tool|call_|offline-fixture|/tmp/',result)
    if attach:
        assert ("- 交付清单.txt" in result)==(name=="Nova"),result[:280]
        assert "DO-NOT-EXPORT-ATTACHMENT-BYTES" not in result
        print("PASS attachment visibility and name only",name)
    if stage=="reopened":
        assert result==saved[name]
    saved[name]=result
    Path(sys.argv[2],stage+".md").write_text(result)
    print("PASS",stage,dest.name,"actual UTF-8 download, correct sender, UTC, no sibling chat or tool trace")

def first(p,root):
    (root.parents[1]/"Downloads").mkdir(exist_ok=True)
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,model=h.MODEL,name="Lead")
    for name in ("Nova","Atlas"):
        api(p,"create-bot",name=name,role="Design",instructions="Reply briefly.",model=h.MODEL)
        p.wait_for_timeout(1400)
    bots=api(p,"state",since=0)["bots"]
    api(p,"create-room",name="Launch",members=[b["id"] for b in bots],admin=lead,greet=False,workDir=str(root))
    h.choose(p,mode="Light")
    click(p,row(p,"Nova"))
    if attach:
        p.locator('.dsb-composer input[type=file]').set_input_files(
            dict(name="交付清单.txt",mimeType="text/plain",buffer=b"DO-NOT-EXPORT-ATTACHMENT-BYTES"))
        expect(p.locator(".dsb-attach-rail")).to_contain_text("交付清单.txt")
        h.shot(p,"attachment")
    send(p,private)
    click(p,row(p,"Launch"))
    export(p,root,"Nova","private")
    export(p,root,"Nova","cancel",True)
    send(p,group)
    h.choose(p,mode="Dark")
    export(p,root,"Launch","team")
    assert not cu.errors

def again(p,root):
    # Retain the previous original and ask for a fresh download to the default name.
    dest=root.parents[1]/"Downloads/nova-chat.md"
    dest.rename(dest.with_suffix(".previous"))
    export(p,root,"Nova","reopened")
    assert dest.read_bytes()==dest.with_suffix(".previous").read_bytes()
    assert not cu.errors
    print("PASS restart, unopened DM history is byte-identical")

def rollback(p,root):
    for name,text in [("Nova",private),("Launch",group)]:
        click(p,row(p,name))
        expect(p.locator("[data-bt-message-role=prompt]").filter(has_text=text).last).to_be_visible()
        assert (root.parents[1]/"Downloads"/(name.lower()+"-chat.md")).read_text()==saved[name]
    click(p,row(p,"Launch"),"right")
    expect(p.get_by_role("menuitem",name="Copy conversation as Markdown",exact=True)).to_be_visible()
    expect(p.get_by_role("menuitem",name="Export chat",exact=True)).to_have_count(0)
    h.shot(p,"rollback")
    assert not cu.errors
    print("PASS #118 read both conversations, native copy available, new menu absent, downloads untouched")

def switch(pw,home,run,**opts):
    if saved:
        h.APP=old
        desktop(pw,home,lambda p:checked(rollback)(p,home/"workspace/Hive Desk"),**opts)
    h.APP=new
    desktop(pw,home,run,**opts)

if __name__=="__main__":
    if "rollback" in sys.argv[3:]:
        desktop,new=h.desktop,h.APP
        old=Path(sys.argv[sys.argv.index("rollback")+1]).resolve(strict=True)
        assert old!=new and not (old/"resources/app/node_modules/ds-bot/src/host/chat-export.mjs").exists()
        h.desktop=switch
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
