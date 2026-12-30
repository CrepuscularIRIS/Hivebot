"""Capture only the disposable window. Use the real picker and a local model endpoint."""
from pathlib import Path
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).parent))
from control_smoke import Control, run_fixture, api, expect

class WindowPoint(Control):
    preview_fixture=True

    def reply(self,req):
        for message in req.get('messages',[]):
            content=message.get('content')
            if message['role']=='user' and isinstance(content,list):
                for part in content:
                    if part.get('type')=='image_url':
                        self.images.append(part['image_url']['url'])

    def exercise(self,p,cdp,output):
        self.images=[]
        lead=api(p,'state',since=0)['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(900)
        p.bring_to_front()
        p.evaluate("""()=>{
          const media=navigator.mediaDevices
          const capture=media.getDisplayMedia.bind(media)
          window.pointTracks=[]
          media.getDisplayMedia=async options=>{
            if(options.audio!==false)throw Error('Unexpected audio request')
            const stream=await capture(options)
            pointTracks.push(...stream.getTracks())
            return stream
          }
        }""")
        pick=p.get_by_role('button',name='Point and ask',exact=True)
        source=p.locator('.hv-point-source')
        stage=p.locator('.hv-point-stage:not(.hv-point-source)')
        def open_window():
            pick.click()
            source.get_by_text('Choose a window',exact=True).click()
            if sys.platform=='linux':
                from guard import verify
                p.wait_for_timeout(750)
                verify()
                subprocess.run(['xdotool','key','--delay','95','End','Return'],check=True)
            expect(stage.locator('img')).to_be_visible(timeout=13000)
            assert stage.locator('img').evaluate('img=>img.naturalWidth>640')
            assert p.evaluate("pointTracks.length>0 && pointTracks.every(t=>t.kind==='video'&&t.readyState==='ended')")
        if sys.platform=='win32':
            (self.test_entry/'point-request').write_text('open',encoding='ascii')
        else:
            pick.click()
        expect(source).to_be_visible()
        if sys.platform=='win32':
            print('PASS native tray action opened source selection without capture',flush=True)
        p.wait_for_timeout(350)
        p.screenshot(path=output/'point-source.png')
        p.keyboard.press('Escape')
        expect(source).to_have_count(0)
        assert not p.evaluate('pointTracks.length')
        # Simulate a stream that arrives after cancellation. No desktop capture.
        p.evaluate("""()=>{
          const media=navigator.mediaDevices
          const original=media.getDisplayMedia
          media.getDisplayMedia=()=>{
            media.getDisplayMedia=original
            const stream=document.createElement('canvas').captureStream()
            window.latePointTrack=stream.getVideoTracks()[0]
            return new Promise(resolve=>{window.finishPointChoice=()=>resolve(stream)})
          }
        }""")
        pick.click()
        source.get_by_text('Choose a window',exact=True).click()
        expect(source).to_contain_text('Waiting for capture')
        source.get_by_text('Cancel',exact=True).click()
        expect(source).to_have_count(0)
        p.evaluate('()=>finishPointChoice()')
        p.wait_for_function("()=>latePointTrack.readyState==='ended'",timeout=3000)
        expect(stage).to_have_count(0)
        assert not p.evaluate('pointTracks.length')
        print('PASS cancelled pending window choice discarded the late track',flush=True)
        open_window()
        stage.locator('img').click()
        canvas=stage.locator('canvas')
        expect(canvas).to_be_visible()
        # Hold the real PNG callback until after the user cancels the review.
        canvas.evaluate("""c=>{
          const encode=c.toBlob.bind(c)
          c.toBlob=(done,type)=>encode(blob=>{window.finishOldCrop=()=>done(blob)},type)
        }""")
        stage.get_by_text('Add to draft').click()
        p.wait_for_function("()=>typeof window.finishOldCrop==='function'")
        stage.get_by_text('Cancel',exact=True).click()
        expect(stage).to_have_count(0)
        p.evaluate('()=>{window.finishOldCrop(); delete window.finishOldCrop}')
        p.wait_for_timeout(250)
        assert not self.images and not p.locator('.dsb-composer img[src^="blob:"]').count()
        print('PASS cancel before selection and during PNG export, no attachment or image request',flush=True)
        open_window()
        stage.locator('img').click()
        canvas=stage.locator('canvas')
        expect(canvas).to_be_visible()
        assert canvas.evaluate("""c=>{
          const ctx=c.getContext('2d')
          const [r,g,b]=ctx.getImageData(c.width*0.25,c.height*0.6,1,1).data
          return r>180 && g<80 && b<80 && c.width===640 && c.height<=360
        }""")
        approved=canvas.evaluate("c=>c.toDataURL('image/png')")
        assert p.evaluate('pointTracks.length===2')
        p.wait_for_timeout(350)
        p.screenshot(path=output/'point-window.png')
        stage.get_by_text('Add to draft',exact=True).click()
        expect(stage).to_have_count(0)
        p.wait_for_timeout(950)
        assert not self.images
        print('PASS two real video tracks ended before review, red window in crop, draft unsent',flush=True)
        entry=p.locator('.dsb-composer textarea')
        entry.fill('Which colour is marked in this local fixture?')
        entry.press('Enter')
        # The Chief may have already greeted us with the same fixture reply.
        for _ in range(220):
            if self.images:break
            p.wait_for_timeout(100)
        expect(p.get_by_text('Ready.',exact=True).last).to_be_visible(timeout=22000)
        assert len(self.images)==1, len(self.images)
        assert self.images[0]==approved, 'Model did not receive exactly the reviewed PNG'
        assert not api(p,'state',since=0)['computer']['enabled']
        print('PASS explicit send delivered exactly one reviewed PNG to loopback with Computer Use off',flush=True)

if __name__=='__main__':
    run_fixture(WindowPoint)
