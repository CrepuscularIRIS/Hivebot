"""Audio pipeline on a synthetic stream. No live microphone, speech service or speakers."""
import sys
import time
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, api, execute
from playwright.sync_api import expect

def wait_audio(page, condition, timeout=8000):
    # Poll via CDP. Renderer CSP forbids string evaluation inside the timer.
    deadline = time.monotonic()+timeout/1000
    while not page.evaluate(condition):
        if time.monotonic() >= deadline:
            raise AssertionError(condition)
        page.wait_for_timeout(100)

class Voice(Team):
    heard=False
    def reply(self,req):
        if hasattr(self,'asked') and req.get('tools'):
            messages=json.dumps(req['messages'])
            for tag in ('proposal','choices','limited','late','overlap','timeout'):
                if 'Call about '+tag in messages and tag not in self.asked:
                    self.asked.add(tag)
                    return 'ask_user',dict(question='Decide on '+tag+'?',options=[dict(label='Yes'),dict(label='Later')],allowCustom=tag not in ('choices','limited'))
            if not self.answers and 'Edited answer for proposal' in messages:
                assert 'answer_to_pending_question' in messages and self.qid in messages
                self.answers.append(self.qid)
            if getattr(self,'limited',None) and self.limited in messages and 'followup' not in self.asked:
                self.asked.add('followup')
                return 'ask_user',dict(question='Which day works for you?',options=[dict(label='Monday'),dict(label='Tuesday')],allowCustom=True)
            if getattr(self,'followup',None) and self.followup in messages and 'Wednesday morning' in messages and self.followup not in self.answers:
                self.answers.append(self.followup)
        if 'Review the test stream' in json.dumps(req['messages']):self.heard=True
        return None

    def exercise(self,p,cdp,output):
        cdp.send('Browser.setPermission',dict(permission=dict(name='microphone'),setting='denied'))
        p.on('pageerror',lambda e:print('UI error',str(e)[:130]))
        s=api(p,'state',since=0)
        assert s.get('speech'), 'DSH voice input controller not mounted'
        self.lead=s['mainBotId']
        api(p,'update-bot',id=s['mainBotId'],model='litellm/ui-replay')
        p.wait_for_timeout(800)
        p.evaluate("""()=>{
          const data=window.fixture={answers:[],messages:[],waves:[],spoken:[],stops:0,contexts:[],tracks:[]}
          const fetch=window.fetch.bind(window)
          const ok=value=>Promise.resolve(Response.json({ok:true,value}))
          window.fetch=(url,opts)=>{
            if(String(url).endsWith('api/bot') && opts?.body) {
              const {endpoint,payload}=JSON.parse(opts.body)
              if(endpoint==='send')data.messages.push(payload.text)
              if(endpoint==='answer-question')data.answers.push(payload)
              if(endpoint==='speech-catalog')return ok({providers:[{id:'fixture'}],selection:{providerId:'fixture',language:data.language||'auto'},
                maxDurationSeconds:8,maxAudioBytes:1048576})
              if(endpoint==='speech-transcribe'){
                const wav=atob(payload.audioBase64)
                data.waves.push(wav.startsWith('RIFF')&&wav.slice(8,12)==='WAVE'&&wav.length>8000&&payload.providerId==='fixture')
                if(data.delay)return new Promise(resolve=>{
                  data.release=()=>resolve(ok({text:'Unexpected late answer'}))
                })
                return ok({text:data.next||'Review the test stream'})
              }
              if(endpoint==='deepseek-synthesize')throw Error('No cloud voice in test')
            }
            return fetch(url,opts)
          }
          navigator.mediaDevices.getUserMedia=async()=>{
            const ctx=new AudioContext()
            data.contexts.push(ctx)
            await ctx.resume()
            const dest=ctx.createMediaStreamDestination()
            const tone=ctx.createOscillator()
            tone.connect(dest)
            tone.start(ctx.currentTime+.3)
            tone.stop(ctx.currentTime+1.25)
            data.tracks.push(...dest.stream.getTracks())
            return dest.stream
          }
          Object.defineProperty(window,'speechSynthesis',{value:{cancel:()=>data.stops++,speak:u=>{data.spoken.push(u.text);data.finish=()=>u.onend()}}})
        }""")
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.locator('[data-hive-open=voice]').click()
        stage=p.locator('.bt-voice-stage')
        expect(stage).to_have_attribute('data-phase','speaking',timeout=18000)
        assert self.heard
        p.screenshot(path=output/'speech.png')
        before=p.evaluate('fixture.stops')
        p.locator('.bt-voice-bar').get_by_label('Pause',exact=True).click()
        expect(stage).to_have_attribute('data-phase','paused')
        assert p.evaluate('fixture.stops')>before
        assert p.evaluate('fixture.spoken')==['Ready.']
        p.locator('.bt-voice-bar').get_by_label('Resume listening',exact=True).click()
        wait_audio(p,'fixture.tracks.length===2')
        p.locator('.bt-voice-end').click()
        expect(stage).to_have_count(0)
        wait_audio(p,'fixture.tracks.every(t=>t.readyState==="ended")')
        assert p.evaluate('fixture.waves')==[True]
        print('PASS synthetic stream, VAD, WAV, mock ASR, local reply, system TTS request, interruption and hangup',flush=True)
        # Emulate a hardware disconnect without touching any actual device.
        # stop() does not dispatch 'ended' on the caller's own track.
        p.locator('[data-hive-open=voice]').click()
        wait_audio(p,'fixture.tracks.length===3')
        p.evaluate("()=>{const t=fixture.tracks.at(-1);t.stop();t.dispatchEvent(new Event('ended'))}")
        expect(stage).to_have_attribute('data-phase','paused')
        expect(stage).to_contain_text('Microphone disconnected')
        assert api(p,'deepseek-services-config',asr=False)['speech']['enabled'] is False
        p.wait_for_timeout(900)
        expect(stage).to_have_attribute('data-phase','paused')
        assert p.evaluate("fixture.tracks.length===3 && fixture.tracks.every(t=>t.readyState==='ended') && fixture.waves.length===1")
        p.locator('.bt-voice-bar').get_by_label('Resume listening',exact=True).click()
        wait_audio(p,'fixture.tracks.length===4')
        p.evaluate('fixture.language="zh"')
        expect(stage).to_have_attribute('data-phase','input-changed',timeout=14000)
        expect(stage).to_contain_text('Voice input changed')
        assert p.evaluate('fixture.waves.length===1 && fixture.messages.length===1')
        p.evaluate('fixture.language=null')
        p.locator('.bt-voice-end').click()
        wait_audio(p,"fixture.tracks.every(t=>t.readyState==='ended')")
        print('PASS lost voice input paused across ASR setting change, explicit resume, stale language blocked transcription',flush=True)
        self.incoming(p,output)
        p.locator('.hv-library').get_by_text('Meetings',exact=True).click()
        paper=p.locator('.hv-paper')
        paper.get_by_text('New meeting',exact=True).click()
        expect(paper.locator('.bt-mic')).to_have_count(0)
        paper.get_by_role('checkbox').check()
        self.pending_dictation(p,paper)
        expect(paper.locator('.bt-rec-done')).to_be_visible()
        p.wait_for_timeout(1550)
        paper.locator('.bt-rec-done').click()
        expect(paper.locator('textarea')).to_have_value('Review the test stream')
        assert p.evaluate('fixture.waves')==[True]*6
        print('PASS opt-in meeting dictation appended mock transcript from a fresh WAV',flush=True)
        paper.locator('.bt-mic').click()
        expect(paper.locator('.bt-rec-done')).to_be_visible()
        p.evaluate("()=>{const t=fixture.tracks.at(-1);t.stop();t.dispatchEvent(new Event('ended'))}")
        expect(paper.locator('.bt-rec-done')).to_have_count(0)
        assert p.evaluate("fixture.tracks.every(t=>t.readyState==='ended') && fixture.waves.length===6")
        p.evaluate('fixture.release=null;fixture.delay=true')
        paper.locator('.bt-mic').click()
        expect(paper.locator('.bt-rec-done')).to_be_visible()
        p.wait_for_timeout(1550)
        paper.locator('.bt-rec-done').click()
        wait_audio(p,'!!fixture.release')
        paper.get_by_role('checkbox').uncheck()
        expect(paper.locator('.bt-mic')).to_have_count(0)
        p.evaluate('fixture.release();fixture.delay=false')
        p.wait_for_timeout(400)
        expect(paper.locator('textarea')).to_have_value('Review the test stream')
        assert p.evaluate("fixture.tracks.every(t=>t.readyState==='ended') && fixture.waves.length===7")
        p.evaluate('Promise.all(fixture.contexts.map(c=>c.close()))')
        print('PASS meeting device loss discarded audio and withdrawn consent discarded a pending transcript',flush=True)

    def pending_dictation(self,p,paper):
        # A system permission dialog can briefly take focus. Test both
        # returning to the app and remaining in a different window.
        p.evaluate("""()=>{
          const capture=navigator.mediaDevices.getUserMedia
          const start=MediaRecorder.prototype.start
          fixture.starts=0
          MediaRecorder.prototype.start=function(...args){fixture.starts++;return start.apply(this,args)}
          navigator.mediaDevices.getUserMedia=async()=>{
            await new Promise(resolve=>fixture.grant=resolve)
            return capture()
          }
          fixture.blur=()=>{document.hasFocus=()=>false;window.dispatchEvent(new Event('blur'))}
          fixture.restore=()=>{
            delete document.hasFocus
            MediaRecorder.prototype.start=start
            navigator.mediaDevices.getUserMedia=capture
          }
        }""")
        mic=paper.locator('.bt-mic')
        before=p.evaluate('fixture.tracks.length')
        mic.click()
        wait_audio(p,'!!fixture.grant')
        p.evaluate('fixture.blur();fixture.grant();fixture.grant=null')
        wait_audio(p,f'fixture.tracks.length==={before+1} && fixture.tracks.at(-1).readyState==="ended"')
        expect(mic).to_be_enabled()
        assert p.evaluate("fixture.starts===0 && fixture.waves.length===5")
        p.evaluate('delete document.hasFocus')
        mic.click()
        wait_audio(p,'!!fixture.grant')
        p.evaluate('fixture.blur();delete document.hasFocus;fixture.grant()')
        expect(paper.locator('.bt-rec-done')).to_be_visible()
        assert p.evaluate('fixture.starts===1')
        p.evaluate('fixture.restore()')
        print('PASS background dictation released the late stream before recording, transient permission blur allowed capture',flush=True)

    def incoming(self,p,output):
        consent=p.locator('[data-hive-ring]')
        consent.check()
        panel=p.locator('.hv-answer')
        stage=p.locator('.bt-voice-stage')
        entry=p.locator('.dsb-composer textarea')
        def question():
            return next(iter(api(p,'state',since=0)['questions'].values()))
        def ring(tag):
            entry.fill('Call about '+tag)
            entry.press('Enter')
            expect(p.locator('.hv-ring')).to_contain_text(tag,timeout=20000)
            return question()['id']
        def hang():
            p.locator('.bt-voice-end').click()
            expect(stage).to_have_count(0)
            wait_audio(p,'fixture.tracks.every(t=>t.readyState==="ended")')
        self.answers=[]
        self.asked=set()
        self.qid=qid=ring('proposal')
        before=p.evaluate('fixture.tracks.length')
        p.locator('[data-call=answer]').click()
        edit=panel.locator('textarea')
        expect(edit).to_have_value('Review the test stream',timeout=14000)
        assert question()['id']==qid and not self.answers
        assert p.evaluate('fixture.tracks.length')==before+1
        edit.fill('Edited answer for proposal')
        p.wait_for_timeout(300)
        p.screenshot(path=output/'call-review.png')
        panel.get_by_text('Submit',exact=True).click()
        expect(stage).to_have_attribute('data-phase','speaking',timeout=16000)
        assert self.answers==[qid],self.answers
        assert p.evaluate('fixture.answers.map(x=>x.questionId)')==[qid]
        assert p.evaluate('fixture.answers[0].answer.custom')=='Edited answer for proposal'
        assert not api(p,'state',since=0)['questions']
        assert p.evaluate('fixture.spoken')==['Ready.','Ready.']
        p.screenshot(path=output/'call-spoken.png')
        p.evaluate('fixture.next="Continue after the question";fixture.finish()')
        wait_audio(p,'fixture.spoken.length===3',timeout=18000)
        expect(stage).to_have_attribute('data-phase','speaking')
        assert p.evaluate('fixture.messages.filter(x=>x==="Continue after the question").length')==1
        assert p.evaluate('fixture.answers.length')==1
        p.evaluate('fixture.next=null')
        hang()
        print('PASS second spoken turn sent once as a normal message without repeating the answer',flush=True)
        print('PASS live ask_user, answer, WAV, edited transcript, one answer to original ID, spoken reply request and hangup',flush=True)
        qid=ring('choices')
        before=p.evaluate('fixture.tracks.length')
        p.locator('[data-call=answer]').click()
        expect(panel).to_contain_text('microphone is off')
        expect(panel.locator('textarea')).to_have_count(0)
        p.wait_for_timeout(650)
        assert p.evaluate('fixture.tracks.length')==before
        assert question()['id']==qid
        api(p,'dismiss-question',sessionId=self.lead)
        expect(panel).to_contain_text('no longer available')
        expect(panel.get_by_text('Later',exact=True)).to_have_count(0)
        hang()
        assert p.evaluate('fixture.tracks.length')==before
        print('PASS choices-only call without recording, withdrawn question cannot be answered',flush=True)
        self.limited=qid=ring('limited')
        p.locator('[data-call=answer]').click()
        panel.get_by_text('Later',exact=True).click()
        expect(panel).to_contain_text('Which day works for you?',timeout=18000)
        self.followup=question()['id']
        assert self.followup!=qid
        expect(p.locator('.hv-ring')).to_have_count(0)
        expect(edit).to_have_value('')
        assert p.evaluate('fixture.tracks.length')==before
        assert p.evaluate('fixture.answers[1].questionId')==qid
        assert p.evaluate('fixture.answers[1].answer.selected')==['Later']
        edit.fill('Wednesday morning')
        p.wait_for_timeout(300)
        p.screenshot(path=output/'call-followup.png')
        panel.get_by_text('Submit',exact=True).click()
        expect(stage).to_have_attribute('data-phase','speaking',timeout=18000)
        assert self.answers==[self.qid,self.followup]
        assert p.evaluate('fixture.answers.map(x=>x.questionId)')==[self.qid,qid,self.followup]
        assert not api(p,'state',since=0)['questions']
        p.evaluate('fixture.finish()')
        expect(stage).to_have_attribute('data-phase','paused')
        hang()
        expect(p.locator('.hv-call-config')).not_to_contain_text('Busy')
        assert p.evaluate('fixture.tracks.length')==before
        print('PASS same-call follow-up, two distinct cards answered once, no second ring or microphone',flush=True)
        print('PASS selected answer reached the right card, playback ended with microphone still off',flush=True)
        qid=ring('late')
        p.evaluate('fixture.delay=true')
        p.locator('[data-call=answer]').click()
        wait_audio(p,'!!fixture.release',timeout=16000)
        hang()
        p.evaluate('fixture.release();fixture.delay=false')
        p.wait_for_timeout(450)
        assert question()['id']==qid and p.evaluate('fixture.answers.length')==3
        api(p,'dismiss-question',sessionId=self.lead)
        p.wait_for_timeout(650)
        print('PASS hangup during transcription discarded late result and preserved the question',flush=True)
        p.evaluate('fixture.release=null;fixture.delay=true')
        p.locator('[data-hive-open=voice]').click()
        wait_audio(p,'!!fixture.release',timeout=16000)
        api(p,'send',sessionId=self.lead,text='Call about overlap',requestId='voice-overlap')
        expect(panel).to_contain_text('Decide on overlap?',timeout=18000)
        qid=question()['id']
        p.evaluate('fixture.release();fixture.delay=false')
        p.wait_for_timeout(450)
        expect(edit).to_have_value('')
        expect(p.locator('.hv-ring')).to_have_count(0)
        hang()
        assert question()['id']==qid and p.evaluate('fixture.answers.length')==3
        assert not p.evaluate('fixture.messages.includes("Unexpected late answer")')
        api(p,'dismiss-question',sessionId=self.lead)
        p.wait_for_timeout(650)
        print('PASS new question interrupted pending ASR, old transcript neither sent nor reused, unanswered on hangup',flush=True)
        before=p.evaluate('fixture.tracks.length')
        qid=ring('timeout')
        expect(p.locator('.hv-ring')).to_have_count(0,timeout=36000)
        p.locator('.hv-call-config summary').click()
        expect(p.locator('.hv-call-config')).to_contain_text('Missed')
        assert question()['id']==qid and p.evaluate('fixture.tracks.length')==before
        p.screenshot(path=output/'call-missed.png')
        print('PASS missed call recorded after real timeout, no microphone, question retained',flush=True)

if __name__=='__main__':execute(Voice())
