"""Exercise the released ZIP through a disposable Linux DS Bot desktop.

Run via xvfb-run as described in README. No integration with a user's desktop,
no customer keys, no hosted inference. Only the model response is a fixture.
"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from zipfile import ZipFile
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from contextlib import closing

import websocket

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[3]
APP = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
ZIP = ROOT / 'downloads/hivebot-sand.zip'
OUT.mkdir(exist_ok=True, parents=True)
MODEL = 'litellm/ui-replay'
ROOM = 'Hivebot · Design'
REPLIES = [
    '早上好，我是 Lead。今天想先看哪一部分？',
    '我整理了两种侧栏布局。',
    '交互稿已更新，等你看。',
    '输入框的边距已经对齐。',
    '窄窗口也能正常切换。',
    '深色模式的对比度已复核。',
    '可以从一条真实的操作路径开始。\n\n1. 选一个群聊，输入消息。\n2. 发送后观察头像和回复。\n3. 点顶部的群名，打开成员面板。',
    '好。先看消息入场，再打开搜索。\n\n你可以按 Esc 收起搜索框，草稿会留在原来的会话里。',
    '收到。新消息会轻轻上浮，翻阅历史记录时保持静止。',
]


class Replay(BaseHTTPRequestHandler):
    calls = 0

    def log_message(self, *args):
        pass

    def do_POST(self):
        self.rfile.read(int(self.headers['Content-Length']))
        index = Replay.calls
        Replay.calls += 1
        answer = REPLIES[min(index, len(REPLIES) - 1)]
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.end_headers()
        time.sleep(1.35 if index >= 6 else .1)
        for offset in range(0, len(answer) + 4, 4):
            chunk = {'id': 'chatcmpl-demo', 'model': 'ui-replay', 'object': 'chat.completion.chunk',
                     'created': int(time.time()), 'choices': [{'index': 0, 'delta': {
                         'role': 'assistant', 'content': answer[offset:offset + 4]},
                         'finish_reason': 'stop' if offset >= len(answer) else None}]}
            self.wfile.write(('data: ' + json.dumps(chunk) + '\n\n').encode())
            self.wfile.flush()
            time.sleep(.045)
        self.wfile.write(b'data: [DONE]\n\n')


def desktop(pw, home, run, *, nested=None):
    env = dict(PATH='/usr/bin:/bin', LANG='en_US.UTF-8', DISPLAY=os.environ['DISPLAY'],
               HOME=str(home), TMPDIR=str(home / 'tmp'), XDG_RUNTIME_DIR=str(home / 'run'),
               DS_BOT_SHELL_DATA=str(home / 'shell'), DS_BOT_HOME=str(home / '.ds-bot'),
               DS_BOT_WORKSPACE=str(home / 'workspace'), DS_BOT_TELEMETRY_DISABLED='1',
               DSH_TELEMETRY_DISABLED='1', DSH_LITELLM_API_KEY='offline-fixture',
               GSETTINGS_BACKEND='memory', NO_AT_BRIDGE='1',
               PULSE_SERVER='unix:' + str(home / 'run/no-audio'),
               DBUS_SESSION_BUS_ADDRESS='unix:path=' + str(home / 'run/no-bus'))
    if nested:
        env.update(HIVE_CU_DISPLAY=nested[0], HIVE_CU_AUTH=nested[1])
    if 'XAUTHORITY' in os.environ:
        env['XAUTHORITY'] = os.environ['XAUTHORITY']
    if Path('/opt/google/chrome/chrome-sandbox').exists():
        env['CHROME_DEVEL_SANDBOX'] = '/opt/google/chrome/chrome-sandbox'
    log = home / 'log'
    with log.open('w') as output:
        proc = subprocess.Popen([APP / 'dsbot', '--remote-debugging-port=0', '--disable-gpu',
                                 '--mute-audio', '--lang=en-US'], cwd=home, env=env, stdout=output, stderr=output)
    browser = None
    try:
        started = time.monotonic()
        for _ in range(200):
            match = re.search(r'DevTools listening on (ws://127.0.0.1:\d+/devtools/browser/[\w-]+)',
                              log.read_text(errors='replace'))
            if match:
                break
            time.sleep(.1)
        assert match, f'No isolated Electron endpoint after {time.monotonic()-started:.1f}s, exit={proc.poll()}'
        endpoint = time.monotonic()
        browser = pw.chromium.connect_over_cdp(match[1])
        cdp = browser.new_browser_cdp_session()
        for _ in range(300):
            cdp.send("Browser.getVersion")
            pages = [p for p in browser.contexts[0].pages if p.url.startswith('http://127.0.0.1:')]
            if pages:
                break
            time.sleep(.1)
        if not pages:
            # No window titles, URLs, logs or CDP endpoints in public CI output.
            counts = [len(ctx.pages) for ctx in browser.contexts]
            raise AssertionError(f'Team window missing, exit={proc.poll()}, pages per context={counts}, '
                                 f'endpoint after {endpoint-started:.1f}s, waited {time.monotonic()-endpoint:.1f}s')
        page = pages[0]
        page.set_default_timeout(7000)
        page.locator('.bt-side').wait_for()
        page.wait_for_timeout(850)
        run(page)
    finally:
        if browser and browser.is_connected():
            with closing(websocket.create_connection(match[1], timeout=4, suppress_origin=True)) as ws:
                ws.send(json.dumps({'id': 1, 'method': 'Browser.close'}))
        try:
            proc.wait(timeout=4)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=8)


def prefs(p, tab):
    # The first-use guide can mount after the settings navigation is already
    # visible. Handle only its own Skip button, including during click retries.
    skip = p.locator('.bt-tour-layer .bt-tour-skip')
    p.add_locator_handler(skip, lambda: skip.click(), times=1)
    p.locator('.bt-account').first.click()
    p.locator('.bt-menu').get_by_text('Settings', exact=True).click()
    p.locator('.bt-settings-nav').get_by_text(tab, exact=True).click()


def close(p):
    p.keyboard.press('Escape')
    p.wait_for_timeout(450)
    p.mouse.move(970, 640)


def choose(p, label='Hivebot Sand', mode='Light'):
    prefs(p, 'Appearance')
    p.locator('button.bt-look-theme').filter(has_text=label).click()
    p.get_by_text(mode + ' mode', exact=True).first.click()
    p.wait_for_timeout(300)
    close(p)


def shot(p, name):
    p.wait_for_timeout(380)
    p.screenshot(path=OUT / (name + '.png'))


def send(p, message):
    entry = p.locator('.dsb-composer textarea')
    entry.fill(message)
    entry.press('Enter')
    p.locator('.bt-typing').wait_for()
    p.locator('.bt-typing').wait_for(state='hidden')
    p.wait_for_timeout(430)


def track(p):
    # Watch browser animation lifecycles without modifying the application.
    p.evaluate("""() => {
      window.measured = []
      const recorded = new WeakSet()
      function sample() {
        for (const a of document.getAnimations()) {
          if (recorded.has(a)) continue
          recorded.add(a)
          const name = a.id || a.animationName || ''
          if (/^(hs-|hive-|bt-row-hive)/.test(name))
            measured.push([name, a.effect.getTiming().duration, a.effect.target.className])
        }
        requestAnimationFrame(sample)
      }
      sample()
    }""")


def exercise(p):
    def api(endpoint, **payload):
        result = p.evaluate("""async data => (await fetch('/api/bot', {method:'POST',
          headers:{'content-type':'application/json'},body:JSON.stringify(data)})).json()""",
                            dict(endpoint=endpoint, payload=payload))
        assert result['ok'], endpoint
        return result.get('value')

    assert [m['ref'] for m in api('state', since=0)['models'] if m['ref'] == MODEL]
    prefs(p, 'Plugins')
    row = p.locator('.dsb-plug-row').filter(has_text='Hivebot Motion')
    expect(row).to_contain_text('Approval needed')
    row.get_by_text('Approve', exact=True).click()
    expect(row).to_contain_text('Active')
    print('Approval needed -> Active via Settings > Plugins')
    close(p)
    lead = api('state', since=0)['bots'][0]['id']
    api('update-bot', id=lead, model=MODEL, name='Lead')
    for name, role in [('Scout', 'Research'), ('Plan', 'Design'), ('Build', 'Engineering'),
                       ('Verify', 'Review'), ('Expert', 'Visual design')]:
        p.wait_for_timeout(850)
        api('create-bot', name=name, role=role, instructions='Keep replies concise.', model=MODEL)
    p.wait_for_timeout(1700)
    bots = api('state', since=0)['bots']
    api('create-room', name=ROOM, members=[b['id'] for b in bots], admin=lead, greet=False)
    print('6 native bots, 1 room, replay calls before chat', Replay.calls)
    group = p.locator('.bt-row').filter(has_text=ROOM)
    group.click()
    p.wait_for_timeout(600)
    send(p, '今天的界面演示，先看什么？')
    send(p, '先看消息，再试试搜索。')
    p.mouse.move(970, 640)
    shot(p, 'before')
    choose(p)
    shot(p, 'light')
    expect(p.locator('.bt-ububble').first).to_have_css('height', '38px')
    expect(p.locator('.bt-ububble').first).to_have_css('border-radius', '19px')
    expect(p.locator('.bt-tile')).to_have_css('height', '54px')
    expect(p.locator('.dsb-composer')).to_have_css('height', '44px')
    print('Sand light: user bubble 38px/r19, main bot 54px, composer 44px')
    track(p)
    p.locator('.bt-tile').click()
    p.wait_for_timeout(450)
    send(p, '请说说消息的入场效果。')
    print('DM animations', p.evaluate('measured'))
    assert p.evaluate("measured.filter(a=>a[0]==='hive-arrive').length") == 2
    p.evaluate('measured.length=0')
    group.click()
    p.wait_for_timeout(520)
    assert p.evaluate("measured.some(a=>a[0]==='hive-switch')")
    assert not p.evaluate("measured.some(a=>a[0]==='hive-arrive')")
    p.locator('.dsb-composer textarea').fill('这条草稿暂时不发送。')
    p.locator('.bt-tile').click()
    p.wait_for_timeout(480)
    group.click()
    p.wait_for_timeout(480)
    expect(p.locator('.dsb-composer textarea')).to_have_value('这条草稿暂时不发送。')
    p.locator('.dsb-composer textarea').fill('')
    p.locator('.bt-side-collapse').click()
    p.locator('.bt-title-toggle').click()
    p.wait_for_timeout(500)
    p.locator('.bt-side-top').get_by_role('button', name='Search', exact=True).click()
    shot(p, 'search')
    close(p)
    choose(p, mode='Dark')
    shot(p, 'dark')
    expect(p.locator('.bt-ububble').first).to_have_css('color', 'rgb(245, 245, 245)')
    p.locator('.bt-pill').click()
    shot(p, 'details')
    close(p)
    print('Switch without history replay, draft retention, collapse, search, dark, details OK')
    print('UI motion', p.evaluate('measured'))
    assert p.evaluate("['hs-pane','hs-lift'].every(id=>measured.some(a=>a[0]===id))")
    p.emulate_media(reduced_motion='reduce')
    p.evaluate('measured.length=0')
    p.locator('.bt-tile').click()
    p.wait_for_timeout(500)
    group.click()
    p.wait_for_timeout(500)
    assert not p.evaluate('measured.length')
    print('Reduced motion: no Hivebot animations')
    p.emulate_media(reduced_motion='no-preference')
    choose(p, label='DeepSeek')
    expect(p.locator('.bt-ububble').first).to_have_css('border-radius', '12px')
    assert p.locator('.bt-tile').bounding_box()['height'] > 100
    p.evaluate('measured.length=0')
    p.locator('.bt-tile').click()
    p.wait_for_timeout(500)
    assert not p.evaluate('measured.length')
    print('DeepSeek restored: bubble r12, tall chief, no Hivebot animations')
    choose(p)
    group.click()
    p.wait_for_timeout(550)


def record(p):
    """Optional demo on a dedicated Xvfb screen only."""
    assert os.environ.get('XAUTHORITY', '').startswith('/tmp/xvfb-run.')
    w, h, x, y = p.evaluate('[innerWidth,innerHeight,screenX,screenY]')
    print('recording viewport', w, h, x, y)
    video = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'x11grab', '-framerate', '30',
                              '-draw_mouse', '0', '-video_size', f'{w - w % 2}x{h - h % 2}',
                              '-i', f'{os.environ["DISPLAY"]}+{x},{y}', '-an', '-c:v', 'libx264',
                              '-threads', '4', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                              str(OUT / 'preview.mp4')], stdin=subprocess.PIPE)
    try:
        p.wait_for_timeout(900)
        p.locator('.bt-side-top').get_by_role('button', name='Search', exact=True).click()
        p.wait_for_timeout(550)
        p.keyboard.type('Plan', delay=110)
        p.wait_for_timeout(700)
        close(p)
        p.locator('.bt-tile').click()
        p.wait_for_timeout(730)
        p.locator('.bt-row').filter(has_text=ROOM).click()
        p.wait_for_timeout(680)
        p.locator('.dsb-composer textarea').click()
        for letter in '消息出现时有什么变化？':
            p.keyboard.insert_text(letter)
            p.wait_for_timeout(95)
        p.wait_for_timeout(280)
        p.locator('.dsb-send').click()
        p.mouse.move(880, 600)
        p.locator('.bt-typing').wait_for()
        p.wait_for_timeout(460)
        p.screenshot(path=OUT / 'typing.png')
        p.locator('.bt-typing').wait_for(state='hidden')
        p.wait_for_timeout(630)
        p.locator('.bt-bubble').last.hover()
        p.wait_for_timeout(580)
        p.locator('.bt-pill').click()
        p.wait_for_timeout(1050)
        close(p)
        p.locator('.bt-side-collapse').click()
        p.wait_for_timeout(600)
        p.locator('.bt-title-toggle').click()
        p.wait_for_timeout(820)
    finally:
        video.communicate(b'q', timeout=12)
    assert video.returncode == 0


def restart(p):
    expect(p.locator('.bt-tile')).to_have_css('height', '54px')
    group = p.locator('.bt-row').filter(has_text=ROOM)
    group.click()
    p.wait_for_timeout(550)
    track(p)
    if os.getenv('HIVE_RECORD') == '1':
        record(p)
    else:
        send(p, '消息出现时有什么变化？')
    print('Group animations after restart', p.evaluate('measured'))
    assert p.evaluate("measured.filter(a=>a[0]==='hive-arrive').length") == 2
    p.set_viewport_size({'width': 640, 'height': 720})
    p.wait_for_timeout(650)
    shot(p, 'narrow')
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert p.locator('.dsb-composer').bounding_box()['width'] <= 640
    print('640x720: composer fits, no page overflow')


def main():
    package = json.loads((APP / 'resources/app/package.json').read_text())
    assert package['version'] == '0.4.15'
    print('DS Bot', package['version'], 'DSH', package['dependencies']['@deepseek-ai/dsh'])
    print('Theme ZIP', ZIP.name, 'sha256', hashlib.sha256(ZIP.read_bytes()).hexdigest())
    with TemporaryDirectory(prefix='sand-') as folder, sync_playwright() as pw, \
            ThreadingHTTPServer(('127.0.0.1', 0), Replay) as server:
        home = Path(folder)
        for d in ('run', 'tmp'):
            (home / d).mkdir(mode=0o700)
        Thread(target=server.serve_forever, daemon=True).start()
        bot = home / '.ds-bot'
        profile = bot / 'profiles/ds-bot'
        desktop(pw, home, lambda p: print('Fresh home, team window ready'))
        assert 'dsh-superagent' not in (profile / 'package.json').read_text()
        (profile / 'cordis.patch.yml').write_text(f"""- id: llm-pi-ai
  config:
    providers:
      litellm:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: openai-completions
        baseURL: http://127.0.0.1:{server.server_port}/v1
        displayName: Local replay
        models:
          - id: ui-replay
            contextWindow: 1000000
            input: [text]
- id: agent-default-model
  config:
    provider: litellm
    model: ui-replay
""")
        with ZipFile(ZIP) as archive:
            assert set(archive.namelist()) == {'hivebot-sand/manifest.json', 'hivebot-motion/manifest.json',
                                               'hivebot-motion/motion.mjs'}
            archive.extractall(bot / 'ui-plugins')
        desktop(pw, home, exercise)
        desktop(pw, home, restart)
        server.shutdown()
    print('PASS')


if __name__ == '__main__':
    main()
