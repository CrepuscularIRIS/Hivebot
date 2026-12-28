"""Only dual Xvfb: real UI / DS Bot tool / isolated guest, synthetic model requests."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
from guard import verify
from playwright.sync_api import expect
from team_smoke import Team,execute,api

class Desks(Team):
    def prepare(self,home,env):
        self.root=home/'.hivebot-desks'
        super().prepare(home,env)
    sent=0
    images=0

    def reply(self,req):
        if 'Use the isolated desktop' not in json.dumps(req.get('messages',[])) or not req.get('tools'):return
        assert 'hive_desktop' in {t['function']['name'] for t in req['tools']}
        self.images=int('image_url' in json.dumps(req['messages']))
        print('MODEL image',self.images,'step',self.sent,flush=True)
        if self.sent==0:
            self.sent+=1
            return 'hive_desktop',dict(op='frame')
        if self.sent==1 and self.images:
            self.sent+=1
            return 'hive_desktop',dict(op='text',text='From Chief')

    def exercise(self,p,cdp,output):
        p.on('pageerror',lambda e:print('UI error',str(e)[:100]))
        lead=api(p,'state',since=0)['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        btn=p.locator('.hv-computer')
        btn.click()
        p.get_by_label('Let Bots use the computer',exact=True).first.click()
        expect(btn).to_contain_text('Ready',timeout=18000)
        p.keyboard.press('Escape')
        p.wait_for_timeout(400)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.locator('[data-hive-open=computer]').click()
        p.locator('.hv-seat-entry button').click()
        seat=p.locator('.hv-seat')
        def click(label):seat.get_by_role('button',name=label,exact=True).click(timeout=9000)
        click('Start desktop')
        live=seat.locator('.hv-seat-view')
        expect(live).to_be_visible(timeout=28000)
        assert live.evaluate('i=>i.naturalWidth')==960
        p.screenshot(path=output/'desk-live.png')
        print('PASS isolated desktop launched from member with 960x600 frame',flush=True)
        click('Take over')
        seat.get_by_label('Desktop text').fill('Human input ')
        click('Type')
        expect(seat.get_by_label('Desktop text')).to_have_value('')
        p.wait_for_timeout(500)
        click('Hand back')
        p.keyboard.press('Escape')
        expect(seat).to_have_count(0)
        entry=p.locator('.dsb-composer textarea')
        entry.fill('Use the isolated desktop')
        entry.press('Enter')
        expect(p.locator('.hv-seat-entry')).to_contain_text('Review desktop request',timeout=18000)
        p.locator('.hv-seat-entry button').click()
        expect(seat).to_contain_text('Send a screenshot')
        p.wait_for_timeout(650)
        p.screenshot(path=output/'desk-ask.png')
        click('Allow once')
        expect(seat).to_contain_text('From Chief',timeout=15000)
        assert self.images
        click('Allow once')
        expect(seat.locator('.hv-seat-ask')).to_have_count(0)
        p.wait_for_timeout(900)
        p.screenshot(path=output/'desk-action.png')
        print('PASS separate frame and input approvals via DSH and synthetic vision model',flush=True)
        click('Take over')
        live.click(position={'x':live.bounding_box()['width']*40/960,'y':live.bounding_box()['height']*65/600})
        p.wait_for_timeout(500)
        p.screenshot(path=output/'desk-save.png')
        assert [x.read_text() for x in self.root.rglob('notes.txt')]==['Human input From Chief']
        print('PASS guest file readback confirms human and approved Bot input',flush=True)
        click('Stop desktop')
        click('Stop now')
        expect(seat).to_contain_text('Start desktop')
        assert not api(p,'hive-seat',op='status',botId=lead)
        print('PASS stop removes isolated seat',flush=True)
        p.keyboard.press('Escape')
        p.wait_for_timeout(400)
        tester=api(p,'create-bot',name='Buddy',role='Reader',model='litellm/ui-replay',greet=False)['id']
        group=api(p,'create-room',members=[lead,tester],name='Shared',admin=lead,greet=False)['id']
        async_call="""async requests => Promise.all(requests.map(async payload=>{
          const r=await (await fetch('/api/bot',{method:'POST',headers:{'content-type':'application/json'},
             body:JSON.stringify({endpoint:'hive-seat',payload})})).json()
          if(!r.ok||r.value.error)throw Error(r.value?.error??'guest')
          return r.value
        }))"""
        def both(*requests):return p.evaluate(async_call,requests)
        ids=[lead,tester]
        def start(g):
            seats=both(*(dict(op='start',botId=i,groupId=g) for i in ids))
            assert seats[0]['seat']!=seats[1]['seat']
            return [dict(seat=s['seat'],botId=i) for s,i in zip(seats,ids)]
        def send(op,**kw):return both(*[dict(**r,op=op,**kw) for r in targets])
        def content():return sorted(x.read_text() for x in self.root.rglob('notes.txt'))
        targets=start(None)
        send('take')
        send('key',key='ctrl+a')
        both(*(dict(**r,op='text',text=name) for r,name in zip(targets,['alpha','bravo'])))
        for k in ['ctrl+a','ctrl+c','End','ctrl+v']:send('key',key=k)
        send('click',x=40,y=65)
        p.wait_for_timeout(550)
        assert content()==['alphaalpha','bravobravo'],content()
        import base64
        for i,row in enumerate(send('frame')):
            (output/f'guest-{i}.png').write_bytes(base64.b64decode(row['png']))
        print('PASS concurrent private desktops copied their own selections and saved two separate files',flush=True)
        send('stop')
        p.wait_for_timeout(800)
        targets=start(group)
        send('take')
        def one(i,op,**kw):return both(dict(**targets[i],op=op,**kw))[0]
        one(0,'text',text='Shared')
        one(0,'click',x=40,y=65)
        one(1,'text',text='Outdated')
        one(1,'click',x=40,y=65)
        p.wait_for_timeout(350)
        assert content()==['Shared','alphaalpha','bravobravo'],content()
        print('PASS stale notes save did not overwrite another member',flush=True)
        one(1,'click',x=125,y=65)
        one(1,'click',x=210,y=160)
        one(1,'key',key='End')
        one(1,'text',text=' plus Buddy')
        one(1,'click',x=40,y=65)
        p.wait_for_timeout(400)
        assert content()==['Shared plus Buddy','alphaalpha','bravobravo'],content()
        print('PASS shared working directory across two separate screens, original private files unchanged',flush=True)
        send('stop')
        p.wait_for_timeout(900)
        targets=start(None)
        send('take')
        send('click',x=210,y=160)
        send('key',key='End')
        send('text',text=' fresh')
        send('click',x=40,y=65)
        p.wait_for_timeout(450)
        assert content()==['Shared plus Buddy','alphaalpha fresh','bravobravo fresh'],content()
        print('PASS private homes retained independent work after stopping and reopening',flush=True)
        send('stop')
if __name__=='__main__':
    verify()
    execute(Desks())
