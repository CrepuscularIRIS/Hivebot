"""Native memory dialog in a disposable desktop, including downgrade."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance,api,checked,click,cu,expect,h

mode=sys.argv[3]
zh=mode=="zh"
lead=None
def shot(p,name):
    p.wait_for_timeout(410)
    assert not cu.errors,cu.errors
    h.shot(p,name)
def open_entries(p):
    click(p,p.get_by_text("电脑" if zh else "Computer",exact=True).first)
    click(p,p.locator(".hv-links").get_by_text("记忆" if zh else "Memory",exact=True))
    expect(p.locator(".bt-mem")).to_be_visible()
    click(p,p.locator(".bt-mem-head [aria-haspopup=menu]"))
    click(p,p.locator(".bt-mem-menu button").first)
    expect(p.locator(".bt-mem-section")).to_have_count(2)
    p.wait_for_timeout(300)
def first(p,root):
    global lead
    appearance(p,"Dark" if zh else "Light")
    lead=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=lead,name="Lead",model=h.MODEL)
    p.wait_for_timeout(1000)
    if zh:
        h.prefs(p,"General")
        control=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
        p.wait_for_timeout(850)
        click(p,control.locator(".bt-set-control button").first)
        p.wait_for_timeout(600)
        if not p.get_by_text("简体中文",exact=True).last.is_visible():
            click(p,control.locator(".bt-set-control button").first)
        click(p,p.get_by_text("简体中文",exact=True).last)
        expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
        h.close(p)
    if mode=="scope":
        return scopes(p,root)
    open_entries(p)
    if mode=="before":
        expect(p.locator(".hv-note-add")).to_have_count(0)
        shot(p,"before")
        print("PASS original desktop entries without direct editor")
        return
    exercise(p,root)
def again(p,root):
    if mode=="scope":
        assert len(entries(p))==2
        check_scopes(p)
    elif mode!="before":verify(p,root)

def check_scopes(p):
    state=api(p,"state",since=0)
    peer=next(b["id"] for b in state["bots"] if b["name"]=="Nova")
    room=state["rooms"][0]["id"]
    def export(scope,**target):
        return api(p,"hive-notes",op="export",scope=scope,**target)["markdown"]
    assert [e["text"] for e in api(p,"memory-view",botId=peer)["entries"]]==[shared]
    assert export("team",botId=peer)=="# MEMORY.md\n\n- "+shared+"\n"
    assert export("group",roomId=room)=="# MEMORY.md\n\n- Room only\n"
    assert export("own",botId=lead)=="# MEMORY.md\n\n- "+one+"\n"
    print("PASS second Bot sees team only, exact group and own exports isolated")
def scopes(p,root):
    api(p,"create-bot",name="Nova",role="Research",instructions="Reply briefly.",model=h.MODEL)
    bots=api(p,"state",since=0)["bots"]
    api(p,"create-room",name="Launch",members=[b["id"] for b in bots],admin=lead,greet=False,workDir=str(root))
    room=api(p,"state",since=0)["rooms"][0]["id"]
    for scope,text in [("own",one),("team",shared),("group","Initial")]:
        target=dict(roomId=room) if scope=="group" else dict(botId=lead)
        view=api(p,"hive-notes",op="add",scope=scope,text=text,**target)
    e=view["entries"][0]
    api(p,"hive-notes",op="edit",roomId=room,scope="group",id=e["id"],topic=e["topic"],text=e["text"],next="Room only")
    check_scopes(p)
    try:api(p,"hive-notes",op="add",scope="own",botId=lead,text="sk-"+"abcdefghi"*6)
    except ValueError:print("PASS synthetic secret refused")
    else:raise AssertionError("unexpected token in memory")

one="先写观测地点" if zh else "Include the survey location."
two="每次标注样地和日期" if zh else "Include the survey location and date."
shared="每周五交周报" if zh else "Publish the field report every Friday."
calls=[]
cu.decide=lambda body:calls.append(1)
def entries(p):return api(p,"memory-view",botId=lead)["entries"]
def download(p,root,idx,name,text):
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    p.context.browser.new_browser_cdp_session().send("Browser.setDownloadBehavior",{"behavior":"default"})
    click(p,p.locator(".hv-note-tools").nth(idx).locator("button").first)
    save=p.locator("button.dsb-card-btn").filter(has_text="Save")
    expect(save).to_be_visible(timeout=8500)
    path=next(f for f in p.locator("input").all() if f.is_visible() and f.input_value().startswith("/"))
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,p.get_by_role("button",name="Go",exact=True).first)
    expect(path).to_have_value(str(folder))
    click(p,save)
    expect(save).not_to_be_visible()
    dest=folder/name
    for _ in range(80):
        if dest.exists() and dest.stat().st_size:break
        p.wait_for_timeout(100)
    assert dest.read_text()=="# MEMORY.md\n\n- "+text+"\n"
    print("PASS native download with exact scope and content",name)

def exercise(p,root):
    form=p.locator(".hv-note-form")
    field=form.locator("input")
    submit=form.locator("button[type=submit]")
    def begin(idx):click(p,p.locator(".hv-note-add").nth(idx))
    def write(text):
        field.fill(text)
        click(p,submit)
        expect(form).not_to_be_visible()
        expect(p.get_by_text(text,exact=True).first).to_be_visible()
    start=len(calls)
    begin(0)
    field.fill("x"*301)
    expect(submit).to_be_disabled()
    field.fill(one)
    click(p,form.locator("button").first)
    assert not entries(p)
    begin(0)
    write(one)
    old=entries(p)[0]
    begin(1)
    write(shared)
    click(p,p.locator(".hv-note-edit").first)
    expect(field).to_have_value(one)
    field.fill(two)
    shot(p,"editing")
    write(two)
    assert sorted((e["scope"],e["text"]) for e in entries(p))==[("own",two),("team",shared)]
    print("PASS cancel, length limit, add private and shared, edit exactly one entry")
    shot(p,"notes")
    search=p.locator(".hv-note-search input")
    search.fill("周报" if zh else "FRIDAY")
    expect(p.locator(".bt-mem-entry-text")).to_have_count(1)
    expect(p.locator(".bt-mem-entry-text")).to_have_text(shared)
    shot(p,"search")
    search.fill("")
    if zh:return
    for case in [dict(op="edit",scope="own",text=one,id=old["id"],topic=None,next="Stale"),
                 dict(op="remove",scope="team",text=two,id=old["id"],topic=None),
                 dict(op="add",scope="group",text="Wrong scope")]:
        try:api(p,"hive-notes",botId=lead,**case)
        except ValueError:continue
        raise AssertionError(case["op"])
    original=entries(p)
    api(p,"hive-notes",botId=lead,op="add",scope="own",text=two)
    assert entries(p)==original
    print("PASS stale text, wrong scope and invalid target refused, duplicate add idempotent")
    download(p,root,0,"memory-own.md",two)
    download(p,root,1,"memory-team.md",shared)
    remove=p.locator(".bt-mem-entry").last.locator(".bt-mem-remove").last
    click(p,remove)
    assert len(entries(p))==2
    click(p,remove)
    expect(p.locator(".bt-mem-entry-text")).to_have_count(1)
    assert [e["text"] for e in entries(p)]==[two]
    click(p,p.locator(".bt-mem-head [aria-haspopup=menu]"))
    click(p,p.locator(".bt-mem-menu button").nth(1))
    undo=p.get_by_role("button",name="Undo this change",exact=True).first
    expect(undo).to_be_visible()
    shot(p,"history")
    click(p,undo)
    click(p,p.get_by_role("button",name="Click again to undo",exact=True).first)
    expect(p.get_by_text("Undone",exact=True).first).to_be_visible()
    assert {e["text"] for e in entries(p)}=={two,shared}
    assert len(calls)==start
    print("PASS confirmed delete and undo, no model calls for local operations")
def verify(p,root):
    assert {e["text"] for e in entries(p)}=={two,shared}
    open_entries(p)
    expect(p.locator(".bt-mem-entry-text")).to_have_count(2)
    shot(p,"reopened")
    print("PASS native entries persisted after restart")
def previous(p,root):
    open_entries(p)
    assert {e["text"] for e in entries(p)}=={two,shared}
    expect(p.locator(".hv-note-add")).to_have_count(0)
    expect(p.locator(".bt-mem-entry-text")).to_have_count(2)
    shot(p,"rollback")
    print("PASS previous desktop reads both scopes")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("reopened.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:h.APP=current
if mode=="main" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback
cu.exercise=checked(first)
cu.restart=checked(again)
cu.main()
