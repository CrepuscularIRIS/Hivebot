"""Real DS Bot + DSH approval and driver path against this process's own test child."""
import os
import sys
from pathlib import Path
import subprocess
import json
import time
import tempfile
import shutil
from threading import Thread
import queue
from playwright.sync_api import expect
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, execute, api

# Match the actual labels in both shipping walkthroughs. Do not silently
# fall back to English if the Chinese dictionary fails to load.
ZH={
    'Test guide':'验证方法',
    'Copy task':'复制任务',
    'Inspect only':'仅查看',
    'Cancel selection':'取消选择',
    'Direct chat':'私聊任务',
    'Group delegation':'群聊派工',
    'Copied':'已复制',
    'Off':'关',
    'Ready':'就绪',
    'Let Bots use the computer':'允许 Bot 使用电脑',
    'Deny':'拒绝',
    'Message Desktop':'给 Desktop 发消息',
    'This conversation':'本次会话',
    'Always':'一直允许',
    'Full access':'完全权限',
    '1 conversation':'1 个会话',
    'Full screen':'全屏',
    'Exit full screen':'退出全屏',
    'Stop preview':'结束预览',
    'Take over the computer':'我来操作',
    'Hand back':'交还',
    'You have the computer':'你在操作',
    'Stop Bot tasks':'停止成员任务',
    'Computer access off for this Bot':'此成员的电脑访问已关闭',
    'Permissions':'操控权限',
    'temporary Windows app access':'Windows 应用的临时授权',
    'Start desktop':'启动桌面',
    'Stop desktop':'停止桌面',
    'Stop now':'确认停止',
}

def ui(label):
    return ZH[label] if '--zh' in sys.argv else label

def check_pair(buttons,name,stage):
    # Playwright click() scrolls the button into view. Test actual reachability
    # first, including clipping by the drawer and overlap with a video layer.
    result=buttons.evaluate_all("""buttons=>{
      const hits=buttons.map(button=>{
        const {left,right,top,bottom,width,height}=button.getBoundingClientRect()
        return {top:Math.round(top),bottom:Math.round(bottom),reachable:
          width>12 && height>12 && left>=0 && top>=0 && right<=innerWidth && bottom<=innerHeight && !button.disabled &&
          [left+6,right-6].every(x=>[top+6,bottom-6].every(y=>button.contains(document.elementFromPoint(x,y))))}
      })
      return {size:[innerWidth,innerHeight],hits}
    }""")
    assert len(result['hits'])==2 and all(b['reachable'] for b in result['hits']), (stage,result)
    print('PASS',name,'buttons reachable without scrolling',stage,result,flush=True)

def check_preview(panel,stage):
    expect(panel.locator('.hv-window')).to_have_attribute('data-view','live')
    buttons=panel.get_by_text(ui('Stop preview'),exact=True)
    for label in [ui('Full screen'),ui('Exit full screen')]:
        buttons=buttons.or_(panel.get_by_text(label,exact=True))
    check_pair(buttons,'preview',stage)

def check_controls(panel,stage):
    check_pair(panel.locator('.bt-cview-actions button'),'control',stage)
    if panel.locator('.hv-window[data-view=live]').count():
        check_preview(panel,stage)

def inject_preview(p):
    # A fixed canvas keeps the runner's desktop out of the recording.
    # The independent native-media job checks actual single-window capture.
    # The Bot and the original DS Bot takeover/handback path are not mocked.
    p.evaluate("""() => {
      navigator.mediaDevices.getDisplayMedia=async options=>{
        if(options.audio!==false)throw Error('unexpected audio request')
        const canvas=document.createElement('canvas')
        canvas.width=840
        canvas.height=455
        const ctx=canvas.getContext('2d')
        const media=canvas.captureStream(10)
        const track=window.feedTrack=media.getVideoTracks()[0]
        let frame=0
        const paint=()=>{
          if(track.readyState==='ended')return
          ctx.fillStyle='#19293e'
          ctx.fillRect(0,0,840,455)
          ctx.fillStyle='#b6c6dd'
          ctx.font='20px sans-serif'
          ctx.fillText('Hivebot  /  Synthetic preview',50,65)
          ctx.fillStyle='white'
          ctx.font='40px sans-serif'
          ctx.fillText('Desktop',50,216)
          ctx.fillStyle='#81c6b0'
          ctx.fillRect(50,263,740,2)
          ctx.fillText('Frame '+(++frame),50,333)
          setTimeout(paint,100)
        }
        paint()
        return media
      }
    }""")

