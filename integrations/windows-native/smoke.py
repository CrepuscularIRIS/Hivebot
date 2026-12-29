"""Drive the native renderer in a fresh desktop profile. Never enable computer access."""
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright, expect

def startup_evidence(browser, output, check):
    """Only the test Electron's first-party page, never a desktop or external URL."""
    name = type(getattr(check,'__self__',None)).__name__ if check else 'Preview'
    for index,tab in enumerate(browser.contexts[0].pages):
        try:
            if not tab.url.startswith(('http://127.0.0.1:', 'http://localhost:', 'dsh-app://')):
                print('STARTUP',name,index,'no local app page',flush=True)
                continue
            print('STARTUP',name,index,tab.evaluate("""() => ({
                ready:document.readyState, body:!!document.body?.childElementCount,
                native:!!document.querySelector('[data-hive-native]'),
                dialog:!!document.querySelector('[role=dialog]')
            })"""),flush=True)
            tab.screenshot(path=output/f'startup-{name}-{index}.png',timeout=2500)
        except Exception as err:
            print('STARTUP',name,index,type(err).__name__,flush=True)

def run(exe, app, output, scenario=None):
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='Hive Native ') as folder:
        home = Path(folder)
        shell = home/'shell'
        for path in (shell,home/'data',home/'workspace',home/'Local',home/'Roaming'):
            path.mkdir()
        env = {k:v for k,v in os.environ.items() if k.upper() in {
            'PATH','SYSTEMROOT','COMSPEC','TEMP','TMP','WINDIR','PATHEXT','DISPLAY','XAUTHORITY',
            'GSETTINGS_BACKEND','PULSE_SERVER','DBUS_SESSION_BUS_ADDRESS','XDG_RUNTIME_DIR','LANG',
            'PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMDATA','SYSTEMDRIVE','USERNAME'}}
        env.update(HOME=folder,USERPROFILE=folder,APPDATA=str(home/'Roaming'),LOCALAPPDATA=str(home/'Local'),
                   DS_BOT_HOME=str(home/'data'),DS_BOT_WORKSPACE=str(home/'workspace'),
                   DS_BOT_SHELL_DATA=str(shell),DS_BOT_TELEMETRY_DISABLED='1',DSH_TELEMETRY_DISABLED='1')
        if sys.platform=='win32' and os.environ.get('GITHUB_ACTIONS')=='true':
            # Use normal Windows known folders on the disposable hosted VM.
            # The data, workspace and Chromium shell remain unique to this run.
            from native import desktop_env
            env = desktop_env(home/'data',home/'workspace',shell)
            env['ELECTRON_ENABLE_LOGGING']='1'
            env['ELECTRON_LOG_FILE']=str(home/'electron.log')
        if scenario:
            scenario.prepare(home,env)
            app=getattr(scenario,'test_entry',app)
        _launch(exe,app,output,home,env,scenario.check if scenario else None)
        if hasattr(scenario,'after_restart'):
            _launch(exe,app,output,home,env,scenario.after_restart)
        if hasattr(scenario,'stopped'):
            scenario.stopped()


