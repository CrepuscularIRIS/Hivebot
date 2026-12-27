"""Isolated Linux Electron acceptance. The only input is a staged Local build."""
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Event,Thread
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

from playwright.sync_api import sync_playwright, expect


def read(path):
    return json.loads(path.read_text())


question = 'Check this workspace.'
answer = 'Workspace confirmed.'
started, release = Event(),Event()


class LocalReply(BaseHTTPRequestHandler):
    calls = 0

    def do_POST(self):
        payload = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        direct = payload.get('tools') and question in json.dumps(payload['messages'][-1])
        if direct:
            LocalReply.calls += 1
            started.set()
            release.wait(45)
        self.send_response(200)
        self.send_header("Content-Type","text/event-stream")
        self.end_headers()
        msg = dict(id="chatcmpl-space",model="ui-replay",object="chat.completion.chunk",
                   created=int(time.time()),choices=[dict(index=0,finish_reason="stop",
                   delta={"role":"assistant","content":answer if direct else 'Ready.'})])
        self.wfile.write(("data: "+json.dumps(msg)+"\n\ndata: [DONE]\n\n").encode())


@contextmanager
def desktop(app,base,*args):
    env = dict(HOME=str(base),PATH='/usr/bin:/bin',LANG='zh_CN.UTF-8',XDG_RUNTIME_DIR=str(base.parent/'run'),
               GSETTINGS_BACKEND='memory',NO_AT_BRIDGE='1',DBUS_SESSION_BUS_ADDRESS='unix:path=/nonexistent',
               PULSE_SERVER='unix:/nonexistent')
    proc = subprocess.Popen(['xvfb-run','-a','-s','-screen 0 1540x990x24 -nolisten tcp -noreset',
                             '/bin/bash',app/'launch/start.sh','--remote-debugging-port=0',*args],
                            env=env,cwd=base,start_new_session=True)
    try:
        yield proc
    finally:
        if proc.poll() is None:
            os.killpg(proc.pid,signal.SIGTERM)
            proc.wait(timeout=15)


def fixture(app,tmp,pw,port,*,multiple=False):
    base = tmp/'preview'
    root = tmp/'.hive-spaces-preview'
    index = root/'spaces.json'
    seed = Path(__file__).resolve().parents[3]/'integrations/windows/seed.py'
    subprocess.run(['/usr/bin/python3','-IB',seed,app,base,'preview'],check=True)
    (tmp/'run').mkdir(mode=0o700)
    (base/'.ds-bot/.credentials.yaml').write_text('version: 1\nrefs:\n  DSH_LITELLM_API_KEY: inert-fixture\n')
    # Use loopback SSE for the original composer. No external provider.
    profile = base/'.ds-bot/profiles/ds-bot'
    profile.mkdir(parents=True)
    (profile/'cordis.patch.yml').write_text(f"""- id: llm-pi-ai
  config:
    providers:
      litellm:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: openai-completions
        baseURL: http://127.0.0.1:{port}/v1
        displayName: Local fixture
        models:
          - id: ui-replay
            contextWindow: 1000000
            input: [text]
- id: agent-default-model
  config:
    provider: litellm
    model: ui-replay
""")
    (base/'DS Bot/original.txt').write_text('original')
    sessions = set()

    def connect(proc,home,label):
        shell = home/'.config/DS Bot'
        for _ in range(300):
            assert proc.poll() is None, 'premature exit'
            time.sleep(.15)
            try:
                pid = os.readlink(shell/'SingletonLock').rsplit('-',1)[1]
                if pid in sessions or Path('/proc',pid,'exe').resolve()!=app/'dsbot':
                    continue
                assert b'--remote-debugging-port=0' in Path('/proc',pid,'cmdline').read_bytes()
                port = (shell/'DevToolsActivePort').read_text().splitlines()[0]
                if port not in sessions:
                    break
            except (OSError,IndexError):
                continue
        else:
            raise RuntimeError('missing new Electron process')
        sessions.update([pid,port])
        browser = pw.chromium.connect_over_cdp('http://127.0.0.1:'+port)
        for _ in range(150):
            p = next((p for p in browser.contexts[0].pages if p.locator('.hv-tabs').count()),None)
            if p:
                break
            time.sleep(.2)
        assert p
        p.set_default_timeout(7500)
        trigger = p.locator('.hv-space-trigger')
        expect(trigger).to_have_text(label)
        p.wait_for_timeout(900)
        if index.exists():
            for _ in range(60):
                if read(index)['active']==('main' if home==base else home.name):
                    break
                time.sleep(.1)
            assert read(index)['active']==('main' if home==base else home.name)
        assert (home/'DS Bot/Hive Desk').is_dir()
        assert read(shell/'locations.json')['dataDir']==str(home/'.ds-bot')
        state = read(home/'.ds-bot/bot/state.json')
        assert state['bots'] and (multiple or len(state['bots'])==1)
        print('PASS first paint label, profile and Hive Desk',label)
        return p,p.locator('.hv-spaces'),next(iter(state['bots'])),pid

    return base, root, index, connect