def check_cancelled_selection(p,panel):
    # No OS picker or desktop capture. Resolve the first selection only after
    # a second preview is live, simulating slow getDisplayMedia completion.
    p.evaluate("""() => {
      window.originalPicker=navigator.mediaDevices.getDisplayMedia
      window.releaseSelection=undefined
      navigator.mediaDevices.getDisplayMedia=async options=>{
        if(options.audio!==false)throw Error('unexpected audio')
        const canvas=document.createElement('canvas')
        canvas.width=100
        canvas.height=50
        const media=canvas.captureStream(5)
        canvas.getContext('2d').fillRect(0,0,100,50)
        if(!window.releaseSelection){
          window.delayedTrack=media.getVideoTracks()[0]
          await new Promise(resolve=>{window.releaseSelection=resolve})
        }
        return media
      }
    }""")
    try:
        window=panel.locator('.hv-window')
        window.locator('[data-hive-preview]').click()
        expect(window).to_have_attribute('data-view','pending')
        window.get_by_role('button',name=ui('Cancel selection'),exact=True).click()
        expect(window).to_have_attribute('data-view','idle')
        window.locator('[data-hive-preview]').click()
        expect(window).to_have_attribute('data-view','live')
        assert window.locator('video').evaluate("v=>(window.secondTrack=v.srcObject.getVideoTracks()[0]).readyState==='live'")
        p.evaluate('()=>releaseSelection()')
        p.wait_for_function("()=>delayedTrack.readyState==='ended'")
        assert window.locator('video').evaluate("v=>v.srcObject.getVideoTracks()[0]===secondTrack&&secondTrack.readyState==='live'")
        panel.get_by_text(ui('Stop preview'),exact=True).click()
        expect(window).to_have_attribute('data-view','idle')
        assert p.evaluate("secondTrack.readyState==='ended'")
        print('PASS cancelled picker discarded late capture and kept the new window preview',flush=True)
    finally:
        p.evaluate("""()=>{
          navigator.mediaDevices.getDisplayMedia=window.originalPicker
          window.releaseSelection?.()
          window.delayedTrack?.stop()
          window.secondTrack?.stop()
          for(const key of ['originalPicker','releaseSelection','delayedTrack','secondTrack'])delete window[key]
        }""")

