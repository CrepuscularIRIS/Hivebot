"""Use the preceding Sand replay harness with a separate loopback Rakazo contract fixture."""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'grok-ui'))
import replay as harness

class Local(BaseHTTPRequestHandler):
    sent = []
    def answer(self, data, sse=False):
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream' if sse else 'application/json')
        self.end_headers()
        body = json.dumps(data)
        self.wfile.write((f'event: task\ndata: {body}\n\n' if sse else body).encode())

    def do_GET(self):
        if self.path=='/':
            assert not self.headers.get('Authorization') and not self.headers.get('Cookie')
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.end_headers()
            self.wfile.write(b'<title>Local Rakazo</title><h1>Local test workspace</h1>')
            return
        if self.headers.get('Authorization') != 'Bearer fake-local':
            self.send_error(401)
        elif self.path == '/api/v1/models':
            self.answer({'data':[{'name':'Scout','owned_by':'Studio','id':'bot1'}]})
        elif self.path == '/api/v1/tasks/t1':
            self.answer(dict(id='t1',bot_id='bot1',status='completed',output='Linux checklist ready.'))
        elif self.path == '/api/v1/tasks/t1/events':
            self.answer(dict(id='t1',status='needs_input',question='Which platform?',output='Draft ready.'),True)
        else:
            self.send_error(404)

    def do_POST(self):
        assert self.headers.get('Authorization') == 'Bearer fake-local'
        data = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.sent.append((self.path,data))
        if self.path == '/api/v1/tasks':
            self.answer(dict(id='t1',status='working',output=''))
        elif self.path == '/api/v1/tasks/t1/messages':
            self.answer(dict(id='t1',status='completed',output='Linux checklist ready.'))
        else:
            self.send_error(404)

def api(p, endpoint, **kw):
    answer = p.evaluate("""async body => (await fetch('/api/bot', {method:'POST',
      headers:{'content-type':'application/json'}, body:JSON.stringify(body)})).json()""",
                        dict(endpoint=endpoint,payload=kw))
    if not answer['ok']:
        raise ValueError(str(answer)[:200])
    return answer.get('value')

