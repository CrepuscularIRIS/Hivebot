"""Screen capture tests only in the repository's private Xvfb replay, never a login desktop."""
from pathlib import Path
import shutil,subprocess,sys
sys.path.insert(0,str(Path(__file__).parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
from guard import verify
from team_smoke import Team,api,execute
from playwright.sync_api import expect

class Point(Team):
    def reply(self,req):
        return None

    def exercise(self,p,cdp,output):
        lead=api(p,'state',since=0)['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(1200)
        p.bring_to_front()
        pick=p.get_by_role('button',name='Point and ask')
        def choose(*keys):
            pick.click()
            p.get_by_role('button',name='Choose a display').click()
            p.wait_for_timeout(750)
            verify()
            subprocess.run(['xdotool','key','--delay','95',*keys],check=True)
        choose('Escape')
        chooser=p.locator('.hv-point-source')
        expect(chooser.locator('[role=status]')).to_have_text('Nothing captured. Choose again or cancel.')
        chooser.get_by_text('Cancel',exact=True).click()
        expect(p.locator('.hv-point-stage')).to_have_count(0)
        choose('End','Return')
        ui=p.locator('.hv-point-stage:not(.hv-point-source)')
        img=ui.locator('img')
        expect(img).to_be_visible()
        img.click()
        expect(ui.locator('canvas')).to_be_visible()
        assert ui.locator('canvas').evaluate("c=>c.width===640&&c.height===360")
        ui.get_by_text('Pick again').click()
        img.click(position={'x':10,'y':14})
        p.wait_for_timeout(350)
        p.screenshot(path=output/'point.png')
        ui.get_by_text('Add to draft').click()
        expect(ui).to_have_count(0)
        p.wait_for_timeout(750)
        p.screenshot(path=output/'draft.png')
        assert p.evaluate("""()=>[...document.querySelectorAll('.dsb-composer img,.dsb-composer [title],.dsb-composer [aria-label]')].some(e=>
          [e.title,e.alt,e.getAttribute('aria-label')].join(' ').includes('point.png')||e.tagName==='IMG'&&e.src.startsWith('blob:'))""")
        assert not api(p,'state',since=0)['computer']['enabled']
        print('PASS selected display, cancelled picker, marked crop, reselection, unsent draft with control off',flush=True)

if __name__=='__main__':
    verify()
    wm=subprocess.Popen([shutil.which('fluxbox')])
    try:execute(Point())
    finally:
        wm.terminate()
        try:
            wm.wait(timeout=8)
        except subprocess.TimeoutExpired:
            # Only the disposable Fluxbox instance owned by this Xvfb replay.
            wm.kill()
            wm.wait(timeout=5)
