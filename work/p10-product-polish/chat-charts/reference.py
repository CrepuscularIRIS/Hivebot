"""Compare the pinned chart document and desktop wrapper under identical geometry."""
from pathlib import Path
import hashlib
import json
import sys
import subprocess
from playwright.sync_api import sync_playwright,expect

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'quiet-replay'))
from guard import verify
verify()
assets,chrome,out=(Path(x).resolve() for x in sys.argv[1:])
out.mkdir()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=str(chrome),headless=True,chromium_sandbox=True)
    p=browser.new_page(viewport={"width":552,"height":292})
    def route(r):
        if r.request.url=="http://127.0.0.1/":
            r.fulfill(content_type="text/html",body='<style>*{margin:0;border:0}</style><iframe sandbox="allow-scripts" width="552" height="292" src="/viewer"></iframe>')
        elif r.request.url=="http://127.0.0.1/viewer":
            r.fulfill(content_type="text/html",body=(assets/"html-viewer.html").read_text())
        else:r.abort()
    p.route("**/*",route)
    # Compare original and adapted HTML, built from the same pinned plot runtime.
    for i in range(20):
        name,*documents=json.loads(subprocess.check_output(["node","--input-type=module","-e","""
import {readFileSync} from 'node:fs'
import {createRequire} from 'node:module'
import {plotDocument} from './integrations/rakazo/chat-plot.mjs'
const dir=process.argv[1],i=Number(process.argv[2])
const api=createRequire(import.meta.url)(dir+'/compiler.cjs')
const src=readFileSync(dir+'/chart.js','utf8')
const {name,spec}=api.searchChartCatalog()[i]
const payload={spec},theme=i%2?'dark':'light'
console.log(JSON.stringify([name,api.chartViewerDocument(src,payload,theme),
    plotDocument(api,src,JSON.stringify(payload),theme)]))
""",str(assets),str(i)]))
        pictures=[]
        for html in documents:
            p.goto("http://127.0.0.1/")
            p.mouse.move(0,0)
            p.evaluate("html=>document.querySelector('iframe').contentWindow.postMessage(html,'*')",html)
            frame=p.frame_locator("iframe").frame_locator("#preview")
            expect(frame.locator("#plot svg").first).to_be_visible()
            expect(frame.locator("#plot svg :is(path,rect,circle,line,text)").first).to_be_attached()
            expect(frame.locator("[role=alert]")).to_have_count(0)
            pictures.append(p.screenshot())
        assert pictures[0]==pictures[1],name
        if i in (0,2):
            (out/("reference-"+str(i)+".png")).write_bytes(pictures[0])
        print("PASS identical",name,hashlib.sha256(pictures[0]).hexdigest()[:12])
    browser.close()