def check(p):
    failures = []
    p.on('pageerror',lambda e:failures.append(str(e)))
    state = lambda: api(p, 'state', since=0)
    root = Path(api(p,'folders')['team'])
    target = root / '产品 Studio'
    project = target / 'Design'
    project.mkdir(parents=True)
    lead = state()['bots'][0]['id']
    api(p,'update-bot',id=lead,model=harness.MODEL,name='Lead')
    p.wait_for_timeout(700)
    api(p,'create-bot',name='Scout',role='Research',instructions='Keep replies concise.',model=harness.MODEL)
    p.wait_for_timeout(1400)
    members = [b['id'] for b in state()['bots']]
    assert len(members)==2
    harness.choose(p)
    trigger=p.locator('.hv-folder button').first
    trigger.click()
    menu=p.locator('.bt-folder-menu')
    menu.get_by_text('Browse folders…',exact=True).click()
    menu.get_by_text(target.name,exact=True).click()
    menu.get_by_text('Design',exact=True).wait_for()
    harness.shot(p,'picker')
    menu.get_by_text('Use this folder').click()
    expect(trigger).to_have_attribute('title',str(target))
    assert api(p,'folders')['team']==str(target)
    print('PASS in-window folder browser -> non-ASCII team workspace')
    try:
        api(p,'create-room',members=members,name='Denied',workDir=str(root.parent/'.ds-bot'))
    except ValueError as e:
        assert 'data' in str(e),str(e)
    else:
        raise AssertionError('accepted protected folder')
    assert not state()['rooms']
    harness.prefs(p,'Team')
    p.locator('[data-tour=new-group]').click()
    form = p.locator('.bt-ng')
    form.get_by_role('radio',name='Lead').first.click()
    form.get_by_role('checkbox',name='Scout').first.click()
    form.get_by_placeholder('Name after members').fill(harness.ROOM)
    form.locator('.bt-folder-trigger').click()
    menu.get_by_text('Enter a path…',exact=True).click()
    path=menu.get_by_label('Folder path',exact=True)
    path.fill(str(project))
    path.press('Enter')
    expect(form.locator('.bt-folder-trigger')).to_have_attribute('title',str(project))
    harness.shot(p,'create-room')
    form.get_by_text('Create group chat',exact=True).click()
    expect(form).to_have_count(0,timeout=10000)
    assert state()['rooms'][0]['workDir']==str(project)
    harness.close(p)
    if p.locator('.bt-settings-nav').is_visible():
        harness.close(p)
    print('PASS protected directory rejected without orphan, group workspace set before first message')
    group=p.locator('.bt-row').filter(has_text=harness.ROOM)
    group.click()
    p.wait_for_timeout(500)
    harness.send(p,'先复核一下今天的界面。')
    harness.shot(p,'team')
    btn=p.locator('.hv-computer')
    expect(btn).to_contain_text('Off')
    btn.click()
    toggle=p.get_by_label('Let Bots use the computer',exact=True).first
    toggle.click()
    expect(btn).to_contain_text('Ready',timeout=12000)
    harness.shot(p,'computer')
    toggle.click()
    expect(btn).to_contain_text('Off')
    harness.close(p)
    print('PASS computer use Off -> Ready -> Off, no automatic grant')
    tabs=p.locator('.hv-tabs')
    entry = p.locator('.dsb-composer textarea')
    harness.Replay.calls = max(6,harness.Replay.calls)
    entry.fill('看看另外一条消息。')
    entry.press('Enter')
    p.locator('.bt-typing').wait_for()
    tabs.get_by_text('Activity').click()
    running=p.locator('.hv-activity [data-state="1"] .bt-row').filter(has_text=harness.ROOM)
    expect(running).to_be_visible(timeout=2200)
    harness.shot(p,'activity')
    p.locator('.bt-typing').wait_for(state='hidden')
    expect(running).to_have_count(0)
    print('PASS active group in activity while working, disappears after result')
    tabs.get_by_text('Rakazo').click()
    panel = p.locator('.hv-cloud')
    panel.locator('[type=url]').fill(f'http://127.0.0.1:{server.server_port}')
    key=panel.locator('[type=password]')
    key.fill('rejected')
    panel.get_by_text('Connect',exact=True).click()
    expect(panel.locator('[role=alert]')).to_contain_text('Check your API key')
    expect(key).to_have_value('')
    key.fill('fake-local')
    panel.get_by_text('Connect',exact=True).click()
    with p.context.expect_page(timeout=8500) as opened:
        panel.get_by_text('Open workspace',exact=False).click()
    remote=opened.value
    expect(remote.get_by_text('Local test workspace')).to_be_visible()
    assert remote.evaluate("!window.dsBotApp && !window.require && !window.process")
    print('PASS service window without DS preload, key or cookies')
    remote.close()
    panel.get_by_text('Scout').click()
    panel.locator('textarea').fill('Prepare checklist')
    panel.get_by_text('Start task').click()
    expect(panel.locator('output')).to_contain_text('Which platform?')
    harness.shot(p,'question')
    panel.locator('textarea').fill('Linux')
    panel.get_by_text('Follow up').click()
    expect(panel.locator('output')).to_contain_text('Linux checklist ready.')
    harness.shot(p,'result')
    assert Local.sent == [('/api/v1/tasks',{'bot':'bot1','input':'Prepare checklist'}),
                          ('/api/v1/tasks/t1/messages',{'input':'Linux'})]
    panel.get_by_text('Back to bots').click()
    panel.get_by_placeholder('Task ID').fill('t1')
    panel.get_by_text('Resume task').click()
    expect(panel.locator('output')).to_contain_text('Linux checklist ready.')
    print('PASS resume existing task by ID')
    panel.get_by_text('Disconnect').click()
    expect(key).to_have_value('')
    print('PASS Rakazo fixture 401 -> models -> create -> task SSE -> follow-up -> result -> disconnect')
    p.emulate_media(reduced_motion='reduce')
    tabs.get_by_text('Chats').click()
    assert not p.evaluate("document.body.classList.contains('hv-changing')")
    print('PASS reduced motion skips tab animation')
    expect(group).to_be_visible()
    assert not failures,failures

def exercise(p):
    try:
        check(p)
    except Exception:
        harness.shot(p,'failure')
        raise

def restart(p):
    team=Path(api(p,'folders')['team'])
    assert team.name=='产品 Studio'
    state=api(p,'state',since=0)
    assert state['rooms'][0]['workDir']==str(team/'Design')
    assert not state['computer']['enabled']
    print('PASS restart preserves team + group workspace and disabled computer')

if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',0),Local) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        harness.exercise=exercise
        harness.restart=restart
        harness.main()
        server.shutdown()
