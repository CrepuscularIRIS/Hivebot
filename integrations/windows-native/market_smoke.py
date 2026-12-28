"""Exercise the offline marketplace in a disposable desktop. Never connect a server."""
from pathlib import Path
from threading import Event
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from team_smoke import Team, api, execute
from playwright.sync_api import expect


class Market(Team):
    prompt='Read the search-docs skill locally. Do not contact any server.'
    requested=False
    def __init__(self):
        self.received=Event()

    def reply(self,req):
        messages=req['messages']
        if req.get('tools') and self.prompt in str(messages):
            if messages[-1]['role']=='tool':
                if 'Read relevant results' in str(messages[-1]['content']):
                    self.received.set()
            elif not self.requested:
                self.requested=True
                return 'skill',dict(name='search-docs')

    def exercise(self,p,cdp,output):
        def state():
            return api(p,'state',since=0)
        def library():
            return {i['name']:i for i in state()['capabilities'] if i.get('hivePackage')}
        def assigned():
            return {b['id'] for b in state()['bots'] if
                    {'docs','search-docs'}.intersection(b.get('capabilities',[])+b.get('packs',[]))}
        def button(name):
            box.get_by_role('button',name=name,exact=True).click()
        def choose(mode,active):
            row=p.locator('.bt-bs-row').filter(has=p.get_by_text('search-docs',exact=True))
            control=row.get_by_role('button',name=mode,exact=True)
            control.click()
            expect(control).to_have_attribute('aria-pressed','true')
            for _ in range(60):
                if assigned()==active:return
                p.wait_for_timeout(150)
            raise AssertionError('Assignment not saved')
        def review():
            box.get_by_label('Choose a Bot').click()
            p.get_by_role('option',name='Tester',exact=True).click()
            box.get_by_role('button',name='Review access').click()
        def market():
            p.locator('.bt-account').first.click()
            p.locator('.bt-menu').get_by_text('Settings',exact=True).click()
            p.locator('.bt-settings-nav').get_by_text('Plugins',exact=True).click()
            p.get_by_text('Plugin marketplace',exact=True).first.click()
            expect(box.locator('.bt-plg-tile')).to_have_count(4,timeout=15000)

        skip=p.locator('.bt-tour-layer .bt-tour-skip')
        p.add_locator_handler(skip,lambda:skip.click(),times=1)
        box=p.locator('.hv-market')
        api(p,'create-bot',name='Tester',role='Offline test',model='litellm/ui-replay',greet=False)
        bot=next(i['id'] for i in state()['bots'] if i['name']=='Tester')
        api(p,'capability-save',name='docs',kind='skill',description='Keep',content='Original')
        market()
        p.screenshot(path=output/'market.png')
        box.get_by_role('searchbox').fill('mc serv')
        expect(box.locator('.bt-plg-tile')).to_have_count(1)
        box.locator('.bt-plg-tile').get_by_role('button',name='Preview').click()
        expect(box.locator('.hv-market-source')).to_contain_text('sha256:')
        assert not library()
        p.screenshot(path=output/'market-preview.png')
        button('Install')
        expect(box).to_contain_text('Nothing was replaced')
        assert not library()
        assert next(i for i in state()['capabilities'] if i['name']=='docs')['content']=='Original'
        box.get_by_label('MCP connector',exact=True).uncheck()
        button('Install')
        expect(box).to_contain_text('Saved to Shared capabilities')
        assert set(library())=={'search-docs'} and not assigned()
        p.screenshot(path=output/'market-installed.png')
        print('PASS preview digest, collision refused atomically, skills-only retry unassigned',flush=True)
        review()
        assert not assigned()
        choose('Always on',{bot})
        p.get_by_text('search-docs',exact=True).first.evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
        p.screenshot(path=output/'market-access.png')
        p.locator('.bt-settings-close').click()
        p.locator('.bt-row').filter(has_text='Tester').first.click()
        entry=p.locator('.dsb-composer textarea')
        expect(entry).to_have_attribute('placeholder','Message Tester')
        entry.fill(self.prompt)
        entry.press('Enter')
        assert self.received.wait(30) and self.requested
        print('PASS only Tester assigned, actual DSH skill result returned to loopback model',flush=True)
        market()
        button('Installed · 1')
        review()
        choose('Off',set())
        assert set(library())=={'search-docs'}
        choose('In catalog',{bot})
        p.locator('.bt-settings-close').click()
        market()
        button('Installed · 1')
        button('Remove')
        assert library()
        button('Confirm removal')
        expect(box).to_contain_text('Removed from Shared capabilities')
        assert not library() and not assigned()
        assert next(i for i in state()['capabilities'] if i['name']=='docs')['content']=='Original'
        print('PASS revoke, catalog assignment, confirmed removal cleared references and preserved local skill',flush=True)


if __name__=='__main__':
    execute(Market())
