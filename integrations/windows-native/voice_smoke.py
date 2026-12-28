"""Audio pipeline on a synthetic stream. No live microphone, speech service or speakers."""
import sys
import json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, api, execute
from playwright.sync_api import expect

class Voice(Team):
    heard=False
    def reply(self,req):
        if 'Review the test stream' in json.dumps(req['messages']):self.heard=True
        return None

    def exercise(self,p,cdp,output):
        cdp.send('Browser.setPermission',dict(permission=dict(name='microphone'),setting='denied'))
        p.on('pageerror',lambda e:print('UI error',str(e)[:130]))
        s=api(p,'state',since=0)
        assert s.get('speech'), 'DSH voice input controller not mounted'
        api(p,'update-bot',id=s['mainBotId'],model='litellm/ui-replay')
        p.wait_for_timeout(800)
        p.evaluate("""()=>{
          const data=window.fixture={waves:[],spoken:[],stops:0,contexts:[],tracks:[]}
          const fetch=window.fetch.bind(window)
          const ok=value=>Promise.resolve(Response.json({ok:true,value}))
          window.fetch=(url,opts)=>{
            if(String(url).endsWith('api/bot') && opts?.body) {
              const {endpoint,payload}=JSON.parse(opts.body)
              if(endpoint==='speech-catalog')return ok({providers:[{id:'fixture'}],selection:{providerId:'fixture'},
                maxDurationSeconds:8,maxAudioBytes:1048576})
              if(endpoint==='speech-transcribe'){
                const wav=atob(payload.audioBase64)
                data.waves.push(wav.startsWith('RIFF')&&wav.slice(8,12)==='WAVE'&&wav.length>8000&&payload.providerId==='fixture')
                return ok({text:'Review the test stream'})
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
          Object.defineProperty(window,'speechSynthesis',{value:{cancel:()=>data.stops++,speak:u=>data.spoken.push(u.text)}})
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
        p.wait_for_function('fixture.tracks.length===2')
        p.locator('.bt-voice-end').click()
        expect(stage).to_have_count(0)
        p.wait_for_function('fixture.tracks.every(t=>t.readyState==="ended")')
        assert p.evaluate('fixture.waves')==[True]
        print('PASS synthetic stream, VAD, WAV, mock ASR, local reply, system TTS request, interruption and hangup',flush=True)
        p.locator('.hv-library').get_by_text('Meetings',exact=True).click()
        paper=p.locator('.hv-paper')
        paper.get_by_text('New meeting',exact=True).click()
        expect(paper.locator('.bt-mic')).to_have_count(0)
        paper.get_by_role('checkbox').check()
        paper.locator('.bt-mic').click()
        expect(paper.locator('.bt-rec-done')).to_be_visible()
        p.wait_for_timeout(1550)
        paper.locator('.bt-rec-done').click()
        expect(paper.locator('textarea')).to_have_value('Review the test stream')
        assert p.evaluate('fixture.waves')==[True,True]
        p.evaluate('Promise.all(fixture.contexts.map(c=>c.close()))')
        print('PASS opt-in meeting dictation appended mock transcript from a second WAV',flush=True)
if __name__=='__main__':execute(Voice())
