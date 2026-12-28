"""Drive the native renderer in a fresh desktop profile. Never enable computer access."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright, expect

def run(exe, app, output):
    output.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='Hive Native ') as folder, sync_playwright() as pw:
        home = Path(folder)
        shell = home/'shell'
        for path in (shell,home/'data',home/'workspace'):
            path.mkdir()
        env = {k:v for k,v in os.environ.items() if k.upper() in {
            'PATH','SYSTEMROOT','COMSPEC','TEMP','TMP','WINDIR','PATHEXT','DISPLAY','XAUTHORITY',
            'GSETTINGS_BACKEND','PULSE_SERVER','DBUS_SESSION_BUS_ADDRESS','XDG_RUNTIME_DIR','LANG',
            'PROGRAMFILES','PROGRAMFILES(X86)','PROGRAMDATA','SYSTEMDRIVE','USERNAME'}}
        env.update(HOME=folder,USERPROFILE=folder,APPDATA=str(home/'Roaming'),LOCALAPPDATA=str(home/'Local'),
                   DS_BOT_HOME=str(home/'data'),DS_BOT_WORKSPACE=str(home/'workspace'),
                   DS_BOT_SHELL_DATA=str(shell),DS_BOT_TELEMETRY_DISABLED='1',DSH_TELEMETRY_DISABLED='1')
        args = [str(exe),*([str(app)] if app else []),'--remote-debugging-port=0','--lang=en-US']
        proc = subprocess.Popen(args,env=env,cwd=app or home)
        try:
            port = shell/'DevToolsActivePort'
            for _ in range(400):
                if proc.poll() is not None:
                    raise RuntimeError('Native shell exited during startup')
                if port.exists() and port.stat().st_size:
                    break
                time.sleep(.15)
            browser = pw.chromium.connect_over_cdp('http://127.0.0.1:'+port.read_text().splitlines()[0])
            for _ in range(180):
                page = next((p for p in browser.contexts[0].pages if p.locator('.hv-tabs').count()),None)
                if page:
                    break
                time.sleep(.3)
            if not page:
                raise RuntimeError('No native navigation on initial launch')
            page.set_default_timeout(10000)
            expect(page.locator('[data-hive-native=windows]')).to_be_visible()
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
            page.locator('.hv-desk .hv-links').first.locator('button').last.click()
            expect(page.locator('.bt-comp-bot').first).to_be_visible()
            page.wait_for_timeout(700)
            page.screenshot(path=output/'permissions.png')
            print('PASS original Computer Use permissions, default off, no Linux desktop button',flush=True)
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
