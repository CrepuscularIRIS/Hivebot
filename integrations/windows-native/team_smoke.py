"""Exercise real DS Bot actions with an isolated synthetic loopback provider."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os
import sys
import time
sys.path.insert(0, str(Path(__file__).parent))
from playwright.sync_api import expect
from smoke import run

def api(page,endpoint,**payload):
    r = page.evaluate("""async body => (await fetch('/api/bot',{method:'POST',
      headers:{'content-type':'application/json'}, body:JSON.stringify(body)})).json()""",dict(endpoint=endpoint,payload=payload))
    assert r['ok'], endpoint
    return r.get('value')

class Fixture(BaseHTTPRequestHandler):
    def log_message(self,*_):
        pass

    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        result=self.server.scenario.reply(req)
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.end_headers()
        delta={'role':'assistant'}
        if result:
            name,params=result
            delta['tool_calls']=[dict(index=0,id='call_'+str(time.time_ns()),type='function',
                function={'name':name,'arguments':json.dumps(params)})]
        else:
            delta['content']='Ready.'
        for token,end in [(delta,None),({},'tool_calls' if result else 'stop')]:
            chunk=dict(id='chatcmpl-native',model='ui-replay',object='chat.completion.chunk',created=int(time.time()),
                       choices=[dict(index=0,delta=token,finish_reason=end)])
            self.wfile.write(('data: '+json.dumps(chunk)+'\n\n').encode())
        self.wfile.write(b'data: [DONE]\n\n')

class Team:
    def prepare(self,home,env):
        profile=home/'data/profiles/ds-bot'
        profile.mkdir(parents=True)
        env['DSH_LITELLM_API_KEY']='test-only'
        (profile/'cordis.patch.yml').write_text(f"""- id: llm-pi-ai
  config:
    providers:
      litellm:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: openai-completions
        baseURL: http://127.0.0.1:{self.port}/v1
        displayName: Local replay
        models:
          - id: ui-replay
            contextWindow: 1000000
            input: [text, image]
- id: agent-default-model
  config:
    provider: litellm
    model: ui-replay
""",encoding='utf8')

    def reply(self,req):
        if not req.get('tools'):return None
        messages=json.dumps(req['messages'])
        for task in ('draft','final'):
            if 'Review my '+task not in messages or task in self.sent: continue
            assert 'ask_user' in [t['function']['name'] for t in req['tools']]
            self.sent.add(task)
            print('MODEL ask_user', task, flush=True)
            return 'ask_user',dict(question='Send the '+task+' to review?',options=[dict(label='Yes'),dict(label='Later')],allowCustom=True)

    def exercise(self,p,cdp,output):
        self.sent=set()
        cdp.send('Browser.setPermission',dict(permission=dict(name='microphone'),setting='denied'))
        def state():return api(p,'state',since=0)
        p.on('pageerror',lambda e:print('UI error',str(e)[:120]))
        assert 'litellm/ui-replay' in [m['ref'] for m in state()['models']], 'No loopback model'
        lead=state()['bots'][0]['id']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(900)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        consent=p.locator('[data-hive-ring]')
        expect(consent).not_to_be_checked()
        consent.check()
        entry=p.locator('.dsb-composer textarea')
        def ring(task):
            entry.fill('Review my '+task)
            entry.press('Enter')
            expect(p.locator('.hv-ring')).to_contain_text('Send the '+task,timeout=20000)
        ring('draft')
        p.wait_for_timeout(300)
        p.screenshot(path=output/'incoming.png')
        p.locator('[data-call=decline]').click()
        expect(p.locator('.hv-ring')).to_have_count(0)
        pending=state()['questions']
        assert len(pending)==1
        print('PASS new question rings once, decline leaves card unanswered',flush=True)
        p.get_by_text('Later',exact=True).last.click()
        p.wait_for_timeout(1400)
        ring('final')
        p.locator('[data-call=answer]').click()
        expect(p.locator('.bt-voice-stage')).to_be_visible()
        p.get_by_text('Use keyboard or options',exact=True).click()
        p.locator('.hv-answer textarea').fill('This must stay unsent')
        assert len(state()['questions'])==1
        print('PASS keyboard fallback with microphone denied and no answer sent',flush=True)
        p.locator('.bt-voice-end').click()
        expect(p.locator('.bt-voice-stage')).to_have_count(0)
        expect(p.locator('.hv-ring')).to_have_count(0)
        assert len(state()['questions'])==1
        p.locator('.hv-call-config summary').click()
        expect(p.locator('.hv-call-config')).to_contain_text('Answered')
        expect(p.locator('.hv-call-config')).to_contain_text('Declined')
        print('PASS answer, end, history, no automatic message or approval',flush=True)

    def check(self,p,cdp,output):
        try:self.exercise(p,cdp,output)
        except Exception:
            p.screenshot(path=output/(type(self).__name__+'-failure.png'))
            raise

def execute(team,handler=Fixture):
    output=Path(sys.argv[1]).resolve()
    app=None
    if sys.platform=='win32':
        from native import EXE, read, release
        root=Path(os.environ['LOCALAPPDATA'])/'HivebotNative'
        app=release(root,read(root/'builds.json')['current'])
        exe=app/EXE
    else:
        exe=Path(sys.argv[2]).resolve()
    with ThreadingHTTPServer(('127.0.0.1',0),handler) as server:
        team.app=app or exe.parent/"resources/app"
        server.scenario=team
        team.port=server.server_port
        Thread(target=server.serve_forever,daemon=True).start()
        try:run(exe,app,output,team)
        finally:server.shutdown()

if __name__=='__main__':
    execute(Team())
