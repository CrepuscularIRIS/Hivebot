"""Exercise DSH's actual local recognizer. Only the microphone, speaker and chat peer are fixtures."""
import base64
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

from playwright.sync_api import expect
sys.path.insert(0, str(Path(__file__).parent))
from team_smoke import Team, api, execute
from voice_smoke import wait_audio

clip = (Path(__file__).resolve().parents[2] / 'work/p10-product-polish/windows-native/speech/check.wav').read_bytes()
assert hashlib.sha256(clip).hexdigest() == '1b344ca59e887380d3222c633cb9b6b55f5489135c37abc2c0aedd089387283a'
words = re.compile(r'hear me', re.I)
chosen = dict(providerId='sensevoice-local', language='en')


def computer(p):
    p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()


def inject(p):
    # Use Web Audio to cross the same capture/resample boundary as a physical input.
    p.evaluate("""base64=>{
      const data=window.sample={tracks:[],contexts:[],spoken:[]}
      navigator.mediaDevices.getUserMedia=async()=>{
        const ctx=new AudioContext()
        data.contexts.push(ctx)
        await ctx.resume()
        const dest=ctx.createMediaStreamDestination()
        const audio=ctx.createBufferSource()
        audio.buffer=await ctx.decodeAudioData(Uint8Array.from(atob(base64),c=>c.charCodeAt(0)).buffer)
        audio.connect(dest)
        data.tracks.push(...dest.stream.getTracks())
        audio.start(ctx.currentTime+.5)
        return dest.stream
      }
      Object.defineProperty(window,'speechSynthesis',{value:{cancel:()=>{},speak:u=>data.spoken.push(u.text)}})
    }""", base64.b64encode(clip).decode('ascii'))


