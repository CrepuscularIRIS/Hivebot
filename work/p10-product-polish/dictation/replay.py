"""Installed desktop. Temporary HOME, no listening microphone or credentials."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'inbox'))
from inbox import api, checked, click, cu, expect, h


def setting(p,before):
    h.prefs(p,'Models')
    switch=p.get_by_role('switch',name='Hold to dictate',exact=True)
    switch.evaluate("(e)=>e.scrollIntoView({block:'center',behavior:'instant'})")
    expect(switch).to_have_attribute('aria-checked',before)
    click(p,switch)
    expect(switch).to_have_attribute('aria-checked','true' if before=='false' else 'false')
    h.shot(p,'settings' if before=='false' else 'off')
    h.close(p)


def first(p,root):
    lead=api(p,'state',since=0)['bots'][0]['id']
    api(p,'update-bot',id=lead,name='Lead',model=h.MODEL)
    expect(p.get_by_role('button',name='Dictate',exact=True)).to_be_visible()
    field=p.locator('.dsb-composer textarea')
    field.fill('Keep my draft')
    setting(p,'false')
    mic=p.get_by_role('button',name='Hold to dictate',exact=True)
    expect(mic).to_be_visible()
    # Refuse device access even if a speech remote unexpectedly becomes available.
    p.evaluate("""() => { window.micRequests=0
        if(navigator.mediaDevices)Object.defineProperty(navigator.mediaDevices,'getUserMedia',{
          value:async()=>{window.micRequests++; throw new DOMException('Unavailable','NotAllowedError')}
        })
    }""")
    click(p,mic)
    expect(p.get_by_text('Hold the mic, then release to add to your draft.',exact=True).first).to_be_visible()
    h.shot(p,'tap')
    print('PASS short tap gives hold hint')
    mic.hover()
    p.mouse.down()
    p.wait_for_timeout(1800)
    p.mouse.up()
    expect(p.get_by_text('Voice input needs its speech model',exact=True).first).to_be_visible()
    assert p.evaluate('window.micRequests')==0
    expect(field).to_have_value('Keep my draft')
    h.shot(p,'unavailable')
    print('PASS no recognizer, no device requests, draft retained, setup hint visible')


def again(p,root):
    expect(p.get_by_role('button',name='Hold to dictate',exact=True)).to_be_visible()
    setting(p,'true')
    expect(p.get_by_role('button',name='Dictate',exact=True)).to_be_visible()
    print('PASS restart preserved preference, turning off restored native mic')


cu.exercise=checked(first)
cu.restart=checked(again)
cu.main()
