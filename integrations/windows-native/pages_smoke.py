"""Isolated pages, conflict, link revoke and meeting replay."""
from pathlib import Path
import sys
import urllib.request
from urllib.error import HTTPError
from playwright.sync_api import expect
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, execute, api

class Pages(Team):
    created=False
    def reply(self,req):
        import json
        if not self.created and req.get('tools') and 'Save review' in json.dumps(req['messages']):
            assert 'save_page' in [t['function']['name'] for t in req['tools']]
            self.created=True
            return 'save_page',dict(title='From Chief',source='Please review the desktop build.')

    def exercise(self,p,cdp,output):
        p.on('pageerror',lambda e:print('UI error',str(e)[:120]))
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        def start(name):
            p.locator('.hv-library').get_by_text(name,exact=True).click()
        start('Pages')
        dlg=p.locator('.hv-paper')
        def button(text):dlg.get_by_role('button',name=text,exact=True).click(timeout=6000)
        def save(n):
            button('Save')
            expect(dlg).to_contain_text(f'v{n} / {n}')
        def fill(label,value):dlg.get_by_label(label,exact=True).fill(value,timeout=4500)
        button('New page')
        fill('Title','Windows checklist')
        fill('Document text','Verify the native driver')
        save(1)
        row,=api(p,'reply-pages',op='list')
        fill('Document text','Test update')
        save(2)
        stale=p.evaluate("""async payload=>(await fetch('/api/bot',{method:'POST',headers:{'content-type':'application/json'},
          body:JSON.stringify({endpoint:'reply-pages',payload})})).json()""",
          dict(op='edit',expected=1,pageId=row['id'],title='Conflicting edit',text='Old draft'))
        assert not stale['ok']
        button('←')
        expect(dlg.get_by_label('Document text')).to_have_value('Verify the native driver')
        button('Restore as new version')
        expect(dlg).to_contain_text('v3 / 3')
        p.screenshot(path=output/'page.png')
        button('Share locally')
        button('Confirm')
        link=dlg.get_by_label('Read-only link').input_value(timeout=5000)
        assert link.startswith('http://127.0.0.1:')
        fetch=urllib.request.build_opener(urllib.request.ProxyHandler({})).open
        with fetch(link,timeout=3) as resp:
            assert b'Verify the native driver' in resp.read()
        button('Revoke link')
        expect(dlg.get_by_label('Read-only link')).to_have_count(0)
        try:fetch(link,timeout=3)
        except HTTPError as error:assert error.code==404
        else:raise AssertionError('Link still live')
        print('PASS native page revisions, conflict, restore, read-only link and revoke',flush=True)
        button('Back')
        expect(dlg).to_contain_text('Windows checklist')
        p.keyboard.press('Escape')
        expect(dlg).to_have_count(0)
        start('Meetings')
        button('New meeting')
        fill('Title','Windows review')
        fill('Local time','2027-01-05T11:30')
        save(1)
        fill('Document text','Review the checklist.\nDecision: ship after testing.\nAction: check the Windows installer.')
        save(2)
        button('Summarize locally')
        expect(dlg.locator('.hv-minutes')).to_contain_text('Action: check the Windows installer.')
        expect(dlg.locator('input[type=checkbox]')).not_to_be_checked()
        p.screenshot(path=output/'meeting.png')
        button('Back')
        expect(dlg.locator('time')).to_have_text('2027-01-05 11:30')
        dlg.locator('time').click()
        button('Delete')
        button('Confirm')
        expect(dlg).to_contain_text('No meetings')
        assert len(api(p,'reply-pages',op='list'))==1
        print('PASS meeting calendar, transcript text, local summary, consent off and deletion',flush=True)
        p.keyboard.press('Escape')
        expect(dlg).to_have_count(0)
        lead=api(p,'state',since=0)['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(900)
        entry=p.locator('.dsb-composer textarea')
        entry.fill('Save review')
        entry.press('Enter')
        for _ in range(80):
            rows=api(p,'reply-pages',op='list')
            if len(rows)==2:break
            p.wait_for_timeout(180)
        assert self.created and len(rows)==2
        assert rows[0]['botId']==lead
        start('Pages')
        dlg.get_by_text('From Chief',exact=True).click()
        expect(dlg).to_contain_text('Chat members')
        fill('Document text','Revised by the reviewer')
        save(2)
        assert api(p,'reply-pages',op='get',pageId=rows[0]['id'])['text']=='Revised by the reviewer'
        print('PASS DSH save_page, chat binding and human revision',flush=True)

if __name__=='__main__':execute(Pages())