def exercise(app,out,tmp,pw,port):
    base, root, index, connect = fixture(app,tmp,pw,port)

    def button(s):
        q.get_by_role('button',name=s,exact=True).click()

    def shot(name):
        p.wait_for_timeout(380)
        q.screenshot(path=out/(name+'.png'))

    def menu():
        p.locator('.hv-space-trigger').click()
        expect(q.locator('[data-active=true]')).to_have_count(1)

    def switch(name):
        button(name)
        q.get_by_role('button',name='切换空间',exact=True).click(no_wait_after=True)

    with desktop(app,base) as proc:
        p,q,first,_ = connect(proc,base,'Hivebot')
        reply = p.evaluate("""async id => (await fetch('/api/bot', {method:'POST',
            headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:'update-bot',
            payload:{id,model:'litellm/ui-replay',name:'Lead'}})})).json()""",first)
        assert reply['ok']
        p.locator('textarea').fill(question)
        p.locator('textarea').press('Enter')
        assert started.wait(15)
        menu()
        button('新建私有空间')
        q.locator('input').fill(' hiveBOT ')
        button('保存')
        expect(q.get_by_role('alert')).to_contain_text('名称已被使用')
        q.locator('input').fill('复盘')
        q.locator('input').press('Enter')
        button('重命名 复盘')
        q.locator('input').fill('交叉验收')
        button('保存')
        expect(q.locator('.hv-space-row')).to_have_count(2)
        shot('picker')
        other = root/read(index)['rows'][1]['id']
        assert not (other/'.ds-bot/.credentials.yaml').exists()
        assert not (other/'.ds-bot/bot').exists()
        button('交叉验收')
        expect(q.get_by_role('alert')).to_contain_text('请先结束运行中的任务')
        shot('busy')
        release.set()
        p.keyboard.press('Escape')
        expect(p.get_by_text(answer,exact=True).first).to_be_visible(timeout=15000)
        print('PASS switch refused during real Host turn with loopback model')
        p.locator('textarea').fill('仅初始空间保留的草稿')
        p.wait_for_timeout(1100)
        menu()
        button('交叉验收')
        expect(q.get_by_role('button',name='切换空间',exact=True)).to_be_visible()
        shot('confirm')
        button('取消')
        assert read(index)['active']=='main'
        print('PASS duplicate blocked, create, rename, no inherited state or credentials, cancel switch')
        switch('交叉验收')
        p,q,second,pid = connect(proc,other,'交叉验收')
        assert first!=second and not (other/'DS Bot/original.txt').exists()
        assert 'inert-fixture' not in (other/'.ds-bot/.credentials.yaml').read_text()
        expect(p.locator('textarea')).to_have_value('')
        assert not p.get_by_text(answer,exact=True).count()
        (other/'DS Bot/Hive Desk/private.txt').write_text('private')
        menu()
        assert not q.locator('button[aria-label^="归档"]').count()
        shot('isolated')
        print('PASS independent Chief session, workspace, draft, credential file and protected current/original')
        os.kill(int(pid),signal.SIGTERM)
        proc.wait(timeout=25)
    with desktop(app,base) as proc:
        p,q,again,_ = connect(proc,other,'交叉验收')
        assert second==again
        menu()
        switch('Hivebot')
        p,q,original,_ = connect(proc,base,'Hivebot')
        assert first==original and (base/'DS Bot/original.txt').read_text()=='original'
        assert not (base/'DS Bot/Hive Desk/private.txt').exists()
        expect(p.locator('textarea')).to_have_value('仅初始空间保留的草稿')
        expect(p.get_by_text(answer,exact=True)).to_have_count(1)
        assert LocalReply.calls == 1
        print('PASS restart selected space, switch back, original Chief and unsent text restored')
        menu()
        button('归档 交叉验收')
        button('归档空间')
        q.locator('summary').click()
        shot('archived')
        assert read(index)['rows'][1]['archived']
        button('恢复')
        expect(q.locator('details')).to_have_count(0)
        assert not read(index)['rows'][1]['archived']
        assert (other/'DS Bot/Hive Desk/private.txt').read_text()=='private'
        print('PASS archive and restore retains private files')


if __name__=='__main__':
    os.umask(0o077)
    app,out = [Path(v).resolve() for v in sys.argv[1:]]
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(prefix='hive-spaces-test-') as tmp, sync_playwright() as pw:
        with ThreadingHTTPServer(('127.0.0.1',0),LocalReply) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                exercise(app,out,Path(tmp),pw,server.server_port)
            finally:
                release.set()
                server.shutdown()
