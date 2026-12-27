"""Use DS-Bot, DSH and a local SSE fixture in two isolated Xvfb displays."""
from pathlib import Path
import json
import sys
from threading import Event
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"transcript"))
from desktop import appearance, api, checked, click, cu, expect, h, send

mode=sys.argv[3] if len(sys.argv)>3 else "light"
baseline=mode=="before"
live=mode=="stream"
prompt="Show the station readings."
end="End of report."
first="[North](https://example.test/n)"
long="dry-"+"0123456789"*11
header="| [Station](https://example.test/ref) | Qty | **Observation** |\n|:--|--:|:--|\n"
source=[
    (first,"2","`oak`"),
    ("East","12","秋, rain"),
    ("South","-4","=2+3"),
    ("West","",long),
]
def line(item):
    return "| "+" | ".join(item)+" |\n"
prefix="### Station survey\n\n"+header+"".join(map(line,source))
rtl="| المحطة | العدد |\n|:---|---:|\n| شمال | ١٢ |\n"
tail="\n"+rtl+"\n```python\nprint('report')\n```\n\n$E=mc^2$\n\n"+end
resume=Event()
# Match apps/web/e2e/fixtures/markdown-table.tsx at the pinned Rakazo commit.
items=[(f"item-{n+1:02d}",str(n*7%13)) for n in range(12)]
wide=["Column "+str(n+1) for n in range(12)]
fixture="| Item | Qty |\n| --- | --- |\n"+"".join(map(line,items))+"\n"
fixture+=line(wide)+line(["---"]*12)+line(["value-"+str(n+1)+" padded to force overflow" for n in range(12)])
fixture+="\n"+end

class Model(h.Replay):
    def do_POST(self):
        msg=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        active=msg.get("tools") and prompt in json.dumps(msg["messages"])
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        def chunk(text,stop=False):
            obj=dict(id="chatcmpl-survey",model="ui-replay",object="chat.completion.chunk",
                created=int(time.time()),choices=[dict(index=0,delta=dict(content=text,role="assistant"),
                finish_reason="stop" if stop else None)])
            self.wfile.write(("data: "+json.dumps(obj)+"\n\n").encode())
            self.wfile.flush()
        if active and mode=="fixture":
            chunk(fixture)
        elif active:
            chunk(prefix)
            if live:
                if not resume.wait(54): print("timeout waiting on streamed table")
                chunk(line(("New station","22","Added while reading")))
            chunk(tail)
        else: chunk("Noted.")
        chunk("",True)
        self.wfile.write(b"data: [DONE]\n\n")

def button(scope,name):
    return scope.get_by_role("button",name=name,exact=True)

def measure(p,table):
    values=table.evaluate("""t=>{
      const scroller=t.closest('.md-table-wrap')
      const r=t.querySelector('tr:last-child td:last-child')
      const chat=t.closest('[data-bt-scroll]')||document.documentElement
      return {cell:r.scrollWidth-r.clientWidth,wrap:scroller.scrollWidth-scroller.clientWidth,
        whiteSpace:getComputedStyle(r).whiteSpace,chat:chat.scrollWidth-chat.clientWidth,
        viewport:innerWidth}
    }""")
    print("layout",values)
    if not baseline:
        assert values["cell"]<=1 and values["chat"]<=1 and values["whiteSpace"]=="normal"

def read():
    # Separate process to avoid blocking the browser while it owns the X selection.
    import subprocess
    return subprocess.check_output([sys.executable,"-c",
        "import tkinter as t; r=t.Tk(); r.withdraw(); print(r.clipboard_get(),end='')"]).decode()

