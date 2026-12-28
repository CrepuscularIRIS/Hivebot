"""Native folder and per-member browser checks against a local HTTP origin."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Fixture,Team,api,execute
from playwright.sync_api import expect

class Pages(Fixture):
    def do_GET(self):
        if self.path.startswith('/grant/'):
            self.server.scenario.grants.add(self.path)
            self.send_response(204)
            self.end_headers()
            return
        if self.path.startswith('/check/'):
            self.server.scenario.checked.add(self.path)
            self.send_response(204)
            self.end_headers()
            return
        if self.path not in ['/Lead','/Tester']:
            self.send_error(404)
            return
        tab=self.path[1:]
        body="""<html><title>Fixture</title><body style="margin:48px;font:24px system-ui">
        <p>Local workspace</p><h1>BOT</h1><script>
        for(const name of ['clipboard-read','microphone','camera'])
          navigator.permissions.query({name}).then(x=>fetch('/grant/BOT/'+name+'/'+x.state))
        const previous=localStorage.getItem("owner")
        localStorage.setItem("owner","BOT")
        setInterval(()=>fetch('/check/BOT/'+previous+'/'+localStorage.getItem("owner")),500)
        </script>""".replace('BOT',tab).encode()
        self.send_response(200)
        self.send_header('Content-Type','text/html')
        self.end_headers()
        self.wfile.write(body)

class Workspace(Team):
    def prepare(self,home,env):
        self.checked=set()
        self.grants=set()
        self.folder=home/'workspace/Shared test'
        self.folder.mkdir()
        (self.folder/'group-check.txt').write_text('Only in the group folder')
        (self.folder.parent/'team-home.txt').write_text('Default workspace')
        super().prepare(home,env)

    def reply(self,req):return None

    def exercise(self,p,cdp,output):
        p.on('pageerror',lambda e:print('UI error',str(e)[:110]))
        def state():return api(p,'state',since=0)
        lead=state()['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        other=api(p,'create-bot',name='Tester',role='Workspace',model='litellm/ui-replay')['id']
        room=api(p,'create-room',members=[lead,other],name='Project',admin=lead,greet=False)['id']
        def group():return next(r for r in state()['rooms'] if r['id']==room)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        pick=p.get_by_role('button',name='Choose a Bot',exact=True)
        def choose(field,name):
            field.click()
            p.get_by_role('option',name=name,exact=True).click()
        choose(pick,'Tester')
        entry=p.locator('.dsb-composer textarea')
        expect(entry).to_have_attribute('placeholder','Message Tester')
        p.locator('[data-hive-open=computer]').click()
        panel=p.locator('[data-hive-panel]')
        expect(panel).to_have_attribute('data-hive-panel',other)
        panel.locator('summary').first.click()
        choose(panel.get_by_label('Folder scope'),'Team · Project')
        panel.locator('.bt-folder-trigger').click()
        p.locator('.bt-folder-menu').get_by_text('Enter a path…',exact=True).click()
        p.locator('.bt-folder-input').fill(str(self.folder))
        p.locator('.bt-folder-use').click()
        p.wait_for_timeout(600)
        if p.locator('.bt-folder-menu').count():panel.locator('summary').click()
        for _ in range(40):
            if group().get('workDir'):break
            p.wait_for_timeout(140)
        # DS Bot canonicalizes Temp's 8.3 alias and casing on Windows.
        folder=group().get('workDir')
        assert folder and Path(folder).samefile(self.folder), 'Group picked the wrong directory'
        if not panel.locator('details').first.evaluate('d=>d.open'):panel.locator('summary').click()
        revoke=panel.get_by_text('Stop sharing folder')
        expect(revoke).to_be_visible()
        p.screenshot(path=output/'shared.png')
        panel.locator('[data-hive-files]').click()
        expect(entry).to_have_attribute('placeholder','Message Project')
        expect(p.get_by_text('group-check.txt',exact=True).first).to_be_visible(timeout=10000)
        print('PASS group workspace opens the matching chat and folder',flush=True)
        def reveal():
            # Opening the right pane folds the sidebar at compact widths.
            rail=p.locator('.hv-tabs[data-placement=rail] [data-hive-pane=local]')
            if rail.is_visible():rail.click()
            expect(pick).to_be_visible()
        reveal()
        if pick.get_attribute('data-value')!=other:choose(pick,'Tester')
        p.locator('[data-hive-open=computer]').click()
        panel.locator('summary').first.click()
        choose(panel.get_by_label('Folder scope'),'Team · Project')
        revoke.click()
        expect(revoke).to_have_count(0)
        assert not group().get('workDir') and not group().get('extraDirs')
        assert not any(b.get('workDir') for b in state()['bots'])
        print('PASS Team folder assigned and revoked, member folders unchanged',flush=True)
        seat=panel.locator('.hv-seat-entry button')
        seat.click()
        share=p.get_by_role('button',name='Desktop sharing',exact=True)
        expect(share).to_have_attribute('data-value','')
        choose(share,'Team · Project')
        expect(share).to_have_attribute('data-value',room)
        p.wait_for_timeout(350)
        p.keyboard.press('Escape')
        expect(share).to_have_count(0)
        seat.click()
        expect(share).to_have_attribute('data-value','')
        p.keyboard.press('Escape')
        expect(share).to_have_count(0)
        print('PASS one team choice after opening a group and Private on reopening an unstarted desktop',flush=True)
        panel.get_by_text('Open member browser').click()
        def visit(tab):
            addr=p.get_by_label('Address',exact=True).first
            addr.fill('http://127.0.0.1:'+str(self.port)+'/'+tab)
            addr.press('Enter')
            for _ in range(65):
                if '/check/'+tab+'/null/'+tab in self.checked:return
                p.wait_for_timeout(150)
            raise AssertionError((tab,self.checked))
        visit('Tester')
        reveal()
        choose(pick,'Chief')
        expect(entry).to_have_attribute('placeholder','Message Chief')
        p.locator('.hv-links').first.get_by_text('Browser',exact=True).click()
        visit('Lead')
        self.checked.clear()
        for _ in range(65):
            if len(self.checked)>=2:break
            p.wait_for_timeout(150)
        assert self.checked=={'/check/Lead/null/Lead','/check/Tester/null/Tester'},self.checked
        expected={'/grant/'+tab+'/'+permission+'/denied' for tab in ['Lead','Tester']
                  for permission in ['clipboard-read','camera','microphone']}
        assert self.grants==expected,self.grants
        print('PASS clipboard read, camera and microphone permission denied for both member origins',flush=True)
        assert not state()['computer']['enabled']
        p.screenshot(path=output/'isolated.png')
        print('PASS concurrent member browsers retained separate local storage on one test origin',flush=True)

if __name__=='__main__':execute(Workspace(),Pages)
