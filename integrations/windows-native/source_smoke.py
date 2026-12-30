"""Drive the installed Native kit with deterministic Markdown and no external requests."""
from pathlib import Path
import sys
from threading import Event

sys.path.insert(0,str(Path(__file__).resolve().parent))
from team_smoke import Team, execute, api, expect

PR = 'https://github.com/CrepuscularIRIS/Hivebot/pull/168'
CODE = 'https://github.com/CrepuscularIRIS/Hivebot/blob/fbceeb84d/integrations/windows-native/board.py#L16-L22'
PROMPT = 'Review the Windows handoff. Include the source links.'
STREAM = 'Replay a long handoff.'
PREFIX = ('[Initial report]('+PR+')\n\n' +
          ''.join(f'Checkpoint {i} reviewed.\n\n' for i in range(36))+
          '[Second mention]('+PR+')\n\n'+PR[:-2])
resume = Event()
REPORT = f"""Review the [permission check]({CODE}) before opening the task board.

[Windows Native · Computer Use and Pstack]({PR})

[Review the original change]({PR})

[Attention Is All You Need](https://arxiv.org/abs/1706.03762)

[Plain link](https://github.com.example.org/test/repo/pull/1) and `{PR}`"""

class Sources(Team):
    def exercise(self,p,cdp,output):
        errors,requests=[],[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        def block(route):
            requests.append(route.request.url)
            route.abort()
        p.route('https://**/*',block)
        p.evaluate("""() => {
          window.copied=[]
          Object.defineProperty(navigator,'clipboard',{value:{writeText:async v=>copied.push(v)}})
          window.links=[]
          document.addEventListener('click',e=>{
            const a=e.target.closest('a[href]')
            if(a){e.preventDefault(); links.push(a.href)}
          })
        }""")
        lead=api(p,'state',since=0)['bots'][0]['id']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(900)
        entry=p.locator('.dsb-composer textarea')
        entry.fill(PROMPT)
        entry.press('Enter')
        card=p.locator('.hv-post[data-source=pull]')
        expect(card).to_have_count(1,timeout=18000)
        expect(card).to_contain_text('CrepuscularIRIS/Hivebot')
        expect(card).to_contain_text('#168')
        expect(p.locator('.hv-post[data-source=paper]')).to_have_count(1)
        expect(p.locator('.hv-cite')).to_have_count(2)
        expect(p.get_by_role('link',name='Plain link')).to_have_count(1)
        expect(p.locator('.hv-post img,.hv-post iframe')).to_have_count(0)
        p.wait_for_timeout(450)
        p.screenshot(path=output/'native-sources.png')
        card.get_by_role('button').click()
        assert p.evaluate('copied')==[PR] and p.evaluate('links')==[]
        print('PASS Native PR and paper cards, repeated URL compact, plain lookalike and code kept, copy exact URL')
        ref=p.locator('.hv-cite').filter(has_text='permission check')
        button=ref.get_by_role('button')
        tip=ref.locator('[role=tooltip]')
        ref.get_by_role('link').hover()
        expect(tip).to_be_visible()
        expect(tip).to_contain_text('board.py · L16–L22')
        p.mouse.move(5,5)
        expect(tip).to_be_hidden()
        button.focus()
        expect(tip).to_be_visible()
        button.press('Enter')
        p.screenshot(path=output/'native-citation.png')
        p.keyboard.press('Escape')
        expect(tip).to_be_hidden()
        expect(button).to_be_focused()
        ref.get_by_role('link').click()
        assert p.evaluate('links')==[CODE]
        print('PASS inline reference hover, keyboard, Escape, original code URL and line range')
        p.emulate_media(reduced_motion='reduce')
        p.context.new_cdp_session(p).send('Emulation.setDeviceMetricsOverride',
            dict(width=390,height=850,deviceScaleFactor=1,mobile=False))
        p.wait_for_timeout(650)
        button.click()
        expect(tip).to_be_visible()
        assert tip.evaluate('e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight}')
        assert card.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        p.screenshot(path=output/'native-citation-narrow.png')
        entry.click()
        expect(tip).to_be_hidden()
        assert not errors,errors
        assert not [u for u in requests if 'github.com' in u or 'arxiv.org' in u]
        print('PASS narrow preview, outside dismiss, no automatic GitHub/arXiv requests or page errors')
        p.context.new_cdp_session(p).send('Emulation.setDeviceMetricsOverride',
            dict(width=1024,height=720,deviceScaleFactor=1,mobile=False))
        entry.fill(STREAM)
        entry.press('Enter')
        try:
            expect(p.get_by_text('Checkpoint 35 reviewed.',exact=True).first).to_be_visible(timeout=20000)
            expect(p.locator('.hv-post[data-source=pull]')).to_have_count(2)
            log=p.locator('[data-bt-scroll]').filter(has_text='Checkpoint 35').first
            log.hover()
            p.mouse.wheel(0,-520)
            expect(p.locator('.bt-to-bottom[data-hive-writing=true]')).to_be_visible()
            p.wait_for_timeout(360)
            top=log.evaluate('e=>e.scrollTop')
            p.screenshot(path=output/'reading.png')
        finally:
            resume.set()
        expect(p.get_by_text('Review complete.',exact=True)).to_be_attached(timeout=15000)
        expect(p.locator('.hv-post[data-source=pull]')).to_have_count(2)
        assert abs(log.evaluate('e=>e.scrollTop')-top)<12
        expect(p.locator('.bt-to-bottom[data-hive-writing=true]')).to_have_count(0,timeout=12000)
        p.locator('.bt-to-bottom:visible, .bt-news[data-direction=down] .bt-news-jump:visible').first.click()
        expect(p.get_by_text('Review complete.',exact=True)).to_be_in_viewport()
        assert not errors,errors
        print('PASS partial URL deferred, one card per reply across stream blocks, reading position and return to bottom')

if __name__=='__main__':
    from team_smoke import Fixture
    class Report(Fixture):
        def do_POST(self):
            from json import loads, dumps
            req=loads(self.rfile.read(int(self.headers['Content-Length'])))
            text=REPORT if req.get('tools') and PROMPT in dumps(req['messages']) else 'Ready.'
            self.send_response(200)
            self.send_header('Content-Type','text/event-stream')
            self.end_headers()
            streaming=req.get('tools') and STREAM in dumps(req['messages'])
            parts=[PREFIX,PR[-2:]+'\n\nReview complete.'] if streaming else [text]
            for content,reason in [*((part,None) for part in parts),('','stop')]:
                chunk=dict(id='chatcmpl-review',model='ui-replay',object='chat.completion.chunk',
                    created=1,choices=[dict(index=0,delta=dict(role='assistant',content=content),finish_reason=reason)])
                self.wfile.write(('data: '+dumps(chunk)+'\n\n').encode())
                if content==PREFIX:
                    self.wfile.flush()
                    resume.wait(30)
            self.wfile.write(b'data: [DONE]\n\n')
    execute(Sources(),Report)
