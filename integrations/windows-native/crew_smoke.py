"""Group PTC → Desktop → user approval → driver. Only our test window on an isolated display."""
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from threading import Event

sys.path.insert(0,str(Path(__file__).parent))
from control_smoke import run_fixture, inject_preview, check_controls
from project_smoke import LocalProject,Routes,api,expect
from native import practice_prompt


class Crew(LocalProject):
    practice_window=True
    x11_click=sys.platform=='linux' and '--x11-click' in sys.argv

    def __init__(self,target,child,events):
        self.target=target
        self.child=child
        self.events=events
        self.denial_steps=['list_windows','get_window_state','confirm']
        self.assigned=False
        self.acknowledged=False
        self.picture=False
        self.finished=Event()
        self.steps=['list_windows','get_window_state']
        self.title='HivebotFixture'
        self.task='Read the updated HIVE code from the dedicated test window after its title changes.'
        if sys.platform=='win32':
            self.title=f'Hivebot Check {child.pid}'
            self.task=practice_prompt(child.pid,target['window_id'])
            self.steps.append('click')
        elif self.x11_click:
            self.task='Click the isolated HivebotFixture at (152,95) once and report its new HIVE code.'
            self.steps.append('click')
        self.steps.append('readback')
        self.receipt=None

    def reply(self,req):
        if not req.get('tools') or 'HIVE_CU' not in str(req['messages']):return
        assert 'run_code' in {t['function']['name'] for t in req['tools']}
        last=req['messages'][-1]
        if self.denial_steps:
            # A refusal stays in this direct conversation. Never retry there
            # or clear the user's decision to force a second approval.
            assert req['model']=='hy4-flash' and 'image_url' not in str(last)
            step=self.denial_steps.pop(0)
            if step=='confirm':
                assert last['role']=='tool' and 'did not allow' in str(last['content']).lower()
                return 'Practice access denied.'
            if step=='list_windows':
                args=dict(pid=self.child.pid)
            else:
                assert last['role']=='tool' and self.title in str(last['content'])
                args=dict(self.target,include_screenshot=True)
            return 'run_code',dict(description='Direct chat · '+step,
                code='return await tools.cua_driver_native__'+step+'('+json.dumps(args)+')')
        if req['model']=='deepseek-v4.1-flash':
            if not self.assigned:
                self.assigned=True
                args=json.dumps(dict(to='Desktop',goal='HIVE_CU '+self.task))
                return 'run_code',dict(description='Ask Desktop to inspect the test window',
                                       code='return await tools.delegate_work('+args+')')
            if last['role']=='tool' and 'Called Desktop in "Hive Lab"' in str(last['content']):
                self.acknowledged=True
            return
        assert self.assigned and req['model']=='hy4-flash'
        assert self.child.poll() is None
        if last['role']=='user' and isinstance(last['content'],list):
            self.picture |= any(c.get('type')=='image_url' for c in last['content'])
        if not self.steps:
            # Read only fresh tool output, never the target's stdout or prior chat.
            assert last['role']=='tool'
            values=set(re.findall(re.escape(self.title)+r' \| (HIVE-[0-9]{6})\b',str(last['content'])))
            assert len(values)==1, 'No unique receipt in refreshed window list'
            self.receipt=values.pop()
            self.finished.set()
            return self.receipt
        step=self.steps.pop(0)
        if step=='readback':
            assert self.picture
            if sys.platform!='win32' and not self.x11_click:
                # Linux validates changed state via Xvfb, not Windows input.
                self.child.stdin.write('receipt\n')
                self.child.stdin.flush()
            self.event=self.events.get(timeout=5)
            step='list_windows'
            args=dict(pid=self.child.pid)
        elif step=='list_windows':
            args=dict(pid=self.child.pid)
        elif step=='get_window_state':
            assert last['role']=='tool' and self.title in str(last['content'])
            assert not re.search(r'HIVE-[0-9]{6}',str(last['content']))
            args=dict(self.target,include_screenshot=True,include_accessibility_tree=True)
        else:
            assert step=='click' and self.picture
            args=dict(self.target,x=152,y=95,delivery_mode='background')
            if self.x11_click:
                # Focus only the spawned test child on our private Xvfb. The
                # CUA driver must deliver the click, never the test harness.
                from guard import verify
                verify()
                wid=str(self.target['window_id'])
                assert subprocess.check_output(['xdotool','getwindowpid',wid],text=True).strip()==str(self.child.pid)
                subprocess.run(['xdotool','windowactivate','--sync',wid],check=True,timeout=3)
                time.sleep(3.5)  # DS Bot foreground idle guard after approval
                verify()
                assert self.child.poll() is None
                assert subprocess.check_output(['xdotool','getactivewindow'],text=True).strip()==wid
                args['delivery_mode']='foreground'
        return 'run_code',dict(description='Test window · '+step,
                               code='return await tools.cua_driver_native__'+step+'('+json.dumps(args)+')')

    def exercise(self,p,cdp,output):
        def state():return api(p,'state',since=0)
        s=state()
        room=s['rooms'][0]['id']
        bot=next(b for b in s['bots'] if b['name']=='Desktop')
        desktop=bot['id']
        assert bot['agentPreset']=='ptc' and bot['model']=='opencode-go/hy4-flash'
        if self.x11_click:
            api(p,'computer-set-level',botId=desktop,level='foreground')
        assert not s['computer']['enabled']
        btn=p.locator('.hv-computer')
        btn.click()
        toggle=p.get_by_label('Let Bots use the computer',exact=True).first
        toggle.click()
        expect(btn).to_contain_text('Ready',timeout=18000)
        p.keyboard.press('Escape')
        p.locator('.bt-row').filter(has_text='Desktop').first.click()
        entry=p.locator('.dsb-composer textarea')
        expect(entry).to_have_attribute('placeholder','Message Desktop')
        entry.fill('HIVE_CU Inspect the practice window in this direct chat.')
        entry.press('Enter')
        deny=p.get_by_text('Deny',exact=True).first
        expect(deny).to_be_visible(timeout=24000)
        deny.click()
        expect(p.get_by_text('Practice access denied.',exact=True).first).to_be_visible(timeout=18000)
        assert not self.denial_steps and self.events.empty() and not self.picture
        assert not state()['computer']['bots'][desktop].get('apps')
        p.screenshot(path=output/'direct-denied.png')
        print('PASS direct Desktop refusal returned no image or target event before a separate group request',flush=True)
        p.locator('.bt-row').filter(has_text='Hive Lab').first.click()
        expect(entry).to_have_attribute('placeholder','Message Hive Lab')
        entry.fill('HIVE_CU Ask Desktop to do this task. '+self.task)
        entry.press('Enter')
        expect(p.get_by_role('button',name='Desktop is waiting for your approval')).to_be_visible(timeout=24000)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        picker=p.get_by_role('button',name='Choose a Bot',exact=True)
        picker.click()
        option=p.get_by_role('option',name='Desktop',exact=True)
        expect(option).to_be_visible()
        # Reproduce the late scroll restoration on the Computer tab.
        p.locator('.bt-list.hv-desk').evaluate("pane=>pane.dispatchEvent(new Event('scroll'))")
        expect(picker).to_have_attribute('aria-expanded','true')
        option.click()
        expect(entry).to_have_attribute('placeholder','Message Desktop')
        p.locator('[data-hive-open=computer]').click()
        panel=p.locator('[data-hive-panel]')
        expect(panel).to_have_attribute('data-hive-panel',desktop)
        expect(panel.locator('span.hv-provider')).to_have_text('Waiting for app approval')
        expect(panel.locator('span.hv-provider')).to_have_attribute('data-waiting','true')
        review=panel.get_by_role('button',name='Review in Hive Lab')
        expect(review).to_have_attribute('data-hive-review',room)
        p.wait_for_timeout(400)
        check_controls(panel,'group approval')
        p.screenshot(path=output/'crew-member.png')
        inject_preview(p)
        panel.locator('[data-hive-preview]').click()
        panel.get_by_text('Full screen',exact=True).click()
        expect(panel.get_by_text('Exit full screen',exact=True)).to_be_visible()
        assert panel.evaluate('n=>document.fullscreenElement===n')
        expect(review).to_be_visible()
        expect(panel.locator('.hv-preview-dock')).to_contain_text('no new access')
        p.wait_for_timeout(400)
        check_controls(panel,'full screen group approval')
        p.screenshot(path=output/'preview-pending.png')
        review.click()
        expect(p.locator(':fullscreen')).to_have_count(0)
        assert p.evaluate("feedTrack.readyState==='ended'")
        print('PASS full screen review closed the synthetic preview before the original group card',flush=True)
        expect(entry).to_have_attribute('placeholder','Message Hive Lab')
        once=p.get_by_text('This conversation',exact=True).first
        expect(once).to_be_visible()
        expect(p.get_by_text('Deny',exact=True).first).to_be_visible()
        p.wait_for_timeout(450)
        assert self.events.empty() and not self.picture
        p.screenshot(path=output/'crew-consent.png')
        print('PASS member panel returned to original group consent without a grant or capture',flush=True)
        once.click()
        for _ in range(280):
            if self.finished.is_set() and self.acknowledged:break
            p.wait_for_timeout(100)
        assert self.finished.is_set() and self.acknowledged and self.picture
        assert not state()['computer']['bots'][desktop].get('apps')
        print('PASS Pstack Lead delegated to Desktop and HY received the approved image without permanent access',flush=True)
        if sys.platform=='win32':
            assert self.event=='FIXTURE_CLICKED '+self.receipt
            print('PASS group Desktop PTC click confirmed by the Win32 fixture',flush=True)
        elif self.x11_click:
            assert self.event=='FIXTURE_CLICKED '+self.receipt
            print('PASS X11 target received ButtonRelease-1 at (152,95), title receipt',self.receipt,flush=True)
        else:
            assert self.event=='TEST_UPDATE '+self.receipt
            print('PASS Xvfb test target changed its own title, no Linux click claimed',flush=True)
        expect(p.get_by_text(self.receipt,exact=True).first).to_be_visible(timeout=15000)
        print('PASS unique post-action title receipt matched the group reply and independent target event',flush=True)
        expect(p.get_by_text('Desktop finished its work',exact=True).first).to_be_visible(timeout=15000)
        expect(p.get_by_role('button',name='Desktop is waiting for your approval')).to_have_count(0)
        print('PASS Desktop completed the group task and no active approval remained',flush=True)
        p.wait_for_timeout(700)
        p.screenshot(path=output/'crew-reply.png')
        assert state()['computerLive']['bots'][desktop]['temporarySessions']==1
        assert api(p,'hive-clear-access',botId=desktop)
        assert not api(p,'hive-clear-access',botId=desktop)
        assert state()['computerLive']['bots'][desktop]['temporarySessions']==0
        if self.x11_click:
            api(p,'computer-set-level',botId=desktop,level='background')
        print('PASS group temporary access cleared once after task completion without turning off Computer Use',flush=True)
        btn.click()
        toggle.click()
        expect(btn).to_contain_text('Off')
        assert not state()['computer']['enabled'] and self.events.empty()


if __name__=='__main__':
    run_fixture(Crew,Routes)
