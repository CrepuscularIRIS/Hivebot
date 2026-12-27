"""Run a real Dunst service only inside our own Xvfb and D-Bus session."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'windows-local'))
import navigation_test


def exercise(p,output):
    from PIL import ImageGrab
    p.wait_for_timeout(1200)
    skip=p.locator('.bt-tour-layer').get_by_text('跳过',exact=True)
    p.add_locator_handler(skip,lambda:skip.click())
    p.locator('.bt-account').first.click()
    p.locator('.bt-menu').get_by_text('设置',exact=True).click()
    p.locator('.bt-settings-nav').get_by_text('通用',exact=True).click()
    n=p.locator('[data-item=notifications]')
    n.get_by_text('测试通知',exact=True).click()
    p.wait_for_timeout(850)
    print('System result',n.get_by_role('status').inner_text())
    count=subprocess.check_output(['dunstctl','count','displayed'],text=True).strip()
    print('Native D-Bus displayed',count)
    assert count=='1'
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((1070,0,1540,150)).save(output/'os.png')
    subprocess.run(['dunstctl','close-all'],check=True)
    p.wait_for_timeout(300)
    bot=p.locator('.bt-side [data-bot-id]').first.get_attribute('data-bot-id')
    assert bot
    assert p.evaluate("id=>window.dsBotApp.notify({sessionId:id,title:'Hivebot',body:'Test open session'})",bot)
    p.wait_for_timeout(500)
    assert p.locator('.bt-settings-nav').is_visible()
    subprocess.run(['dunstctl','action'],check=True)
    p.locator('.bt-settings-nav').wait_for(state='hidden')
    print('PASS real Dunst click callback closes settings for current Chief')
    print('PASS Local 3 > DS Bot notify > Linux D-Bus > Dunst 1.9.2')


if __name__ == '__main__':
    if len(sys.argv) == 3:
        with tempfile.TemporaryDirectory(prefix='hive-dunst-') as home:
            env = dict(PATH=os.environ['PATH'], HOME=home, LANG='zh_CN.UTF-8', XDG_RUNTIME_DIR=home)
            subprocess.run(['xvfb-run','-a','-s','-screen 0 1540x990x24 -nolisten tcp -noreset',
                            'dbus-run-session','--',sys.executable,'-B',__file__,*sys.argv[1:],home],
                           env=env,check=True)
    else:
        scratch = sys.argv.pop()
        if scratch != os.environ.get('HOME') or not Path(scratch).name.startswith('hive-dunst-'):
            raise SystemExit('Usage: linux_notice.py APP OUTPUT')
        config = Path(scratch)/'dunstrc'
        config.write_text('[global]\norigin = top-right\n')
        daemon = subprocess.Popen(['dunst','-config',config])
        try:
            navigation_test.main(exercise_ui=exercise, private_display={
                key:os.environ[key] for key in ('DISPLAY','XAUTHORITY','DBUS_SESSION_BUS_ADDRESS')})
        finally:
            daemon.terminate()
            daemon.wait(timeout=8)