class LocalSpeech(Team):
    asked = False
    answers = 0
    messages = 0

    def reply(self, req):
        self.messages += 1
        messages = json.dumps(req['messages'])
        if req.get('tools') and 'Check the audio' in messages:
            if not self.asked:
                self.asked = True
                return 'ask_user', dict(question='Is my voice clear?', options=[dict(label='Yes'),dict(label='No')], allowCustom=True)
            if 'answer_to_pending_question' in messages:
                assert self.qid in messages and words.search(messages)
                self.answers += 1
        return None

    def prepare(self, home, env):
        super().prepare(home, env)
        self.cache = home/'data/speech-to-text/sensevoice/models'
        self.seed = '--cache' in sys.argv
        if self.seed:
            src = Path(sys.argv[sys.argv.index('--cache')+1])
            for dest, item in self.assets():
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src/item['name'], dest)
                self.verify(dest, item)

    def assets(self):
        path = self.app/'node_modules/@deepseek-ai/dsh-experimental-speech-to-text-sensevoice/runtime/assets.json'
        lock = json.loads(path.read_text('utf8'))
        for item in (lock['tokens'], lock['models']['int8'], lock['vad']):
            folder = 'silero' if item is lock['vad'] else 'sensevoice-onnx'
            yield self.cache/folder/item['name'], item

    def verify(self, dest, item):
        assert dest.stat().st_size == item['bytes']
        sha = hashlib.sha256()
        with dest.open('rb') as stream:
            for block in iter(lambda: stream.read(1024**2), b''):
                sha.update(block)
        assert sha.hexdigest() == item['sha256']

    def exercise(self, p, cdp, output):
        cdp.send('Browser.setPermission', dict(permission=dict(name='microphone'),setting='denied'))
        p.set_default_timeout(12000)
        state = api(p, 'state', since=0)
        api(p, 'update-bot', id=state['mainBotId'], model='litellm/ui-replay')
        computer(p)
        settings = p.locator('.hv-input-settings button')
        body = p.locator('.hv-input-body')
        start = body.get_by_text('Test microphone', exact=True)
        close = body.get_by_text('Close', exact=True)
        settings.click()
        if not self.seed:
            expect(body).to_contain_text('241 MB', timeout=15000)
            p.wait_for_timeout(500)
            p.screenshot(path=output/'speech-cold.png')
            prepare = body.get_by_text('Prepare local speech', exact=True)
            prepare.click()
            body.get_by_text('Cancel preparation', exact=True).click()
            expect(prepare).to_be_enabled(timeout=45000)
            prepare.click()
            expect(body.locator('progress')).to_be_visible()
            close.click()
            settings.click()
            expect(body).to_have_attribute('data-speech-phase', re.compile('ready|standby|failed'), timeout=390000)
            expect(start).to_be_enabled()
            print('PASS empty profile, DSH download cancelled, retried, closed and reopened while preparing', flush=True)
        for dest, item in self.assets():
            self.verify(dest, item)
        print('PASS verified INT8, tokens and VAD sizes and SHA256 against the bundled DSH lock', flush=True)
        expect(start).to_be_enabled(timeout=15000)
        body.get_by_text('Automatic', exact=True).click()
        p.get_by_text('English', exact=True).last.click()
        expect(start).to_have_count(0)
        apply = body.get_by_text('Apply to team', exact=True)
        apply.click()
        expect(apply).to_have_count(0)
        assert api(p, 'speech-catalog')['selection'] == chosen
        start.click()
        status = body.locator('.hv-input-trial [role=status]')
        expect(status).to_contain_text('Microphone unavailable')
        print('PASS applied English to this team and exposed system microphone denial', flush=True)
        inject(p)
        before = self.messages
        stop = body.get_by_text('Stop and transcribe', exact=True)
        # A second window may change team settings while the panel is open.
        api(p, 'speech-configure', providerId='sensevoice-local', language='auto')
        start.click()
        expect(status).to_contain_text('Voice settings changed')
        assert p.evaluate('sample.tracks.length') == 0
        api(p, 'speech-configure', **chosen)
        start.click()
        expect(stop).to_be_visible()
        api(p, 'speech-configure', providerId='sensevoice-local', language='auto')
        p.wait_for_timeout(800)
        stop.click()
        expect(status).to_contain_text('Could not transcribe')
        api(p, 'speech-configure', **chosen)
        print('PASS stale language stopped capture before opening or submitting', flush=True)
        start.click()
        expect(stop).to_be_visible()
        close.click()
        wait_audio(p, "sample.tracks.length===2 && sample.tracks.every(t=>t.readyState==='ended')")
        settings.click()
        start.click()
        expect(stop).to_be_visible()
        p.wait_for_timeout(3350)
        stop.click()
        expect(status).to_contain_text(words, timeout=30000)
        assert self.messages == before and not self.asked
        print('PASS closed during recording, reopened, private local transcript without chat:', status.inner_text(), flush=True)
        p.screenshot(path=output/'speech-trial.png')
        close.click()
        settings.click()
        expect(start).to_be_visible()
        expect(status).to_have_count(0)
        close.click()
        p.locator('[data-hive-ring]').check()
        entry = p.locator('.dsb-composer textarea')
        entry.fill('Check the audio')
        entry.press('Enter')
        expect(p.locator('.hv-ring')).to_contain_text('Is my voice clear?', timeout=20000)
        self.qid = next(iter(api(p,'state',since=0)['questions'].values()))['id']
        p.locator('[data-call=answer]').click()
        answer = p.locator('.hv-answer')
        edit = answer.locator('textarea')
        expect(edit).to_have_value(words, timeout=30000)
        assert self.answers == 0
        print('PASS local incoming draft before submission:', edit.input_value(), flush=True)
        p.screenshot(path=output/'speech-incoming.png')
        answer.get_by_text('Submit', exact=True).click()
        expect(p.locator('.bt-voice-stage')).to_have_attribute('data-phase','speaking',timeout=20000)
        assert self.answers == 1 and not api(p,'state',since=0)['questions']
        assert p.evaluate('sample.spoken') == ['Ready.']
        p.locator('.bt-voice-end').click()
        print('PASS one answer to original question, loopback chat and simulated speaker, hung up', flush=True)
        p.locator('.hv-library').get_by_text('Meetings',exact=True).click()
        paper = p.locator('.hv-paper')
        paper.get_by_text('New meeting', exact=True).click()
        paper.get_by_label('Title', exact=True).fill('Audio check')
        expect(paper.locator('.bt-mic')).to_have_count(0)
        paper.get_by_role('checkbox').check()
        paper.locator('.bt-mic').click()
        done = paper.locator('.bt-rec-done')
        expect(done).to_be_visible()
        p.wait_for_timeout(3350)
        done.click()
        expect(paper.locator('textarea')).to_have_value(words, timeout=30000)
        self.saved = paper.locator('textarea').input_value()
        paper.get_by_text('Save', exact=True).click()
        expect(paper).to_contain_text('v1 / 1')
        paper.get_by_text('Summarize locally',exact=True).click()
        expect(paper.locator('.hv-minutes')).to_contain_text(words)
        wait_audio(p,"sample.tracks.length===5 && sample.tracks.every(t=>t.readyState==='ended')")
        p.evaluate('Promise.all(sample.contexts.map(c=>c.close()))')
        p.screenshot(path=output/'speech-meeting.png')
        paper.get_by_text('Draft minutes',exact=True).click()
        expect(paper.get_by_label('Title',exact=True)).to_have_value('Minutes · Audio check')
        self.minutes=paper.locator('textarea').input_value()
        assert self.saved in self.minutes and 'Meeting v1' in self.minutes
        paper.get_by_text('Save',exact=True).click()
        expect(paper).to_contain_text('Saved separately in Pages')
        row,=[r for r in api(p,'reply-pages',op='list') if r['title']=='Minutes · Audio check']
        assert not row.get('botId') and not row.get('groupId') and not row['shared']
        self.minutes_id=row['id']
        print('PASS meeting dictation with consent, save and local summary:', self.saved, flush=True)

    def after_restart(self, p, cdp, output):
        computer(p)
        assert api(p, 'speech-catalog')['selection'] == chosen
        p.locator('.hv-input-settings button').click()
        body = p.locator('.hv-input-body')
        expect(body).to_contain_text('Ready on this PC', timeout=18000)
        body.get_by_text('Close', exact=True).click()
        p.locator('.hv-library').get_by_text('Meetings',exact=True).click()
        p.locator('.hv-paper-row').filter(has_text='Audio check').click()
        expect(p.locator('.hv-paper textarea')).to_have_value(self.saved)
        expect(p.locator('.hv-paper input[type=checkbox]')).not_to_be_checked()
        saved=api(p,'reply-pages',op='get',pageId=self.minutes_id)
        assert saved['text']==self.minutes and saved['version']==1 and not saved['shared']
        print('PASS DSH local recognition in independently saved private minutes after restart',flush=True)
        print('PASS persisted language, cached recognizer and saved minutes after restart, consent off', flush=True)


if __name__ == '__main__':
    execute(LocalSpeech())
