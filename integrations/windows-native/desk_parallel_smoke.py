"""Two concurrent DSH chats, offline Linux guests and a scripted vision provider."""
import json
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
from guard import verify
from playwright.sync_api import expect
from team_smoke import Team,execute,api


class Parallel(Team):
    def prepare(self,home,env):
        self.root=home/'.hivebot-desks'
        self.turns={'alpha':0,'bravo':0}
        self.done={}
        super().prepare(home,env)

    def reply(self,req):
        if not req.get('tools'):return
        messages=json.dumps(req['messages'])
        targets=[tag for tag in self.turns if 'Parallel desk '+tag in messages]
        if not targets:return
        assert len(targets)==1
        tag=targets[0]
        assert 'hive_desktop' in {t['function']['name'] for t in req['tools']}
        step=self.turns[tag]
        print('MODEL',tag,step,flush=True)
        if step==0:
            self.turns[tag]=1
            return 'hive_desktop',dict(op='frame')
        if step==1 and 'image_url' in messages:
            self.turns[tag]=2
            return 'hive_desktop',dict(op='text',text='Reviewed '+tag)
        self.done[tag]='Input delivered' in messages

    def exercise(self,p,cdp,output):
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)[:100]))
        lead=api(p,'state',since=0)['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        buddy=api(p,'create-bot',name='Buddy',role='Reader',model='litellm/ui-replay',greet=False)['id']
        btn=p.locator('.hv-computer')
        btn.click()
        p.get_by_label('Let Bots use the computer',exact=True).first.click()
        expect(btn).to_contain_text('Ready',timeout=18000)
        p.keyboard.press('Escape')
        p.wait_for_timeout(500)

        def tab(name):p.locator(f'.hv-tabs[data-placement=sidebar] [data-hive-pane="{name}"]').click()
        tab('local')
        entry=p.locator('.dsb-composer textarea')
        def start(name,tag):
            if name!='Chief':
                p.get_by_role('button',name='Choose a Bot',exact=True).click()
                p.get_by_role('option',name=name,exact=True).click()
                expect(entry).to_have_attribute('placeholder','Message '+name)
            p.locator('[data-hive-open=computer]').click()
            p.locator('.hv-seat-entry button').click()
            seat=p.locator('.hv-seat')
            seat.get_by_role('button',name='Start desktop').click()
            expect(seat.locator('.hv-seat-view')).to_be_visible(timeout=28000)
            p.keyboard.press('Escape')
            expect(seat).to_have_count(0)
            entry.fill('Parallel desk '+tag)
            entry.press('Enter')
            expect(p.get_by_role('button',name=name+' · Private · Screenshot')).to_be_visible(timeout=18000)

        start('Chief','alpha')
        start('Buddy','bravo')
        tab('chats')
        queue=p.locator('[data-desk-review]')
        expect(queue).to_have_count(2)
        expect(entry).to_have_attribute('placeholder','Message Buddy')
        p.wait_for_timeout(450)
        p.screenshot(path=output/'parallel-requests.png')
        print('PASS two simultaneous DSH requests in Chats for separate offline desktops',flush=True)
        def seat(bot,op,**extra):
            return api(p,'hive-seat',botId=bot,op=op,**extra)
        left=seat(lead,'status')
        right=seat(buddy,'status')
        assert left['seat']!=right['seat']
        assert seat(lead,'answer',seat=left['seat'],requestId=right['waiting']['id'],approve=True)=={'error':'expired'}

        def review(name,kind):
            p.get_by_role('button',name=name+' · Private · '+kind).click()
            sheet=p.locator('.hv-review-sheet')
            expect(sheet.locator('img')).to_be_visible()
            return sheet
        def accept(sheet):
            sheet.get_by_role('button',name='Allow once').click()
            expect(sheet).to_have_count(0)
        review('Buddy','Screenshot')
        p.keyboard.press('Escape')
        expect(queue).to_have_count(2)
        assert self.turns=={'alpha':1,'bravo':1}
        assert seat(buddy,'status')['waiting']==right['waiting']
        print('PASS crossed approval refused, local review and Escape sent no image',flush=True)
        for name in ('Buddy','Chief'):accept(review(name,'Screenshot'))
        expect(p.locator('.hv-desk-inbox').get_by_text('Private · Input',exact=True)).to_have_count(2,timeout=18000)
        assert self.turns=={'alpha':2,'bravo':2}
        sheet=review('Buddy','Input')
        expect(sheet).to_contain_text('Reviewed bravo')
        expect(sheet).not_to_contain_text('Reviewed alpha')
        p.wait_for_timeout(450)
        p.screenshot(path=output/'parallel-review.png')
        before=seat(lead,'status')['waiting']['id']
        assert seat(lead,'take',seat=left['seat'])['held']
        expect(queue).to_have_count(1)
        assert seat(lead,'answer',seat=left['seat'],requestId=before,approve=True)=={'error':'expired'}
        accept(sheet)
        for _ in range(180):
            if len(self.done)==2:break
            p.wait_for_timeout(100)
        assert self.done=={'alpha':False,'bravo':True},self.done
        expect(entry).to_have_attribute('placeholder','Message Buddy')
        expect(queue).to_have_count(0)
        print('PASS takeover cancelled only Chief, approved Buddy input arrived without a conversation switch',flush=True)
        for bot,state in [(lead,left),(buddy,right)]:
            assert seat(bot,'take',seat=state['seat'])['held']
            assert seat(bot,'click',seat=state['seat'],x=40,y=65)['ok']
        p.wait_for_timeout(650)
        assert sorted(x.read_text() for x in self.root.rglob('notes.txt'))==['','Reviewed bravo']
        for bot,state in [(lead,left),(buddy,right)]:
            seat(bot,'stop',seat=state['seat'])
        assert seat(lead,'inbox')==dict(running=0,requests=[])
        assert not errors,errors
        print('PASS saved both guest files, only Buddy changed, no remaining approvals or desktops',flush=True)

if __name__=='__main__':
    verify()
    execute(Parallel())
