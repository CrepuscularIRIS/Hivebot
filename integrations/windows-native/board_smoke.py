"""Exercise the native board on the isolated Electron and original group store."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, api, execute
from playwright.sync_api import expect

class Board(Team):
    def reply(self,req):
        return None
    def exercise(self,p,cdp,output):
        p.on('pageerror',lambda e:print('UI error',str(e)[:100]))
        lead=api(p,'state',since=0)['mainBotId']
        other=api(p,'create-bot',name='Tester',role='Task board',model='litellm/ui-replay')['id']
        room=api(p,'create-room',members=[lead,other],name='Release',admin=lead,greet=False)['id']
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
        p.get_by_text('Open board',exact=True).first.click()
        board=p.locator('.hv-ticket-body')
        board.get_by_text('New task',exact=True).click()
        board.get_by_label('Title',exact=True).fill('Verify the Windows build')
        board.get_by_label('Description',exact=True).fill('Open the installer and check the CU catalog.')
        expect(board.locator('input[type=checkbox]')).not_to_be_checked()
        board.get_by_text('Create',exact=True).click()
        card=board.locator('.hv-ticket-card')
        expect(card).to_contain_text('Verify the Windows build')
        def current():
            group=next(r for r in api(p,'state',since=0)['rooms'] if r['id']==room)
            task,=group['tasks'].values()
            return task
        first=current()
        assert first['botId']==lead
        card.drag_to(board.locator('[data-lane=doing]'))
        expect(board.locator('[data-lane=doing] .hv-ticket-card')).to_have_count(1)
        assert current().get('boardPending') is None
        stale=p.evaluate("""async before=>(await fetch('/api/bot',{method:'POST',headers:{'content-type':'application/json'},
          body:JSON.stringify({endpoint:'ticket-edit',payload:before})})).json()""",
          dict(roomId=room,before=first,op='tickets/move',input=dict(id=first['id'],status='closed')))
        assert not stale['ok'] and current()['status']=='active'
        print('PASS board create, assignment, drag and stale write rejection',flush=True)
        card.locator('button').click()
        board.get_by_label('Comment',exact=True).fill('Verified the driver.')
        # A comment typed first must survive other actions in the editor.
        expect(board.get_by_label('Title',exact=True)).to_have_attribute('readonly','')
        expect(board.get_by_label('Owner',exact=True)).to_be_disabled()
        board.get_by_text('Comment',exact=True).click()
        expect(board).to_contain_text('Verified the driver.')
        board.get_by_text('Back',exact=True).click()
        p.screenshot(path=output/'board.png')
        board.get_by_text('Open chat',exact=True).click()
        expect(board).to_have_count(0)
        expect(p.locator('.dsb-composer textarea')).to_have_attribute('placeholder','Message Release')
        assert current()['notes'][-1]['text']=='Verified the driver.'
        print('PASS comments persisted and navigation returned to the correct group',flush=True)

if __name__=='__main__':execute(Board())
