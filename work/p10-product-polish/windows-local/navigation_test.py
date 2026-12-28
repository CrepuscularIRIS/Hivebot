"""Run against a staged Windows Local build on Linux. Private HOME and outer Xvfb only."""
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from playwright.sync_api import sync_playwright


def exercise(page, output):
    page.set_default_timeout(8500)
    session = page.context.new_cdp_session(page)
    def check(placement):
        nav = page.locator(f'.hv-tabs[data-placement="{placement}"]')
        nav.wait_for()
        assert nav.get_attribute('data-hive-nav') == 'local-4', placement
        page.wait_for_timeout(600)
        assert nav.locator('button').evaluate_all(
            'bs=>bs.map(b=>b.dataset.hivePane)') == ['chats','activity','local']
        assert nav.locator('button').evaluate_all('''bs=>bs.every(b=>{
          const r=b.getBoundingClientRect()
          return r.width>0 && r.height>0 && r.left>=0 && r.right<=innerWidth &&
            b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
        })'''), placement
        return nav

    def pick(placement, name, target):
        check(placement).locator(f'[data-hive-pane="{name}"]').click()
        page.locator(target).first.wait_for()
        print('PASS',placement,name,target)

    def shot(name):
        page.wait_for_timeout(450)
        page.screenshot(path=output/(name+'.png'))

    check('sidebar')
    page.wait_for_timeout(1100)
    shot('wide')
    face = page.locator('.bt-side [data-bot-id] .bt-mark[data-shape]').first
    box = face.bounding_box()
    def aim(x, y):
        page.mouse.move(box['x']+box['width']*x,box['y']+box['height']*y)
        page.wait_for_timeout(550)
        return face.evaluate("""el=>{
          const m=el.__btLive
          return [m.follow, m.engine.frame.gx, m.engine.frame.gy]
        }""")
    for x,y,tag in [(.16,.35,'left'),(.84,.65,'right')]:
        follow,gx,gy=aim(x,y)
        print('gaze',tag,follow,round(gx,3),round(gy,3))
        assert follow and gx*(x-.5)>.08 and gy*(y-.5)>0
        assert page.locator('[data-hive-look]').count()==1
        face.screenshot(path=output/('look-'+tag+'.png'))
    page.mouse.move(630,340)
    page.wait_for_timeout(650)
    assert not face.evaluate('el=>el.__btLive.follow || el.__btLive.engine.gazeTarget !== null')
    page.emulate_media(reduced_motion='reduce')
    page.wait_for_timeout(250)
    assert not aim(.2,.3)[0]
    page.mouse.move(630,340)
    page.emulate_media(reduced_motion='no-preference')
    print('PASS gaze release and reduced motion')
    pick('sidebar','activity','.hv-activity')
    shot('activity')
    pick('sidebar','chats','.bt-side .bt-list:not(.hv-activity)')
    page.locator('body.hv-changing').wait_for(state='detached')
    page.wait_for_timeout(500)
    grip = page.locator('.bt-leftcol-grip').first.bounding_box()
    page.mouse.move(grip['x']+grip['width']/2,400)
    page.mouse.down()
    page.mouse.move(90,400,steps=18)
    page.mouse.up()
    page.wait_for_timeout(700)
    print('after drag:',page.locator('.hv-tabs').first.get_attribute('data-placement'))
    check('rail')
    shot('rail')
    pick('rail','local','.hv-launch')
    check('sidebar')
    page.locator('.bt-side-collapse').first.click()
    pick('bar','activity','.hv-activity')
    check('sidebar')
    for width in (768,620,390):
        session.send('Emulation.setDeviceMetricsOverride', dict(width=width,height=780,deviceScaleFactor=1,mobile=False))
        check('bar')
        if width == 620:
            shot('narrow')
        pick('bar','local','.hv-launch')
        check('sidebar')
        if width == 620:
            shot('drawer')
        page.keyboard.press('Escape')
        check('bar')
        print('PASS drawer open and close at',width)
    session.send('Emulation.clearDeviceMetricsOverride')
    check('sidebar')
    pick('sidebar','local','.hv-launch')
    shot('computer')
    page.locator('.hv-launch').click()
    image = page.locator('.hv-live img').first
    image.wait_for()
    for _ in range(50):
        if image.evaluate("el=>el.naturalWidth===960 && el.naturalHeight===600"):
            break
        page.wait_for_timeout(150)
    else:
        raise RuntimeError('Missing live frame')
    print('PASS Hive Desk live frame')
    shot('desk')


def main(*, exercise_ui=exercise, private_display=None, prepare_home=None):
    app, output = (Path(arg).resolve() for arg in sys.argv[1:])
    output.mkdir(parents=True,exist_ok=True)
    win = Path(__file__).resolve().parents[3]/'integrations/windows'
    with TemporaryDirectory(prefix='hive-nav-') as scratch, sync_playwright() as pw:
        home = Path(scratch)/'preview'
        subprocess.run(['/usr/bin/python3','-IB',win/'seed.py',app,home,'preview'],check=True)
        if prepare_home is not None:
            prepare_home(app,home)
        runtime = home/'run'
        runtime.mkdir(mode=0o700)
        shell = home/'.config/DS Bot'
        env = dict(HOME=str(home),PATH='/usr/bin:/bin',LANG='zh_CN.UTF-8',XDG_RUNTIME_DIR=str(runtime),
                   GSETTINGS_BACKEND='memory',NO_AT_BRIDGE='1',DBUS_SESSION_BUS_ADDRESS='unix:path=/nonexistent',
                   PULSE_SERVER='unix:/nonexistent')
        display = ['xvfb-run','-a','-s','-screen 0 1540x990x24 -nolisten tcp -noreset']
        if private_display:
            env.update(private_display)
            display = []
        proc = subprocess.Popen([*display,
            '/bin/bash',app/'launch/start.sh','--remote-debugging-port=0'],env=env,cwd=home,start_new_session=True)
        try:
            port = shell/'DevToolsActivePort'
            for _ in range(200):
                if proc.poll() is not None:
                    raise RuntimeError('Desktop exited during startup')
                if port.is_file() and port.stat().st_size:
                    break
                time.sleep(.15)
            pid = os.readlink(shell/'SingletonLock').rsplit('-',1)[1]
            assert Path('/proc',pid,'exe').resolve() == app/'dsbot'
            browser = pw.chromium.connect_over_cdp('http://127.0.0.1:'+port.read_text().splitlines()[0])
            for _ in range(150):
                page = next((p for p in browser.contexts[0].pages if p.locator('.hv-tabs').count()),None)
                if page:
                    break
                time.sleep(.2)
            if not page:
                raise RuntimeError('No Hivebot navigation')
            exercise_ui(page,output)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid,signal.SIGTERM)
                proc.wait(timeout=15)


if __name__ == '__main__':
    main()