def save(p,root,dialog,cancel):
    session=p.context.browser.new_browser_cdp_session()
    session.send("Browser.setDownloadBehavior",{"behavior":"default"})
    session.detach()
    folder=root.parents[1]/"Downloads"
    folder.mkdir(exist_ok=True)
    dest=folder/"table.csv"
    click(p,button(dialog,"Download CSV"))
    commit=button(p,"Save")
    expect(commit).to_be_visible(timeout=9000)
    inputs=[f for f in p.locator("input").all() if f.is_visible()]
    assert any(f.input_value()==dest.name for f in inputs)
    path=next(f for f in inputs if f.input_value().startswith("/"))
    if path.input_value()!=str(folder):
        path.fill(str(folder))
        click(p,button(p,"Go"))
    expect(path).to_have_value(str(folder))
    h.shot(p,"picker")
    click(p,button(p,"Cancel") if cancel else commit)
    expect(commit).not_to_be_visible()
    if cancel:
        p.wait_for_timeout(450)
        assert not dest.exists()
        print("PASS cancel did not create a CSV")
        return
    for _ in range(60):
        if dest.exists() and dest.stat().st_size: break
        p.wait_for_timeout(100)
    expected="\ufeffStation,Qty,Observation\nEast,12,\"秋, rain\"\nNorth,2,oak\nSouth,-4,'=2+3\nWest,,"+long
    assert dest.read_bytes()==expected.encode(),dest.read_bytes()
    print("PASS native picker table.csv UTF-8 BOM, comma escaped, formula quoted and signed number retained")

def original(p,chat):
    cards=chat.locator(".hv-table-card")
    expect(cards).to_have_count(2,timeout=16000)
    first=cards.first
    rows=first.locator("tbody tr")
    expect(rows).to_have_count(12)
    qty=button(first,"Sort by Qty")
    for direction,name in [("ascending","item-01"),("descending","item-12"),(None,"item-01"),
                           ("ascending","item-01"),("descending","item-12")]:
        click(p,qty)
        assert first.locator("th").last.get_attribute("aria-sort")==direction
        expect(rows.first).to_contain_text(name)
    click(p,button(first,"Copy rows"))
    expect(button(first,"Copied")).to_be_visible()
    order=sorted(items,key=lambda item:int(item[1]),reverse=True)
    assert read()=="Item\tQty\n"+"\n".join("\t".join(row) for row in order)
    click(p,button(first,"Expand table"))
    panel=p.locator(".hv-table-dialog")
    expect(panel.locator("tbody tr")).to_have_count(12)
    expect(button(panel,"Close table")).to_be_focused()
    h.shot(p,"twelve")
    p.keyboard.press("Tab")
    expect(panel.locator("section")).to_be_focused()
    p.keyboard.press("Shift+Tab")
    expect(button(panel,"Close table")).to_be_focused()
    p.keyboard.press("Escape")
    expect(button(first,"Expand table")).to_be_focused()
    print("PASS upstream 12-row fixture, all clipboard cells, Tab within dialog and focus restored")
    p.set_viewport_size({"width":620,"height":720})
    scroll=cards.last.locator("section")
    scroll.scroll_into_view_if_needed()
    assert scroll.evaluate("s=>s.scrollWidth>s.clientWidth&&s.closest('[data-bt-scroll]').scrollWidth<=s.closest('[data-bt-scroll]').clientWidth+1")
    scroll.evaluate("s=>s.scrollLeft=s.scrollWidth")
    expect(button(cards.last,"Sort by Column 12")).to_be_in_viewport()
    h.shot(p,"wide")
    print("PASS wide fixture overflows inside the table only, column twelve reachable")
    # Simulate denied async and legacy clipboard APIs in the temporary renderer.
    p.evaluate("""()=>{
      Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:()=>Promise.reject(Error())}})
      document.execCommand=()=>false
    }""")
    button(cards.last,"Copy rows").click()
    manual=cards.last.locator("textarea[readonly]")
    expect(manual).to_be_visible()
    assert manual.input_value().startswith("Column 1\tColumn 2")
    h.shot(p,"manual")
    print("PASS both write paths denied, selectable fallback contains actual TSV")
    assert not cu.errors,cu.errors

