"""DS-Bot file watcher, local model, real isolated workspace and Electron."""
from pathlib import Path
import io
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"inbox"))
from inbox import api,checked,click,cu,expect,h,tab

dark="dark" in sys.argv[3:]
auto="auto" in sys.argv[3:]
title="Report changes"
prompt="List only the filenames that changed."
secret="DATA-MUST-STAY-LOCAL"
state={"turns":0,"errors":[]}

class Model(h.Replay):
    def do_POST(self):
        payload=self.rfile.read(int(self.headers["Content-Length"]))
        observed=b"source_input_json" in payload and prompt.encode() in payload
        if observed:
            state["turns"]+=1
            for token in [b"New: reports/today.txt",b"Edited: reports/plan.txt",b"Removed: reports/old.txt"]:
                if token not in payload:
                    state["errors"].append("missing "+str(token))
            if secret.encode() in payload or b"unselected.txt" in payload:
                state["errors"].append("unexpected file data")
        h.REPLIES=["Three changes received." if observed else "Local replay ready."]
        self.rfile=io.BytesIO(payload)
        super().do_POST()

def press(p,text):
    item=p.get_by_role("button",name=text,exact=True).first
    expect(item).to_be_enabled(timeout=10000)
    click(p,item)

def open_tasks(p):
    tab(p,"Computer")
    click(p,p.locator(".hv-desk").get_by_text("Schedule",exact=True))

def task(p):
    rows=api(p,"schedules")["tasks"]
    assert len(rows)==1 and rows[0]["kind"]=="event" and rows[0]["trigger"]=="files" and not rows[0].get("scheduledAt")
    return rows[0]

def panel(p):
    row=p.locator(".bt-task-copy").filter(has_text=title)
    expect(row).to_be_visible()
    if row.get_attribute("aria-expanded")!="true":
        click(p,row)
    press(p,"File changes")
    dlg=p.get_by_role("dialog",name="File changes")
    expect(dlg).to_be_visible()
    return dlg

def verify(p):
    entry=task(p)
    records=api(p,"hive-routine",action="history",id=entry["id"],sessionId=entry["sessionId"])["records"]
    assert len(records)==state["turns"]==1 and not state["errors"],state["errors"]
    return records[0]["messageId"]

def first(p,root):
    h.choose(p,mode="Dark" if dark else "Light")
    bot=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=bot,name="Lead",model=h.MODEL)
    folder=root.parent/"reports"
    folder.mkdir()
    for name in ["old.txt","plan.txt"]:
        (folder/name).write_text(secret)
    (root.parent/"readme.txt").write_text(secret)
    (root.parent/"unselected.txt").write_text(secret)
    (folder/"skip").symlink_to(root.parent,target_is_directory=True)
    open_tasks(p)
    press(p,"New task")
    form=p.locator(".bt-task-form")
    form.get_by_placeholder("Morning briefing").fill(title)
    form.locator("textarea").fill(prompt)
    click(p,form.get_by_role("button",name="Files",exact=True))
    h.shot(p,"new")
    press(p,"Choose files")
    dlg=p.get_by_role("dialog",name="File changes")
    expect(dlg).to_be_visible()
    expect(dlg.get_by_role("button",name="Start watching")).to_be_disabled()
    press(p,"Open reports")
    expect(dlg.get_by_label("Watch reports/plan.txt",exact=True)).to_be_visible()
    expect(dlg.get_by_text("skip",exact=True)).to_have_count(0)
    click(p,dlg.get_by_label("Watch reports",exact=True))
    h.shot(p,"folder")
    press(p,"Up")
    click(p,dlg.get_by_label("Watch readme.txt",exact=True))
    minutes=dlg.get_by_role("spinbutton")
    expect(minutes).to_have_value("15")
    minutes.fill("4")
    expect(dlg.get_by_role("button",name="Start watching")).to_be_disabled()
    minutes.fill("5")
    h.shot(p,"selection")
    press(p,"Start watching")
    expect(dlg).to_have_count(0,timeout=13000)
    task(p)
    dlg=panel(p)
    expect(dlg).to_contain_text("Files 3")
    expect(dlg).to_contain_text("Deliveries 0")
    (root.parent/"unselected.txt").write_text(secret+"ignored")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for changes")
    assert state["turns"]==0
    h.shot(p,"watching")
    print("PASS native folder and file selection, ignored link, 5 minute minimum, no old or unrelated delivery")
    folder.rename(root.parent/"moved")
    press(p,"Check now")
    expect(dlg).to_contain_text("A selection is missing")
    h.shot(p,"missing")
    (root.parent/"moved").rename(folder)
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for changes")
    assert state["turns"]==0
    print("PASS missing directory reported without firing, restore kept the prior reading")
    (folder/"today.txt").write_text(secret)
    (folder/"plan.txt").write_text(secret+"edit")
    (folder/"old.txt").unlink()
    if auto:
        print("Waiting for a real five-minute check with no user input")
    else:
        press(p,"Check now")
    expect(dlg).to_contain_text("Delivered to chat",timeout=350000 if auto else 16000)
    expect(dlg).to_contain_text("Deliveries 1")
    for key in ["New: reports/today.txt","Edited: reports/plan.txt","Removed: reports/old.txt"]:
        expect(dlg).to_contain_text(key)
    h.shot(p,"changes")
    press(p,"Close")
    press(p,"Deliveries")
    expect(p.get_by_role("button",name="Show reply",exact=True)).to_be_visible(timeout=20000)
    state["receipt"]=verify(p)
    press(p,"Show reply")
    expect(p.get_by_text("Three changes received.",exact=True).first).to_be_visible(timeout=12000)
    h.shot(p,"reply")
    assert not cu.errors
    print("PASS one real DSH turn for added, changed and removed relative filenames, no content marker, receipt opened chat")

def again(p,root):
    open_tasks(p)
    dlg=panel(p)
    expect(dlg).to_contain_text("Deliveries 1")
    press(p,"Check now")
    expect(dlg).to_contain_text("Watching for changes")
    assert verify(p)==state["receipt"]
    press(p,"Change")
    expect(dlg.get_by_label("Watch readme.txt",exact=True)).to_be_checked()
    click(p,dlg.get_by_label("Watch readme.txt",exact=True))
    dlg.get_by_role("spinbutton").fill("10")
    press(p,"Start watching")
    expect(dlg).to_have_count(0)
    dlg=panel(p)
    expect(dlg).to_contain_text("Files 2")
    expect(dlg).to_contain_text("Every 10 min")
    assert verify(p)==state["receipt"]
    h.shot(p,"revised")
    press(p,"Close")
    press(p,"Pause task")
    expect(p.get_by_role("button",name="Resume task",exact=True)).to_be_visible()
    assert task(p)["status"]=="paused"
    press(p,"Delete task")
    press(p,"Click again to delete")
    expect(p.locator(".bt-task-copy")).to_have_count(0)
    assert not cu.errors
    print("PASS restart did not duplicate, revised selection and cadence, kept receipt, paused and removed")

if __name__=="__main__":
    cu.Model=Model
    cu.exercise=checked(first)
    cu.restart=checked(again)
    cu.main()
