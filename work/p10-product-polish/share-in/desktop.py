"""Use a temporary Electron and private loopback model. Start through quiet-replay."""
import io
import json
import os
from pathlib import Path
import sys

from playwright.sync_api import expect

root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'quiet-replay'),str(root/'grok-ui')]
from guard import verify
verify()
import replay as h

# Distinguish the user turn from DS-Bot's background title requests.
post=h.Replay.do_POST
turns=[]
def observe(self):
    raw=self.rfile.read(int(self.headers['Content-Length']))
    body=json.loads(raw)
    if body.get('tools'):
        turns.append(json.dumps(body.get('messages'),ensure_ascii=False))
    self.rfile=io.BytesIO(raw)
    post(self)

h.Replay.do_POST=observe
original=h.desktop
nested=(os.environ['INNER'],os.environ['INNER_AUTH'])
message='Release notes\n\nhttps://example.test/read'
packet=json.dumps({'format':'hivebot-text-1','text':message}).encode()
if len(sys.argv)>3:
    packet=Path(sys.argv[3]).read_bytes()
    message=json.loads(packet)['text']


def desktop(pw,home,run):
    def safe(p):
        p.set_default_timeout(11000)
        try: run(p)
        except Exception:
            print('Failure view',p.locator('body').inner_text()[-380:])
            h.shot(p,'failure')
            raise
    return original(pw,home,safe,nested=nested)


def api(p,endpoint,**payload):
    result=p.evaluate("""async data => (await fetch('/api/bot',{method:'POST',
      headers:{'content-type':'application/json'},body:JSON.stringify(data)})).json()""",dict(endpoint=endpoint,payload=payload))
    assert result['ok'],endpoint
    return result.get('value')


def open_picker(p):
    p.get_by_role('button',name='New…',exact=True).first.click()
    p.get_by_text('Share to a chat',exact=True).click()
    d=p.locator('.hv-share')
    expect(d).to_be_visible()
    return d


def row(p,name):
    p.locator('.bt-row-title').filter(has_text=name).first.click()
    p.wait_for_timeout(450)


def exercise(p):
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    lead=api(p,'state',since=0)['bots'][0]['id']
    api(p,'update-bot',id=lead,model=h.MODEL,name='Lead')
    p.wait_for_timeout(1200)
    for name in ('Robin','Finch'):
        api(p,'create-bot',name=name,role='Design',instructions='Brief replies.',model=h.MODEL)
        p.wait_for_timeout(1200)
    bots=api(p,'state',since=0)['bots']
    api(p,'create-room',name='Release Lab',members=[b['id'] for b in bots],admin=lead,greet=False)
    h.choose(p)
    row(p,'Finch')
    entry=p.locator('.dsb-composer textarea')
    entry.fill('Keep this note')
    row(p,'Robin')
    entry.fill('Unrelated note')
    p.wait_for_timeout(900)
    before=h.Replay.calls
    prior_turns=len(turns)
    d=open_picker(p)
    dt=p.evaluate_handle("() => { const d=new DataTransfer();d.setData('text/plain','Cancel me');return d }")
    d.locator('.hv-share-body').dispatch_event('drop',{'dataTransfer':dt})
    expect(d.get_by_label('Share preview')).to_have_value('Cancel me')
    d.get_by_label('Share preview').evaluate('''el=>{
      const dt=new DataTransfer()
      dt.items.add(new File(['fixture'],'cancel.txt',{type:'text/plain'}))
      el.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}))
    }''')
    expect(d.locator('.hv-share-file')).to_contain_text('cancel.txt')
    p.keyboard.press('Escape')
    expect(d).to_have_count(0)
    expect(entry).to_have_value('Unrelated note')
    print('PASS synthetic drop and paste, cancelled share kept the current draft')
    d=open_picker(p)
    upload=d.locator('input[type=file]')
    upload.set_input_files(dict(name='wrong.hiveshare',mimeType='application/json',buffer=b'{"format":"hivebot-text-1","text":"no","target":"Robin"}'))
    expect(d.get_by_role('alert')).to_be_visible()
    expect(d.get_by_label('Share preview')).to_have_value('')
    expect(d.locator('.hv-share-target').first).to_be_disabled()
    print('PASS rejected a packet containing a destination')
    upload.set_input_files([dict(name='Hivebot.hiveshare',mimeType='application/octet-stream',buffer=packet),
                            dict(name='plan.md',mimeType='text/markdown',buffer=b'Alpha'),
                            dict(name='remove.txt',mimeType='text/plain',buffer=b'Omit')])
    expect(d.get_by_label('Share preview')).to_have_value(message)
    d.get_by_label('Remove remove.txt').click()
    expect(d.locator('.hv-share-file')).to_have_count(1)
    h.shot(p,'picker')
    d.get_by_label('Find a Bot or group').fill('Fin')
    expect(d.locator('.hv-share-target')).to_have_count(1)
    d.locator('.hv-share-target').click()
    expect(d).to_have_count(0,timeout=8000)
    expect(entry).to_have_value('Keep this note\n\n'+message)
    expect(p.locator('.dsb-attach-rail')).to_contain_text('plan.md')
    h.shot(p,'draft')
    row(p,'Robin')
    expect(entry).to_have_value('Unrelated note')
    expect(p.locator('.dsb-attach-rail')).to_have_count(0)
    row(p,'Finch')
    expect(entry).to_have_value('Keep this note\n\n'+message)
    expect(p.locator('.dsb-attach-rail')).to_contain_text('plan.md')
    print('PASS named file and packet appended to Finch only, draft kept across navigation')
    d=open_picker(p)
    d.get_by_label('Share preview').fill('Please review this change')
    d.locator('.hv-share-target').filter(has_text='Release Lab').click()
    expect(d).to_have_count(0,timeout=8000)
    expect(entry).to_have_value('Please review this change')
    expect(p.locator('.dsb-attach-rail')).to_have_count(0)
    h.shot(p,'group')
    assert h.Replay.calls==before,(h.Replay.calls,before)
    print('PASS group draft, no automatic model calls')
    row(p,'Finch')
    expect(entry).to_have_value('Keep this note\n\n'+message)
    entry.press('Enter')
    expect(entry).to_have_value('',timeout=12000)
    expect(p.get_by_text(h.REPLIES[before],exact=False).first).to_be_visible(timeout=15000)
    p.wait_for_timeout(5800)
    assert len(turns)==prior_turns+1,(prior_turns,len(turns),before,h.Replay.calls)
    print("Tool-enabled turns before preview",prior_turns,"all requests before",before,"after",h.Replay.calls)
    assert all(t in turns[-1] for t in ('Keep this note','Release notes','plan.md'))
    assert all(t not in turns[-1] for t in ('Unrelated note','remove.txt','Cancel me','Please review this change'))
    h.shot(p,'sent')
    assert not errors,errors
    print('PASS one tool-enabled user turn after explicit send, target content only')


def restart(p):
    row(p,'Release Lab')
    expect(p.locator('.dsb-composer textarea')).to_have_value('Please review this change')
    row(p,'Robin')
    expect(p.locator('.dsb-composer textarea')).to_have_value('Unrelated note')
    row(p,'Finch')
    expect(p.locator('.dsb-composer textarea')).to_have_value('')
    expect(p.locator('.hv-share')).to_have_count(0)
    print('PASS restart kept two unsent text drafts, no repeated share')


h.desktop=desktop
h.exercise=exercise
h.restart=restart
h.main()
