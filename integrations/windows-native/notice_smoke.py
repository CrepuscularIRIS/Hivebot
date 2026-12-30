"""Check notifications on a disposable DS Bot team. No access to the login desktop."""
import os
import re
from pathlib import Path
import sys
from threading import Event
sys.path.insert(0,str(Path(__file__).resolve().parent))
from team_smoke import Team,api,execute
from playwright.sync_api import expect


class Notifications(Team):
    def __init__(self):
        self.sent=set()
        self.resume=Event()

    def reply(self,req):
        if req.get('tools') and 'Review my' in str(req['messages']):
            assert self.resume.wait(15)
        if req.get('tools') and 'Review my muted' in str(req['messages']) and 'muted' not in self.sent:
            self.sent.add('muted')
            return 'ask_user',dict(question='Confirm muted request?',options=[dict(label='Yes'),dict(label='Later')])
        return super().reply(req)

    def exercise(self,p,cdp,output):
        s=api(p,'state',since=0)
        api(p,'update-bot',id=s['mainBotId'],model='litellm/ui-replay')
        for name in ('Tester','Other'):
            api(p,'create-bot',name=name,role='Local test',model='litellm/ui-replay',greet=False)
        p.context.new_cdp_session(p).send('Emulation.setFocusEmulationEnabled',{'enabled':True})
        p.emulate_media(reduced_motion='reduce')
        tester=p.locator('.bt-row').filter(has_text='Tester').first
        tester.click()
        entry=p.locator('.dsb-composer textarea')
        expect(entry).to_have_attribute('placeholder','Message Tester')
        sender=next(b['id'] for b in api(p,'state',since=0)['bots'] if b['name']=='Tester')
        def send(tag):
            self.resume.clear()
            try:
                entry.fill('Review my '+tag)
                entry.press('Enter')
                p.locator('.bt-row').filter(has_text='Other').first.click()
                expect(entry).to_have_attribute('placeholder','Message Other')
            finally:
                self.resume.set()
        send('draft')
        notice=p.locator('.hv-notice').filter(has_text='Tester').filter(has_text='Waiting for you')
        expect(notice).to_have_count(1,timeout=18000)
        expect(notice).not_to_contain_text('draft')
        assert notice.evaluate('e=>getComputedStyle(e).animationName')=='none'
        p.emulate_media(reduced_motion='no-preference')
        expect(notice).to_have_css('animation-name','hv-notice-in')
        p.emulate_media(reduced_motion='reduce')
        expect(notice).to_have_css('animation-name','none')
        p.screenshot(path=output/'notice.png')
        notice.get_by_role('button',name=re.compile('Waiting for you')).press('Enter')
        expect(entry).to_have_attribute('placeholder','Message Tester')
        expect(p.get_by_text('Send the draft to review?',exact=True).last).to_be_visible()
        expect(notice).to_have_count(0)
        print('PASS one private reminder, motion preference changes and keyboard jump to the correct chat',flush=True)
        api(p,'dismiss-question',sessionId=sender)
        p.wait_for_timeout(600)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.locator('[data-hive-ring]').check()
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=chats]').click()
        send('final')
        expect(p.locator('.hv-ring')).to_contain_text('Send the final',timeout=18000)
        p.locator('[data-call=decline]').click()
        expect(p.locator('.hv-ring')).to_have_count(0)
        expect(notice).to_have_count(0)
        print('PASS opted-in incoming question did not duplicate the in-app reminder',flush=True)
        api(p,'dismiss-question',sessionId=sender)
        p.wait_for_timeout(600)
        tester.click()
        expect(entry).to_have_attribute('placeholder','Message Tester')
        tester.click(button='right')
        p.get_by_text('Mute notifications',exact=True).first.click()
        send('muted')
        for _ in range(90):
            if any('Confirm muted request' in q['question'] for q in api(p,'state',since=0)['questions'].values()):
                break
            p.wait_for_timeout(180)
        else:
            raise AssertionError('No muted question')
        p.wait_for_timeout(550)
        expect(notice).to_have_count(0)
        expect(entry).to_have_attribute('placeholder','Message Other')
        expect(p.locator('.hv-ring')).to_have_count(0)
        print('PASS muted member question retained without opening a banner or changing chat',flush=True)

        skip=p.locator('.bt-tour-layer .bt-tour-skip')
        p.add_locator_handler(skip,lambda:skip.click(),times=1)
        p.locator('.bt-account').first.click()
        p.locator('.bt-menu').get_by_text('Settings',exact=True).click()
        p.locator('.bt-settings-nav').get_by_text('General',exact=True).click()
        section=p.locator('[data-item=notifications]')
        test=section.get_by_text('Test notification',exact=True)
        toggle=section.get_by_role('switch')
        toggle.click()
        expect(test).to_be_disabled()
        toggle.click()
        test.click()
        expect(section.get_by_role('status')).to_contain_text(
            re.compile('Requested|System unavailable'),timeout=6000)
        p.screenshot(path=output/'test-notice.png')
        print('PASS notification switch and test result:',section.get_by_role('status').inner_text(),flush=True)


if __name__=='__main__':
    if sys.platform=='win32':
        if os.getenv('GITHUB_ACTIONS')!='true' or os.getenv('HIVE_TEST_ENVIRONMENT')!='github-hosted':
            raise RuntimeError('Windows requires a dedicated hosted runner')
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
        from guard import verify
        verify()
    execute(Notifications())