def _launch(exe,app,output,home,env,check):
    with sync_playwright() as pw:
        # As in upstream scripts/shot.mjs, pass the test port explicitly.
        # Electron may select Chromium's port file directory before app.setPath.
        with socket.socket() as reservation:
            reservation.bind(('127.0.0.1',0))
            port = reservation.getsockname()[1]
        args = [str(exe),*(['.'] if app else []),f'--remote-debugging-port={port}','--lang=en-US']
        proc = subprocess.Popen(args,env=env,cwd=app or home)
        try:
            deadline = time.monotonic()+90
            while time.monotonic()<deadline:
                if proc.poll() is not None:
                    raise RuntimeError('Native shell exited during startup')
                try:
                    with socket.create_connection(('127.0.0.1',port),timeout=.3):
                        break
                except OSError:
                    time.sleep(.15)
            else:
                raise RuntimeError('Native Electron did not open the test port')
            browser = pw.chromium.connect_over_cdp('http://127.0.0.1:'+str(port))
            print('PASS connected to isolated Electron',flush=True)
            cdp = browser.new_browser_cdp_session()
            for _ in range(180):
                # Process new target events while the native splash window is replaced.
                cdp.send('Target.getTargets')
                page = next((p for p in browser.contexts[0].pages if p.locator('.hv-tabs').count()),None)
                if page:
                    break
                time.sleep(.3)
            if not page:
                startup_evidence(browser,output,check)
                raise RuntimeError('No native navigation on initial launch')
            page.set_default_timeout(15000)
            if not page.locator('.hv-tabs[data-placement=sidebar]').count():
                page.context.new_cdp_session(page).send('Emulation.setDeviceMetricsOverride',
                    dict(width=1280,height=800,deviceScaleFactor=1,mobile=False))
            expect(page.locator('[data-hive-native=windows]')).to_be_visible()
            if check:
                check(page,cdp,output)
                return
            for pane,selector in [('chats','.bt-side .bt-list:not(.hv-activity)'),('activity','.hv-activity'),
                                  ('local','.hv-desk [data-hive-device=win32]')]:
                tab = page.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane='+pane+']')
                tab.click()
                expect(tab).to_have_attribute('aria-pressed','true')
                expect(page.locator(selector)).to_be_visible()
                page.wait_for_timeout(700)
                page.screenshot(path=output/(pane+'.png'))
                print('PASS native tab',pane,flush=True)
            expect(page.locator('.hv-launch')).to_have_count(0)
            expect(page.locator('.hv-computer [data-state=off]')).to_be_visible()
            member = page.locator('[data-hive-member]')
            member.locator('[data-hive-open=computer]').click()
            panel = page.locator('[data-hive-panel]')
            expect(panel).to_be_visible()
            expect(panel).to_have_attribute('data-hive-panel', member.get_attribute('data-hive-member'))
            expect(panel.locator('[data-hive-preview]')).to_have_count(1)
            expect(panel.locator('[data-hive-preview]')).to_be_visible()
            expect(panel.locator('.bt-cview-actions')).to_have_count(0)
            page.wait_for_timeout(450)
            page.screenshot(path=output/'member.png')
            panel.locator('[data-cu-guide]').click()
            guide=page.locator('.hv-practice')
            expect(guide).to_contain_text('PASS CU')
            expect(guide).to_contain_text('Background')
            expect(guide.locator('input,textarea')).to_have_count(0)
            guide.get_by_role('button',name='Close',exact=True).click()
            expect(guide).to_have_count(0)
            expect(page.locator('.hv-computer [data-state=off]')).to_be_visible()
            print('PASS Computer Use off, guide unavailable for practice, no activation',flush=True)
            if sys.platform=='linux' and '--window-fixture' in sys.argv:
                sys.path.insert(0,str(Path(__file__).parent))
                from preview_xvfb import check
                check(page,panel,output)
            panel.locator('.hv-seat-entry button').click()
            desk=page.locator('.hv-seat')
            expect(desk).to_contain_text('Optional offline Linux desktop')
            expect(desk.get_by_label('Desktop sharing')).to_have_attribute('data-value','')
            start_button=desk.get_by_role('button',name='Start desktop',exact=True)
            expect(start_button).to_be_enabled()
            page.wait_for_timeout(480)
            page.screenshot(path=output/'desk-optional.png')
            page.keyboard.press('Escape')
            expect(desk).to_have_count(0)
            print('PASS isolated desktop defaults to Private, guest not started',flush=True)
            print('PASS selected Bot drawer while controls remain disabled',flush=True)
            page.locator('[aria-label="Close details"]').first.click()
            expect(panel).to_have_count(0)
            cdp.send('Browser.setPermission',dict(permission=dict(name='microphone'),setting='denied'))
            member.locator('[data-hive-open=voice]').click()
            expect(page.locator('.bt-voice-stage')).to_be_visible()
            page.locator('.bt-voice-end').click()
            expect(page.locator('.bt-voice-stage')).to_have_count(0)
            print('PASS native voice panel open and end, microphone denied',flush=True)
            page.locator('.hv-desk .hv-links').first.locator('button').last.click()
            expect(page.locator('.bt-comp-bot').first).to_be_visible()
            page.wait_for_timeout(700)
            page.screenshot(path=output/'permissions.png')
            print('PASS original Computer Use permissions, default off and independent of optional guests',flush=True)
        except Exception:
            if sys.platform=='win32' and os.environ.get('GITHUB_ACTIONS')=='true':
                log = home/'electron.log'
                if log.exists():
                    for line in log.read_text('utf8',errors='replace').splitlines()[-12:]:
                        if 'ERROR:' in line and '://' not in line:
                            print(line[:220])
                subprocess.run(['powershell.exe','-NoProfile','-File',
                    Path(__file__).with_name('dialog.ps1'),str(proc.pid)],timeout=15)
            raise
        finally:
            if proc.poll() is None:
                if sys.platform=='win32':
                    subprocess.run(['taskkill.exe','/PID',str(proc.pid),'/T','/F'],check=False)
                else:
                    proc.terminate()
                proc.wait(timeout=20)

if __name__=='__main__':
    out = Path(sys.argv[1]).resolve()
    if sys.platform=='win32':
        sys.path.insert(0,str(Path(__file__).parent))
        from native import EXE, read, release
        root = Path(os.environ['LOCALAPPDATA'])/'HivebotNative'
        app = release(root,read(root/'builds.json')['current'])
        run(app/EXE,app,out)
    else:
        run(Path(sys.argv[2]).resolve(),None,out)
