"""Private Linux notification service and click round trip. Run from repository root."""
import sys,subprocess,tempfile,time
from pathlib import Path
sys.path.insert(0,str(Path('integrations/windows-native').resolve()))
sys.path.insert(0,str(Path('work/p10-product-polish/quiet-replay').resolve()))
from guard import verify
verify()
from team_smoke import Team,api,execute
from playwright.sync_api import expect
class Notifications(Team):
    sent=set()
    def reply(self,req):
        if req.get('tools'):time.sleep(1.6)
        return super().reply(req)
    def prepare(self,home,env):
        super().prepare(home,env)
        env['DBUS_SESSION_BUS_ADDRESS']=bus
    def exercise(self,p,cdp,output):
        s=api(p,'state',since=0)
        api(p,'update-bot',id=s['mainBotId'],model='litellm/ui-replay')
        api(p,'create-bot',name='Tester',role='Local test',model='litellm/ui-replay',greet=False)
        api(p,'create-bot',name='Other',role='Local test',model='litellm/ui-replay',greet=False)
        p.wait_for_timeout(800)
        p.locator('.bt-row').filter(has_text='Tester').first.click()
        entry=p.locator('.dsb-composer textarea')
        expect(entry).to_have_attribute('placeholder','Message Tester')
        p.wait_for_timeout(1400)
        entry.fill('Review my draft')
        entry.press('Enter')
        p.locator('.bt-row').filter(has_text='Other').first.click()
        expect(entry).to_have_attribute('placeholder','Message Other')
        p.context.new_cdp_session(p).send('Emulation.setFocusEmulationEnabled',{'enabled':False})
        import tkinter as tk
        win=tk.Tk()
        win.title('Isolated notification test')
        win.geometry('160x110+4+570')
        win.update()
        win.focus_force()
        win.update()
        p.wait_for_timeout(180)
        assert not p.evaluate('document.hasFocus()')

        for i in range(75):
            if 'Tester Waiting for you' in out.read_text():break
            p.wait_for_timeout(200)
        p.wait_for_timeout(550)
        p.screenshot(path=output/'notification-before.png')
        events=out.read_text().splitlines()
        print(events,flush=True)
        target=next(int(row.split()[1]) for row in events if row.startswith('NOTICE ') and 'Tester' in row and 'Waiting for you' in row)
        f=root/'write'
        f.write_text(str(target))
        f.rename(root/'click')
        expect(entry).to_have_attribute('placeholder','Message Tester',timeout=8000)
        expect(p.get_by_text('Send the draft to review?',exact=True).last).to_be_visible()
        p.wait_for_timeout(400)
        p.screenshot(path=output/'notification-after.png')
        assert 'draft' not in out.read_text()
        assert len([e for e in events if 'Tester Waiting for you' in e])==1
        print('PASS received private notification, no message text, original question focused',flush=True)
        win.destroy()

with tempfile.TemporaryDirectory(prefix='hive-alert-') as d:
    root=Path(d)
    out=root/'output'
    conf=root/'session.conf'
    conf.write_text(f'<busconfig><type>session</type><listen>unix:path={root}/dbus</listen><policy context="default"><allow send_destination="*"/><allow receive_sender="*"/><allow own="*"/></policy></busconfig>')
    server=subprocess.Popen(['dbus-daemon','--nofork','--config-file='+str(conf),'--print-address=1'],stdout=subprocess.PIPE,text=True)
    try:
        bus=server.stdout.readline().strip()
        assert bus.startswith('unix:path='+str(root))
        with out.open('w') as h:
            mock=subprocess.Popen(['/usr/bin/python3','-IB',str(Path(__file__).with_name('serve.py')),bus,d],stdout=h)
            try:
                for _ in range(100):
                    if 'READY' in out.read_text() or mock.poll() is not None:break
                    time.sleep(.05)
                assert 'READY' in out.read_text()
                execute(Notifications())
            finally:
                print('Events',out.read_text().strip(),flush=True)
                mock.terminate()
                mock.wait(timeout=5)
    finally:
        server.terminate()
        server.wait(timeout=5)