def chinese(p,chat):
    # Open the native Settings flyout in the temporary desktop only.
    p.locator(".bt-account").first.click()
    p.locator(".bt-menu").get_by_text("Settings",exact=True).click()
    p.locator(".bt-settings-nav").get_by_text("General",exact=True).click()
    row=p.locator(".bt-set-row").filter(has=p.get_by_text("Language",exact=True))
    click(p,row.locator(".bt-set-control button").first)
    click(p,p.get_by_text("简体中文",exact=True).last)
    expect(p.locator(".bt-settings-nav")).to_contain_text("通用")
    p.keyboard.press("Escape")
    card=chat.locator(".hv-table-card").first
    click(p,button(card,"按Qty排序"))
    expect(card.locator("tbody tr").first).to_contain_text("South")
    click(p,button(card,"展开表格"))
    dialog=p.get_by_role("dialog",name="表格",exact=True)
    expect(button(dialog,"关闭表格")).to_be_focused()
    expect(button(dialog,"下载 CSV")).to_be_visible()
    expect(button(dialog,"复制表格")).to_be_visible()
    h.shot(p,"chinese")
    click(p,button(dialog,"关闭表格"))
    expect(button(card,"展开表格")).to_be_focused()
    print("PASS DS-Bot General language switch, Chinese table controls and close click")
    assert not cu.errors,cu.errors

def exercise(p,root):
    appearance(p,"Dark" if mode=="dark" else "Light")
    bot=api(p,"state",since=0)["bots"][0]["id"]
    api(p,"update-bot",id=bot,model=h.MODEL,name="Lead")
    p.wait_for_timeout(900)
    send(p,prompt)
    chat=p.locator("[data-bt-message-role=response]")
    if mode=="fixture": return original(p,chat)
    table=chat.locator("table").first
    expect(table.locator("tbody tr")).to_have_count(4,timeout=18000)
    if not live: expect(p.get_by_text(end,exact=True)).to_be_visible(timeout=8000)
    p.wait_for_timeout(700)
    table.scroll_into_view_if_needed()
    h.shot(p,"before" if baseline else "table")
    measure(p,table)
    if baseline:
        assert table.locator("button").count()==0 and not button(p,"Copy rows").count()
        print("BEFORE plain DS-Bot table, no column buttons or copy rows")
        return
    if mode=="zh": return chinese(p,chat)
    card=chat.locator(".hv-table-card").first
    qty=button(card,"Sort by Qty")
    rows=card.locator("tbody tr")
    expand=button(card,"Expand table")
    dialog=p.get_by_role("dialog",name="Table",exact=True)
    expect(button(card,"Download CSV")).to_have_count(0)
    link=card.locator("thead a")
    expect(link).to_have_attribute("href","https://example.test/ref")
    assert not link.locator("xpath=ancestor::button").count()
    expect(card.locator("thead strong")).to_have_text("Observation")
    for direction,label in [("ascending","South"),("descending","East"),(None,"North"),("ascending","South"),("descending","East")]:
        click(p,qty)
        expect(rows.first).to_contain_text(label)
        expect(rows.last).to_contain_text("West")
        assert card.locator("th").nth(1).get_attribute("aria-sort")==direction
    assert qty.evaluate("""b=>{
        const r=document.createRange()
        r.selectNodeContents(b.firstChild)
        return r.getClientRects().length===1
    }"""),"Qty wrapped across multiple lines"
    print("PASS short numeric header on one line with active sort")
    north=rows.nth(1)
    expect(north.locator("code")).to_have_text("oak")
    expect(north.locator("a")).to_have_attribute("href","https://example.test/n")
    assert set(north.locator("a").get_attribute("rel").split())=={"noreferrer","noopener"}
    print("PASS asc, desc, reset, asc, desc, blank last, linked headers and code remain attached")
    click(p,button(card,"Copy rows"))
    expect(button(card,"Copied")).to_be_visible()
    copied=read()
    assert copied=="Station\tQty\tObservation\nEast\t12\t秋, rain\nNorth\t2\toak\nSouth\t-4\t'=2+3\nWest\t\t"+long,copied
    h.shot(p,"copied")
    print("PASS actual private X clipboard TSV in displayed order")
    click(p,expand)
    close=button(dialog,"Close table")
    expect(close).to_be_focused()
    measure(p,dialog.locator("table"))
    if live:
        resume.set()
        expect(dialog.locator("tbody tr")).to_have_count(5,timeout=12000)
        expect(dialog.locator("tbody tr").first).to_contain_text("New station")
        expect(button(dialog,"Copy rows")).to_be_visible()
        expect(p.get_by_text(end,exact=True)).to_be_visible(timeout=11000)
        p.wait_for_timeout(1700)
        expect(dialog.locator("tbody tr").first).to_contain_text("New station")
        expect(card.locator("tbody tr").first).to_contain_text("New station")
        print("PASS incoming row in open sorted dialog, first of five after stream settled")
    h.shot(p,"expanded")
    if mode=="light":
        save(p,root,dialog,True)
        save(p,root,dialog,False)
    p.keyboard.press("Escape")
    expect(dialog).to_have_count(0)
    print("focus after Escape",p.evaluate("document.activeElement.outerHTML.slice(0,110)"))
    expect(expand).to_be_focused()
    print("PASS Escape returns focus to native expand control")
    expect(chat.locator("table").nth(1)).to_have_attribute("dir","rtl")
    expect(chat.locator("pre code").first).to_contain_text("print")
    expect(chat.locator(".katex").first).to_be_visible()
    if mode=="dark":
        p.set_viewport_size({"width":620,"height":720})
        p.wait_for_timeout(650)
        table.scroll_into_view_if_needed()
        measure(p,table)
        h.shot(p,"narrow")
        expand.click()
        expect(close).to_be_focused()
        measure(p,dialog.locator("table"))
        h.shot(p,"narrow-expanded")
        p.mouse.click(4,120)
        expect(dialog).to_have_count(0)
        p.wait_for_timeout(350)
        print("focus after backdrop",p.evaluate("document.activeElement.outerHTML.slice(0,110)"))
        expect(expand).to_be_focused()
        print("PASS narrow dark backdrop dismissal restores focus")
    chat.locator("table").nth(1).scroll_into_view_if_needed()
    h.shot(p,"rtl")
    print("PASS second table RTL, code fence and math")
    assert not cu.errors,cu.errors

