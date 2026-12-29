"""Use only inside the repository's two private test displays."""
from pathlib import Path
import os
import sys
import shutil
import subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
from guard import verify
from playwright.sync_api import expect

def check(page,panel,output):
    verify()
    wm = Path(shutil.which('fluxbox'))
    env = os.environ.copy()
    lib = wm.parent.parent/'lib/x86_64-linux-gnu'
    if lib.is_dir():
        env['LD_LIBRARY_PATH'] = str(lib)
    manager = subprocess.Popen([wm],env=env,stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
    page.wait_for_timeout(600)
    fixture = subprocess.Popen(['wish'], stdin=subprocess.PIPE, text=True)
    def send(text):
        fixture.stdin.write(text+'\n')
        fixture.stdin.flush()
    def key(*names):
        verify()
        subprocess.run(['xdotool','key','--delay','95',*names],check=True)
    try:
        send('wm title . HivebotFixture; wm geometry . 350x180+5+5; . configure -bg red; update')
        page.wait_for_timeout(350)
        page.bring_to_front()
        page.wait_for_timeout(250)
        panel.locator('[data-hive-preview]').click()
        page.wait_for_timeout(700)
        key('Escape')
        expect(panel.locator('.hv-window')).to_have_attribute('data-view','cancelled')
        panel.locator('[data-hive-preview]').click()
        page.wait_for_timeout(750)
        key('End','Return')
        expect(panel.locator('.hv-window')).to_have_attribute('data-view','live', timeout=5000)
        pixel = """channel => {
           const video = document.querySelector('.hv-window video')
           if (!video?.videoWidth) return false
           const c = document.createElement('canvas').getContext('2d')
           c.drawImage(video,0,0,1,1)
           return c.getImageData(0,0,1,1).data[channel] > 200
        }"""
        page.wait_for_function(pixel,arg=0,timeout=3500)
        panel.get_by_text('Full screen',exact=True).click()
        expect(panel.get_by_text('Exit full screen',exact=True)).to_be_visible()
        assert panel.evaluate('n=>document.fullscreenElement===n')
        expect(panel.locator('.bt-cview-actions')).to_have_count(0)
        expect(panel.locator('.hv-seat-entry')).not_to_be_visible()
        send('. configure -bg blue; update')
        page.wait_for_function(pixel,arg=2,timeout=3500)
        page.wait_for_timeout(400)
        page.screenshot(path=output/'window-expanded.png')
        key('Escape')
        expect(panel.get_by_text('Full screen',exact=True)).to_be_visible()
        assert page.evaluate('document.fullscreenElement===null')
        expect(panel.locator('.hv-window')).to_have_attribute('data-view','live')
        page.screenshot(path=output/'window.png')
        print('PASS full member preview red to blue, no control while disabled, Escape retained the stream',flush=True)
        page.evaluate("window.previewTrack = document.querySelector('.hv-window video').srcObject.getVideoTracks()[0]")
        panel.locator('video').dblclick()
        expect(panel.get_by_text('Exit full screen',exact=True)).to_be_visible()
        panel.get_by_text('Stop preview',exact=True).click()
        expect(page.locator(':fullscreen')).to_have_count(0)
        assert page.evaluate('window.previewTrack.readyState')=='ended'
        print('PASS window picker cancel, live red to blue, stop ends video track',flush=True)
        panel.locator('[data-hive-preview]').click()
        page.wait_for_timeout(750)
        key('End','Return')
        expect(panel.locator('.hv-window')).to_have_attribute('data-view','live',timeout=5000)
        page.wait_for_function(pixel,arg=2,timeout=3500)
        page.evaluate("window.previewTrack = document.querySelector('.hv-window video').srcObject.getVideoTracks()[0]")
        panel.get_by_text('Full screen',exact=True).click()
        expect(panel.get_by_text('Exit full screen',exact=True)).to_be_visible()
        send('destroy .')
        fixture.wait(timeout=5)
        expect(panel.locator('.hv-window')).to_have_attribute('data-view','idle',timeout=8000)
        expect(page.locator(':fullscreen')).to_have_count(0)
        expect(panel.get_by_text('Stop preview',exact=True)).to_have_count(0)
        assert panel.locator('video').evaluate("v=>!v.srcObject && previewTrack.readyState==='ended'")
        print('PASS closing the actual target ended capture, detached video and exited full screen',flush=True)
    finally:
        fixture.terminate()
        fixture.wait(timeout=5)
        manager.terminate()
        try:
            manager.wait(timeout=5)
        except subprocess.TimeoutExpired:
            # Only the disposable Fluxbox instance owned by this Xvfb replay.
            manager.kill()
            manager.wait(timeout=5)
