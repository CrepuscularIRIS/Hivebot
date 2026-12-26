"""Run the stock Page Kit viewer with a local records fixture in a separate browser."""
from pathlib import Path
import sys
import subprocess
from playwright.sync_api import sync_playwright, expect

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / 'quiet-replay'))
from guard import verify
verify()
assets, chrome, output = (Path(arg).resolve() for arg in sys.argv[1:])
output.mkdir()
# Reuse the exact page source. No Hivebot client, theme overlay or DB in this control.
document = subprocess.check_output(['node', '-e', """
const fs = require("node:fs"), dir=process.argv[1]
const api = require(dir+"/compiler.cjs")
const src = fs.readFileSync("integrations/rakazo/collection-view.jsx","utf8").replace("LIST_ID","fixture").replace("IS_ZH","false")
const {ok,code} = api.checkPageSource(src)
if(!ok)throw Error("failed validation")
process.stdout.write(api.pageViewerDocument({code,lists:true,theme:"light",lang:"en",
  runtime:fs.readFileSync(dir+"/runtime.js","utf8"),errorTitle:"Error"}))
""", str(assets)], text=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=str(chrome), headless=True, chromium_sandbox=True)
    p = browser.new_page(viewport={"width": 840, "height": 400})
    def route(r):
        if r.request.url == "http://127.0.0.1/":
            r.fulfill(content_type="text/html", body='<style>*{margin:0;border:0}</style><iframe sandbox="allow-scripts" width="840" height="400" src="/viewer"></iframe>')
        elif r.request.url == "http://127.0.0.1/viewer":
            r.fulfill(content_type="text/html", body=(assets / "html-viewer.html").read_text())
        else:
            r.abort()
    p.route("**/*", route)
    p.goto("http://127.0.0.1/")
    p.evaluate("""html=>{
      const frame=document.querySelector("iframe").contentWindow
      const fields=[{id:'title',type:'text',name:'Title',primary:true},
        {id:'status',type:'select',name:'Status',options:[{id:'open',label:'Open'},{id:'in_progress',label:'In progress'},{id:'done',label:'Done'}]},
        {id:'due',type:'date',name:'Date'},{id:'notes',type:'text',name:'Notes'}]
      const record={id:"entry",values:{title:"Prepare release",due:new Date().toLocaleDateString("en-CA"),notes:"Check screenshots"}}
      window.receipts=[]
      window.addEventListener('message',({data,source})=>{
        if(source!==frame||data.type!=='rakazo-page:list'||data.source!=='items')return
        if(data.change){
          receipts.push([!!data.gesture,data.change])
          Object.assign(record.values,data.change.values)
        }
        const result=data.change?{record}:{name:'Delivery',fields,records:[record],nextCursor:null,can:['create','update','delete']}
        frame.postMessage({type:'rakazo-page:list-answer',id:data.id,ok:true,result},'*')
      })
      frame.postMessage(html,'*')
    }""", document)
    box = p.frame_locator("iframe").frame_locator("#preview")
    expect(box.get_by_text("Prepare release", exact=True)).to_be_visible(timeout=9000)
    p.screenshot(path=output/"stock-table.png")
    box.get_by_text("Board",exact=True).click()
    done = box.locator(".rk-board-column").filter(has_text="Done")
    box.locator(".rk-board-card").drag_to(done.locator(".rk-board-head"))
    expect(done).to_contain_text("Prepare release")
    assert p.evaluate("window.receipts") == [[True, {"kind":"update","recordId":"entry","values":{"status":"done"}}]]
    p.screenshot(path=output/"stock-board.png")
    print("PASS stock viewer with same template, test host and data, table -> board -> one gesture-backed update status done")
    browser.close()