def again(p,root):
    table=p.locator("[data-bt-message-role=response] table").first
    expect(table.locator("tbody tr").first).to_contain_text("item-01" if mode=="fixture" else "North",timeout=14000)
    expect(p.get_by_text(end,exact=True)).to_have_count(1)
    assert not table.locator("th[aria-sort]").count()
    if not baseline: expect(p.locator(".hv-table-card")).to_have_count(2)
    assert not cu.errors,cu.errors
    if mode=="zh":
        expect(button(p,"展开表格")).to_have_count(2)
        print("PASS Chinese labels persist after restart")
    if mode=="light": h.shot(p,"reopened")
    print("PASS restart restored original order, two tables and one result")

def previous(p,root):
    tables=p.locator("[data-bt-message-role=response] table")
    expect(tables).to_have_count(2,timeout=17000)
    expect(tables.first.locator("tbody tr").first).to_contain_text("North")
    expect(tables.first.locator("tbody tr")).to_have_count(4)
    expect(p.get_by_text(end,exact=True)).to_have_count(1)
    expect(p.locator(".hv-table-card")).to_have_count(0)
    h.shot(p,"rollback")
    assert not cu.errors,cu.errors
    print("PASS #134 reopens same profile with both plain tables and original order")

def rollback(pw,home,run,**kwargs):
    desktop(pw,home,run,**kwargs)
    if h.OUT.joinpath("reopened.png").is_file():
        current=h.APP
        assert old!=current and home.name.startswith("hive-agent-")
        h.APP=old
        try:
            desktop(pw,home,lambda p:checked(previous)(p,home/"workspace/Hive Desk"),**kwargs)
        finally:
            h.APP=current

if mode=="light" and len(sys.argv)>4:
    old=Path(sys.argv[4]).resolve(strict=True)
    desktop=h.desktop
    h.desktop=rollback

cu.Model=Model
cu.exercise=checked(exercise)
cu.restart=checked(again)
try: cu.main()
finally: resume.set()
