"""Offline component check. Desktop confirmations are recorded separately."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from playwright.sync_api import expect, sync_playwright

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'integrations/rakazo'))
from build import change
from dictation_patch import apply

source=Path(sys.argv[1]).resolve()
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()=='e818174f1d48b06150989ee21239c2ed5bf05e66'
client=source/'ds-bot/src/client'
with TemporaryDirectory(prefix='hive-hold-') as temp:
    base=Path(temp)
    for file in ['composer.js','services-settings.js','styles.js','speech.js']:
        shutil.copy(client/file,base/file)
    apply(base,change)
    doc=(base/'composer.js').read_text()
    code=doc[doc.index('export const speechApi'):doc.index('// Character marks for the "@" menu rows')]
    (base/'widget.jsx').write_text("""
import {createElement as h,Fragment,useRef,useState,useLayoutEffect,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {readHold,writeHold,followHold,trackHold} from './hold-dictation.mjs'
import {speechCatalog,transcribeWave} from './speech.js'
const t=s=>s,language=()=>'en',sendsOnEnter=()=>true,syncHostAncestors=()=>{}
const MicIcon=()=>'Mic',CheckIcon=()=>'Done',CloseIcon=()=>'Cancel',WaveIcon=()=>'Voice'
const report=window.report={opens:0,finished:0,cancel:0,calls:0,inserts:[],notices:[]}
let paused='',resume
window.pauseAt=stage=>{paused=stage}
window.proceed=()=>{paused='';resume()}
const wait=async stage=>{if(paused===stage)await new Promise(resolve=>{resume=resolve})}
async function openCapture(){
  report.opens++
  await wait('permission')
  return {cancel(){report.cancel++},finish(){report.finished++;return Promise.resolve(new Uint8Array([0,1,2]))}}
}
const actions={hasPluginMic:()=>false,notice:s=>report.notices.push(s),speech:()=>({
  async catalog(){
    await wait('catalog')
    return {ok:true,value:{providers:[{id:'test'}],selection:{providerId:'test'},maxAudioBytes:640000}}},
  async transcribe(request,signal){
    if(request.providerId!=='test'||request.audioBase64!=='AAEC')throw Error('unexpected input')
    report.calls++
    await wait('response')
    return {ok:true,value:{text:'world'}}}
})}
const inputActions={captureInsertion:()=>({start:0,end:5}),insertText:(text,at)=>{
  const box=document.querySelector('textarea')
  report.inserts.push([text,at])
  if(at===null)box.value+=text
}}
"""+code+"""
const root=createRoot(document.getElementById('mount'))
writeHold(true)
window.visit=id=>root.render(h(ComposerVoice,{sessionId:id,inputActions,actions,
  voiceChat:false,useUi:sel=>sel({}),useRoster:sel=>sel({prefs:{}})}))
window.visit('one')
""")
    subprocess.run([os.environ.get('ESBUILD','esbuild'),'widget.jsx','--bundle','--outfile=bundle.js'],check=True,cwd=base)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='chrome',chromium_sandbox=True)
        p=browser.new_page(permissions=[])
        errors=[]
        p.on('pageerror',lambda e:errors.append(e))
        p.route('**/*',lambda r:r.fulfill(content_type='text/html',body="""
        <main data-bt-composer style="margin:180px"><textarea>hello</textarea><div id="mount"></div></main>"""))
        p.goto('http://127.0.0.1:39123/')
        p.add_script_tag(path=str(base/'bundle.js'))
        mic=p.locator('.bt-mic')
        def press():
            expect(mic).to_be_enabled()
            mic.hover()
            p.mouse.down()
        def report():
            return p.evaluate('window.report')
        press()
        p.mouse.up()
        expect(mic).to_be_enabled()
        assert not report()['calls']
        press()
        expect(p.locator('.bt-rec-bar')).to_be_visible()
        p.wait_for_timeout(400)
        p.mouse.up()
        expect(p.locator('textarea')).to_have_value('hello world')
        assert report()['inserts']==[[' world',None]]
        print('PASS hold and release preserves selected draft, one recognition call')
        press()
        expect(p.locator('.bt-rec-bar')).to_be_visible()
        p.mouse.move(190,85,steps=5)
        p.mouse.up()
        expect(p.locator('.hv-dictation-hint')).to_have_text('Locked')
        assert report()['calls']==1
        p.keyboard.press('Escape')
        expect(mic).to_be_enabled()
        mic.press('Enter')
        expect(p.locator('.hv-dictation-hint')).to_have_text('Locked')
        p.locator('.bt-rec-done').click()
        expect(p.locator('textarea')).to_have_value('hello world world')
        print('PASS lock does not submit, Escape cancels, keyboard can start hands-free and finish')
        for step in ['catalog','permission','response']:
            p.evaluate('s=>pauseAt(s)',step)
            n=report()['calls']
            press()
            p.wait_for_timeout(410)
            p.mouse.up()
            if step=='response':
                p.wait_for_function('report.calls===3')
                p.evaluate("visit('two')")
                p.wait_for_timeout(100)
            p.evaluate('proceed()')
            p.wait_for_timeout(120)
            expect(mic).to_be_enabled()
            assert report()['calls']==n+int(step=='response')
            assert len(report()['inserts'])==2
            print('PASS no late draft at',step)
        assert not errors,errors
        browser.close()