class Control(Team):
    def __init__(self,target,child,events):
        self.target=target
        self.child=child
        self.events=events
        self.sequence=[]
        self.completed=[]
        self.seen_images=0
        self.clicked=False
        self.suppressed=set()
        self.probe=''

    def prepare(self,home,env):
        super().prepare(home,env)
        if sys.platform!='win32':return
        if os.getenv('GITHUB_ACTIONS')!='true' or os.getenv('HIVE_TEST_ENVIRONMENT')!='github-hosted':
            raise RuntimeError('Window capture requires the disposable hosted fixture')
        assert self.child.poll() is None and self.target['pid']==self.child.pid
        # Boot the installed main module unmodified. Only the menu choice is
        # scripted. No capture hook or scripted selector ships in the ZIP.
        self.test_entry=home/'picker'
        self.test_entry.mkdir()
        manifest=json.loads((self.app/'package.json').read_text(encoding='utf8'))
        original=(self.app/manifest['main']).resolve()
        assert original.is_file()
        manifest['main']='entry.mjs'
        (self.test_entry/'package.json').write_text(json.dumps(manifest),encoding='utf8')
        (self.test_entry/'entry.mjs').write_text(
            "import './picker.mjs'\nimport "+json.dumps(original.as_uri())+"\n",encoding='utf8')
        (self.test_entry/'picker.json').write_text(json.dumps(
            dict(fixture=f'Hivebot preview {self.child.pid}',root=str(self.app))),encoding='utf8')
        shutil.copyfile(Path(__file__).with_name('hosted-picker.mjs'),self.test_entry/'picker.mjs')

    def reply(self,req):
        if not req.get('tools') or not self.sequence:return None
        assert self.child.poll() is None
        history=json.dumps(req['messages'])
        if self.prompt not in history:return None
        last=req['messages'][-1]
        content=last.get('content')
        if last.get('role')=='user' and isinstance(content,list) and any(x.get('type')=='image_url' for x in content):
            self.seen_images+=1
        if self.probe:
            available={t['function']['name'] for t in req['tools']}
            name='cua_driver_native__get_window_state'
            report=next((m for m in reversed(req['messages']) if m.get('role')=='tool'),{})
            if self.sequence[0]=='probe' and name in available:
                self.sequence.pop(0)
                return name,dict(self.target,include_screenshot=True)
            reason=str(report.get('content','')).lower()
            if name not in available or ('user is operating' in reason or 'hand it back' in reason
                                     or 'turned off' in reason or 'disabled' in reason):
                self.suppressed.add(self.probe)
            else:
                print('Unexpected control response while blocked',self.probe,flush=True)
            self.sequence.clear()
            self.completed.append(self.prompt)
            return None
        if self.clicked and self.sequence==['done']:
            report=next((m for m in reversed(req['messages']) if m.get('role')=='tool'),{})
            value=report.get('content')
            if isinstance(value,str) and 'base64' not in value.lower() and 'image_url' not in value.lower():
                print('Fixture click reply:',json.dumps(value[:400]),flush=True)
        if last.get('role')=='tool':
            # Only diagnostics for our synthetic process, no window lists or image data.
            result=str(content).lower()
            if 'did not allow' in result: print('PASS tool reported user denial',flush=True)
            if 'unknown' in result: print('Tool result contained unknown target',flush=True)
        step=self.sequence.pop(0)
        if step=='done':
            self.completed.append(self.prompt)
            return None
        name='cua_driver_native__'+step
        assert name in {t['function']['name'] for t in req['tools']}, name
        print('MODEL',step,flush=True)
        if step=='list_windows':return name,dict(pid=self.child.pid)
        if step=='get_window_state':return name,dict(self.target,include_screenshot=True,include_accessibility_tree=True)
        assert step=='click' and not self.clicked and self.seen_images
        self.clicked=True
        return name,dict(self.target,x=152,y=95,delivery_mode='background')

    def exercise(self,p,cdp,output):
        if '--zh' in sys.argv:
            # DS Bot's language preference, only in the disposable profile.
            p.evaluate("localStorage.setItem('ds-bot:language','zh')")
            p.reload()
            expect(p.locator('html')).to_have_attribute('lang','zh')
            expect(p.locator('.hv-tabs[data-placement=sidebar]')).to_contain_text('聊天动态电脑')
            print('PASS Chinese navigation in the isolated member replay',flush=True)
        def state():return api(p,'state',since=0)
        lead=state()['bots'][0]['id']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(900)
        api(p,'create-bot',name='Desktop',role='Test fixture',model='litellm/ui-replay',greet=False)
        p.wait_for_timeout(1000)
        desktop=next(b['id'] for b in state()['bots'] if b['name']=='Desktop')
        btn=p.locator('.hv-computer')
        expect(btn).to_contain_text(ui('Off'))
        btn.click()
        toggle=p.get_by_label(ui('Let Bots use the computer'),exact=True).first
        expect(toggle).not_to_be_checked()
        p.wait_for_timeout(600)
        p.screenshot(path=output/'permissions.png')
        toggle.click()
        expect(btn).to_contain_text(ui('Ready'), timeout=18000)
        assert state()['computer']['provider']['name']=='cua-driver-native'
        p.keyboard.press('Escape')
        p.wait_for_timeout(500)
        def send(prompt,*steps):
            self.prompt=prompt
            self.sequence=['list_windows','get_window_state',*steps,'done']
            entry=p.locator('.dsb-composer textarea')
            entry.fill(prompt)
            entry.press('Enter')
        def wait():
            for _ in range(220):
                if self.prompt in self.completed:break
                p.wait_for_timeout(100)
            assert self.prompt in self.completed, self.sequence
            p.locator('.bt-typing').first.wait_for(state='hidden',timeout=12000)
            p.wait_for_timeout(550)
        def blocked(stage):
            self.probe=stage
            self.prompt='Inspect the test window while '+stage+'.'
            self.sequence=['probe','done']
            before=self.seen_images
            entry=p.locator('.dsb-composer textarea')
            entry.fill(self.prompt)
            entry.press('Enter')
            wait()
            assert stage in self.suppressed and before==self.seen_images
            print('PASS no window access during '+stage,flush=True)
        send('Inspect the fixture for a denial.')
        deny=p.get_by_text(ui('Deny'),exact=True).first
        expect(deny).to_be_visible(timeout=18000)
        expect(p.get_by_role('button',name=ui('Full access'),exact=True)).to_be_visible()
        p.screenshot(path=output/'denial.png')
        deny.click()
        wait()
        assert self.seen_images==0 and self.events.empty()
        print('PASS denial produced no screenshot and no click',flush=True)
        # Deny is conversation-scoped. Keep Chief denied and use the separate
        # Desktop member, still at the default background level, for approval.
        p.locator('.bt-row').filter(has_text='Desktop').first.click()
        expect(p.locator('.dsb-composer textarea')).to_have_attribute('placeholder',ui('Message Desktop'))
        assert state()['computer']['bots'][desktop]['level']=='background'
        do_click=sys.platform=='win32' or '--x11-delivery' in sys.argv
        send('Inspect the authorized fixture.',*(['click'] if do_click else []))
        once=p.get_by_text(ui('This conversation'),exact=True).first
        expect(once).to_be_visible(timeout=18000)
        assert 'bt-q-submit' in once.get_attribute('class').split()
        assert 'bt-q-btn' in p.get_by_text(ui('Always'),exact=True).first.get_attribute('class').split()
        once.click()
        wait()
        assert self.seen_images
        if do_click:
            try: event=self.events.get(timeout=5)
            except queue.Empty:
                raise AssertionError('No action confirmed by the test window. Do not retry automatically.') from None
            assert event=='FIXTURE_CLICKED'
            print('PASS approved Bot click received by fixture',sys.platform,flush=True)
        assert not state()['computer']['bots'][desktop].get('apps')
        print('PASS approved image with no permanent grant',flush=True)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.locator('[data-hive-open=computer]').click()
        panel=p.locator('[data-hive-panel]')
        expect(panel).to_have_attribute('data-hive-panel',desktop)
        temporary=panel.locator('[data-hive-clear-access]')
        expect(temporary).to_have_attribute('data-hive-clear-access',desktop)
        expect(panel.locator('.hv-session-access')).to_contain_text(ui('1 conversation'))
        viewport=p.context.new_cdp_session(p)
        def resize(height):
            viewport.send('Emulation.setDeviceMetricsOverride',dict(width=1024,height=height,deviceScaleFactor=1,mobile=False))
            p.wait_for_timeout(400)
        resize(720)
        p.wait_for_timeout(350)
        p.screenshot(path=output/'access-member.png')
        check_controls(panel,'temporary grant')
        before=state()['computer']
        finished=list(self.completed)
        panel.get_by_role('button',name=ui('Test guide')).click()
        guide=p.locator('.hv-practice')
        pid=guide.locator('input')
        copy=guide.get_by_role('button',name=ui('Copy task'),exact=True)
        for invalid in ['0','Hivebot Check 55 | HIVE-543210','12 do something else','4294967296']:
            pid.fill(invalid)
            expect(copy).to_be_disabled()
            expect(guide.locator('textarea')).to_have_count(0)
        pid.fill('Hivebot Check 31415')
        request=guide.locator('textarea').input_value()
        assert 'Hivebot Check 31415' in request and 'Verify' in request and 'window_id' in request
        inspect=guide.get_by_role('button',name=ui('Inspect only'),exact=True)
        direct=guide.get_by_role('button',name=ui('Direct chat'),exact=True)
        group=guide.get_by_role('button',name=ui('Group delegation'),exact=True)
        expect(inspect).to_be_disabled()
        expect(guide.locator('[data-hive-inspect-blocked]')).to_be_visible()
        assert state()['computerLive']['bots'][desktop]['temporarySessions']==1
        print('PASS existing grant blocked the refusal exercise without changing access',flush=True)
        expect(direct).to_have_attribute('aria-pressed','true')
        assert 'Lead' not in request
        # Observe exactly what the button attempts to copy, without touching
        # the OS clipboard. Never paste or submit the generated task.
        p.evaluate("""() => Object.defineProperty(navigator,'clipboard',{
            configurable:true,value:{writeText:async value=>{window.practiceCopy=value}}})""")
        try:
            copy.click()
            expect(guide.get_by_role('button',name=ui('Copied'),exact=True)).to_be_visible()
            assert p.evaluate('window.practiceCopy')==request
            resize(510)
            group.click()
            expect(copy).to_be_enabled()
            expect(group).to_have_attribute('aria-pressed','true')
            delegated=guide.locator('textarea').input_value()
            assert 'Lead' in delegated and 'Desktop' in delegated and delegated.endswith(request)
            # Playwright's click would scroll a hidden button into view. Measure
            # the actual pointer target before allowing it to do that.
            expect(guide.locator('textarea')).to_be_in_viewport(ratio=0.95)
            for action in guide.locator('.hv-paper-actions button').all():
                assert action.evaluate("""b=>{
                    const r=b.getBoundingClientRect()
                    return r.top>=0&&r.bottom<=innerHeight&&
                      b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
                }"""), 'Practice action clipped at 1024x510'
            p.screenshot(path=output/'practice-short.png')
            copy.click()
            expect(guide.get_by_role('button',name=ui('Copied'),exact=True)).to_be_visible()
            assert p.evaluate('window.practiceCopy')==delegated
            resize(720)
            p.screenshot(path=output/'practice-group.png')
            direct.click()
            expect(guide.locator('textarea')).to_have_value(request)
            expect(copy).to_be_enabled()
            print('PASS 1024x510 practice controls, direct and group tasks switch without sending',flush=True)
            p.wait_for_timeout(350)
            p.screenshot(path=output/'practice-guide.png')
        finally:
            p.evaluate('()=>{delete navigator.clipboard;delete window.practiceCopy}')
        p.keyboard.press('Escape')
        expect(guide).to_have_count(0)
        expect(panel).to_be_visible()
        expect(p.locator('.dsb-composer textarea')).to_have_value('')
        assert state()['computer']==before and self.completed==finished
        print('PASS guide rejected invalid targets, copied only the reviewed task to a stub and left permissions unchanged',flush=True)
        if '--zh' in sys.argv:
            expect(panel.locator('span.hv-provider')).to_have_text('就绪 · 后台操作')
            expect(temporary).to_have_text('清除')
            print('PASS 就绪 · 后台操作, 本次会话, 一直允许, 完全权限 and 清除',flush=True)
        # Repeated approvals must not accumulate preview controls beside the desk entry.
        expect(panel.locator(".hv-window")).to_have_count(1)
        check_cancelled_selection(p,panel)
        live_preview=sys.platform=='win32' or (sys.platform=='linux' and '--live-preview' in sys.argv)
        if not live_preview:inject_preview(p)
        window=panel.locator('.hv-window')
        def choose():
            window.locator('[data-hive-preview]').click()
            if not live_preview:return
            if sys.platform=='linux':
                # Only our test window and Electron exist on this private Xvfb.
                from guard import verify
                p.wait_for_timeout(800)
                verify()
                subprocess.run(['xdotool','key','--delay','95','End','Return'],check=True)
        def preview():
            choose()
            expect(window).to_have_attribute('data-view','live',timeout=10000)
            assert window.locator('video').evaluate("""v=>{
              window.feedTrack=v.srcObject.getVideoTracks()[0]
              return feedTrack.readyState==='live' && v.srcObject.getTracks().length===1
            }""")
        def pixel(channel):
            p.wait_for_function("""channel=>{
              const v=document.querySelector('.hv-window video')
              if (!v.videoWidth) return false
              const ctx=document.createElement('canvas').getContext('2d')
              ctx.drawImage(v,v.videoWidth/4,v.videoHeight/3,4,4,0,0,1,1)
              const rgb=ctx.getImageData(0,0,1,1).data
              return rgb[channel]>200 && rgb[2-channel]<50
            }""",arg=channel,timeout=6000)
        expand=panel.get_by_text(ui('Full screen'),exact=True)
        collapse=panel.get_by_text(ui('Exit full screen'),exact=True)
        # Hold playback, not capture. Releasing a late play() must never
        # reactivate an ended preview or disturb the next stream.
        video=window.locator('video')
        video.evaluate("v=>{v.play=()=>new Promise(resolve=>{window.releasePlay=resolve})}")
        choose()
        expect(window).to_have_attribute('data-view','starting')
        expect(expand).to_be_disabled()
        expect(panel.get_by_text(ui('Stop preview'),exact=True)).to_be_enabled()
        p.screenshot(path=output/'preview-starting.png')
        assert video.evaluate("v=>(window.stalled=v.srcObject.getVideoTracks()[0]).readyState==='live'")
        panel.get_by_text(ui('Stop preview'),exact=True).click()
        expect(window).to_have_attribute('data-view','idle')
        assert video.evaluate("v=>{delete v.play;return !v.srcObject && stalled.readyState==='ended'}")
        preview()
        p.evaluate('()=>releasePlay()')
        expect(window).to_have_attribute('data-view','live')
        assert p.evaluate("feedTrack!==stalled && feedTrack.readyState==='live'")
        if live_preview:pixel(0)
        print('PASS stopped capture before first frame and ignored late playback after retry',flush=True)
        expect(expand).to_be_visible()
        resize(540)
        panel.locator('.hv-panel-scroll').evaluate('node=>node.scrollTop=0')
        p.screenshot(path=output/'short-live.png')
        check_preview(panel,'shortest preview')
        resize(600)
        drawer=panel.locator('.hv-panel-scroll')
        drawer.evaluate('node=>node.scrollTop=0')
        p.wait_for_timeout(200)
        p.screenshot(path=output/'compact-live.png')
        check_controls(panel,'short preview')
        assert drawer.evaluate('node=>{node.scrollTop=node.scrollHeight;return node.scrollTop>0}')
        p.wait_for_timeout(300)
        check_controls(panel,'end of history')
        panel.get_by_text(ui('Take over the computer'),exact=True).click()
        handback=panel.get_by_text(ui('Hand back'),exact=True)
        expect(handback).to_be_visible()
        check_controls(panel,'short handoff')
        assert drawer.evaluate('node=>node.scrollTop>0') and p.evaluate("feedTrack.readyState==='live'")
        p.screenshot(path=output/'compact-handoff.png')
        if live_preview:
            if sys.platform=='win32':
                self.marker.touch()
            else:
                self.child.stdin.write('blue\n')
                self.child.stdin.flush()
            pixel(2)
            assert p.evaluate("feedTrack===document.querySelector('.hv-window video').srcObject.getVideoTracks()[0]")
            window.locator('video').scroll_into_view_if_needed()
            p.screenshot(path=output/'compact-blue.png')
            print('PASS actual target changed red to blue on same track during manual takeover',flush=True)
        handback.click()
        expect(panel.get_by_text(ui('Take over the computer'),exact=True)).to_be_visible()
        drawer.evaluate('node=>node.scrollTop=0')
        viewport.send('Emulation.clearDeviceMetricsOverride')
        p.wait_for_timeout(450)
        expand.click()
        expect(collapse).to_be_visible()
        assert panel.evaluate('n=>document.fullscreenElement===n')
        expect(panel.locator('.bt-cview-shot')).not_to_be_visible()
        expect(panel.locator('.bt-cview-actions')).to_have_count(1)
        assert p.evaluate("feedTrack.readyState==='live'")
        stop_bot=panel.get_by_text(ui('Stop Bot tasks'),exact=True)
        expect(stop_bot).to_have_attribute('data-hive-stop-bot',desktop)
        take=panel.get_by_text(ui('Take over the computer'),exact=True)
        take.click()
        back=panel.get_by_text(ui('Hand back'),exact=True)
        expect(back).to_be_visible()
        check_controls(panel,'handoff')
        expect(panel.locator('span.hv-provider')).to_have_attribute('data-ready','false')
        expect(panel.locator('span.hv-provider')).to_have_text(ui('You have the computer'))
        assert panel.evaluate('n=>document.fullscreenElement===n')
        p.wait_for_timeout(360)
        assert panel.evaluate('n=>n.scrollHeight<=n.clientHeight+2'),panel.evaluate('n=>[n.scrollHeight,n.clientHeight]')
        p.screenshot(path=output/'preview-taken.png')
        collapse.click()
        expect(expand).to_be_visible()
        expect(back).to_be_visible()
        assert p.evaluate("feedTrack.readyState==='live' && !document.fullscreenElement")
        p.screenshot(path=output/'takeover.png')
        blocked('takeover')
        expand.click()
        expect(collapse).to_be_visible()
        back.click()
        expect(take).to_be_visible()
        expect(panel.locator('span.hv-provider')).to_have_attribute('data-ready','true')
        assert panel.evaluate('n=>document.fullscreenElement===n')
        check_preview(panel,'handed back')
        p.screenshot(path=output/'preview-returned.png')
        panel.get_by_text(ui('Stop preview'),exact=True).click()
        expect(window).to_have_attribute('data-view','idle')
        expect(window.locator('[data-hive-preview]')).to_be_visible()
        expect(p.locator(':fullscreen')).to_have_count(0)
        assert p.evaluate("feedTrack.readyState==='ended'")
        expect(take).to_be_visible()
        assert state()['computer']['enabled']
        print('PASS','live' if live_preview else 'synthetic','preview, real full screen takeover, handback and stop preview without changing CU permission',flush=True)
        self.probe=''
        before=self.seen_images
        send('Check the same application after handback.')
        wait()
        assert self.seen_images>before
        print('PASS This conversation still applies after temporary takeover and handback',flush=True)
        def reapprove(reason):
            before=self.seen_images
            send('Read the test window after '+reason+'.')
            expect(once).to_be_visible(timeout=18000)
            assert self.seen_images==before and self.events.empty()
            once.click()
            wait()
            assert self.seen_images>before
            assert not state()['computer']['bots'][desktop].get('apps')
            print('PASS new app approval required after '+reason, flush=True)

        # A second member holds a separate session grant on the same target.
        api(p,'create-bot',name='Observer',role='Read the test fixture only',model='litellm/ui-replay',greet=False)
        observer=next(b['id'] for b in state()['bots'] if b['name']=='Observer')
        def observe(label,approve):
            self.prompt='Observe the test fixture '+label+'.'
            self.sequence=['list_windows','get_window_state','done']
            before=self.seen_images
            api(p,'send',sessionId=observer,text=self.prompt,requestId='observe-'+label)
            if approve:
                for _ in range(180):
                    asks=[q for q in state()['computerLive']['asks'].values() if q['botId']==observer]
                    if asks:break
                    p.wait_for_timeout(100)
                assert len(asks)==1 and self.seen_images==before
                assert api(p,'computer-app-answer',id=asks[0]['id'],answer='once')
            wait()
            assert self.seen_images>before
        observe('before',True)
        def scopes():
            live=state()['computerLive']['bots']
            return [live[id].get('temporarySessions',0) for id in [desktop,observer]]
        assert scopes()==[1,1]
        preview()
        if live_preview:pixel(2)
        expand.click()
        expect(collapse).to_be_visible()
        p.screenshot(path=output/'access-full.png')
        temporary.click()
        expect(temporary).to_have_count(0)
        assert scopes()==[0,1]
        assert p.evaluate("feedTrack.readyState==='live' && !!document.fullscreenElement")
        panel.get_by_text(ui('Stop preview'),exact=True).click()
        expect(p.locator(':fullscreen')).to_have_count(0)
        assert state()['computer']['bots'][desktop]['level']=='background'
        # Desktop no longer holds a grant. Observer's independent session
        # must neither block the guide nor be implicitly cleared by it.
        panel.get_by_role('button',name=ui('Test guide')).click()
        expect(inspect).to_be_enabled()
        expect(guide.locator('[data-hive-inspect-blocked]')).to_have_count(0)
        inspect.click()
        pid.fill('Hivebot Check 31415')
        inspection=guide.locator('textarea').input_value()
        assert 'Hivebot Check 31415' in inspection and 'Verify' not in inspection and 'Lead' not in inspection
        p.evaluate("""() => Object.defineProperty(navigator,'clipboard',{
            configurable:true,value:{writeText:async value=>{window.practiceCopy=value}}})""")
        try:
            copy.click()
            expect(guide.get_by_role('button',name=ui('Copied'),exact=True)).to_be_visible()
            assert p.evaluate('window.practiceCopy')==inspection
        finally:
            p.evaluate('()=>{delete navigator.clipboard;delete window.practiceCopy}')
        p.keyboard.press('Escape')
        expect(guide).to_have_count(0)
        assert scopes()==[0,1] and self.events.empty()
        print('PASS inspect-only private practice request after revocation has no Verify step or group delegation',flush=True)
        observe('after',False)
        reapprove('clearing only Desktop temporary access')
        assert scopes()==[1,1] and self.events.empty()
        print('PASS cleared Desktop only in full screen, Observer retained access to the same window, Desktop required a new approval',flush=True)
        if sys.platform=='linux' and '--guest-switch' in sys.argv:
            panel.locator('.hv-seat-entry button').click()
            guest=p.locator('.hv-seat')
            expect(guest).to_contain_text(ui('temporary Windows app access'))
            guest.get_by_role('button',name=ui('Start desktop')).click()
            expect(guest.locator('.hv-seat-view')).to_be_visible(timeout=28000)
            assert scopes()==[0,1]
            guest.get_by_role('button',name=ui('Stop desktop')).click()
            guest.get_by_role('button',name=ui('Stop now')).click()
            expect(guest).to_contain_text(ui('Start desktop'))
            p.keyboard.press('Escape')
            expect(guest).to_have_count(0)
            assert scopes()==[0,1]
            reapprove('isolated guest start and stop')
            print('PASS guest switch retired the old grant, Observer kept its own, closing the guest did not restore the grant',flush=True)
        api(p,'computer-set-level',botId=desktop,level='off')
        expect(panel.locator('span.hv-provider')).to_have_text(ui('Computer access off for this Bot'))
        api(p,'computer-set-level',botId=desktop,level='background')
        expect(panel.locator('span.hv-provider')).to_have_attribute('data-ready','true')
        reapprove('member off and on')
        api(p,'computer-set-enabled',enabled=False)
        expect(btn).to_contain_text(ui('Off'))
        api(p,'computer-set-enabled',enabled=True)
        expect(btn).to_contain_text(ui('Ready'),timeout=18000)
        reapprove('global off and on')

        def stopped(response):
            return response.url.endswith('/api/bot') and response.request.method=='POST' and response.request.post_data_json.get('endpoint')=='computer-stop'
        with p.expect_response(stopped) as response:
            stop_bot.click()
        assert response.value.json()['ok']
        before=self.seen_images
        send('Stop this read before approval.')
        expect(panel.locator('[data-hive-review]')).to_be_visible(timeout=18000)
        check_controls(panel,'pending approval')
        preview()
        if live_preview:pixel(2)
        check_preview(panel,'pending approval')
        expand.click()
        expect(collapse).to_be_visible()
        stop_bot.click()
        expect(panel.locator('[data-hive-review]')).to_have_count(0)
        expect(panel.locator('span.hv-provider')).to_have_attribute('data-ready','true')
        expect(p.locator('.bt-typing').first).not_to_be_visible(timeout=12000)
        assert p.evaluate("feedTrack.readyState==='live' && !!document.fullscreenElement")
        assert before==self.seen_images and self.events.empty()
        print('PASS stop selected Bot cancelled pending approval, no image or click, preview retained',flush=True)
        panel.get_by_text(ui('Permissions'),exact=True).click()
        expect(p.locator(':fullscreen')).to_have_count(0)
        assert p.evaluate("feedTrack.readyState==='ended'")
        print('PASS opening Permissions from full screen released the stream',flush=True)
        toggle.click()
        expect(btn).to_contain_text(ui('Off'))
        assert not state()['computer']['enabled']
        p.keyboard.press('Escape')
        blocked('global revocation')
        print('PASS selected Bot takeover, handback and global revocation',flush=True)

def run_fixture(scenario=Control,handler=None):
    with tempfile.TemporaryDirectory(prefix='Hivebot fixture ') as folder:
        _run_fixture(scenario,handler,Path(folder)/'blue')

def _run_fixture(scenario,handler,marker):
    manager=None
    env=None
    if sys.platform=='win32':
        if os.getenv('GITHUB_ACTIONS')!='true' or os.getenv('HIVE_TEST_ENVIRONMENT')!='github-hosted':
            raise RuntimeError('Windows control fixture requires a dedicated hosted runner')
        command=['powershell.exe','-NoProfile','-NonInteractive','-STA','-File',str(Path(__file__).with_name('fixture-standard.ps1'))]
        if getattr(scenario,'practice_window',False):
            from native import practice_command
            command,env=practice_command()
        if scenario is Control or getattr(scenario,'preview_fixture',False):
            env=dict(os.environ,HIVE_PREVIEW_MARKER=str(marker))
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
        from guard import verify
        verify()
        command=[sys.executable,'-IB','-c',"""import tkinter as tk,os,sys
win=tk.Tk()
win.title('HivebotFixture')
win.geometry('810x210+0+0' if os.getenv('HIVE_POINT_FIXTURE')=='1' else '360x210+0+0')
win.attributes('-topmost',True)
win.configure(background='red')
def change_color(stream,event):
    action=stream.readline().strip()
    if action=='blue':win.configure(background='blue')
    if action=='receipt':
        import secrets
        code='HIVE-%06d'%secrets.randbelow(1000000)
        win.title('HivebotFixture | '+code)
        win.update_idletasks()
        print('TEST_UPDATE',code,flush=True)
win.tk.createfilehandler(sys.stdin,tk.READABLE,change_color)
def clicked(event):
    win.configure(background='blue')
    if os.getenv('HIVE_TEST_X11_RECEIPT')=='1':
        import secrets
        if (event.x,event.y)!=(152,95):
            print('UNEXPECTED_CLICK',event.x,event.y,flush=True)
            return
        code='HIVE-%06d'%secrets.randbelow(1000000)
        win.title('HivebotFixture | '+code)
        win.update_idletasks()
        print('FIXTURE_CLICKED',code,flush=True)
        return
    print('FIXTURE_CLICKED',flush=True)
win.bind('<ButtonRelease-1>',clicked)
win.update()
print('FIXTURE_READY',os.getpid(),int(win.frame(),16),flush=True)
win.mainloop()"""]
        if getattr(scenario,'x11_click',False):
            env=dict(os.environ,HIVE_TEST_X11_RECEIPT='1')
    if getattr(scenario,'preview_fixture',False):
        env=dict(env or os.environ,HIVE_POINT_FIXTURE='1')
    events=queue.Queue()
    child=subprocess.Popen(command,stdout=subprocess.PIPE,stdin=subprocess.PIPE if sys.platform=='linux' else None,text=True,env=env)
    Thread(target=lambda:[events.put(line.strip()) for line in child.stdout],daemon=True).start()
    try:
        _,pid,wid=events.get(timeout=15).split()
        assert int(pid)==child.pid and int(wid)>0
        if sys.platform=='linux':
            verify()
            wid=subprocess.check_output(['xdotool','search','--onlyvisible','--name','^HivebotFixture$'],text=True).strip()
            assert wid.isdigit()
            subprocess.run(['xprop','-id',wid,'-f','_NET_WM_PID','32c','-set','_NET_WM_PID',pid],check=True)
            wm=Path(shutil.which('fluxbox'))
            manager=subprocess.Popen([wm],env=dict(os.environ,LD_LIBRARY_PATH=str(wm.parent.parent/'lib/x86_64-linux-gnu')),
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        test=scenario(dict(pid=int(pid),window_id=int(wid)),child,events)
        test.marker=marker
        if handler:execute(test,handler)
        else:execute(test)
    finally:
        child.terminate()
        child.wait(timeout=6)
        if manager:
            manager.terminate()
            try:manager.wait(timeout=5)
            except subprocess.TimeoutExpired:
                manager.kill()
                manager.wait(timeout=5)

if __name__=='__main__':run_fixture()
