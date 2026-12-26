"""Linux only. Kill only a verified test host in this runner's temporary home."""
import os
from pathlib import Path
import signal
import sys
import time

import psutil
from playwright.sync_api import Error, expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rakazo'))
from replay_native import api, harness as h

baseline = '--baseline' in sys.argv
draft = '尚未发送的第二份草稿'
question = '请核对第一份草图。'
room = 'Studio'
driver = h.desktop


def desktop(pw, home, run):
    return driver(pw, home, lambda p: run(p, home) if run is exercise else run(p))


def engine(home):
    hosts = []
    for proc in psutil.Process().children(recursive=True):
        try:
            if Path(proc.exe()) != h.APP / 'resources/primary-runtime/dependencies/node/bin/node':
                continue
            if (Path(proc.cwd()) == home / '.ds-bot/profiles/ds-bot'
                    and str(h.APP / 'resources/app/src/host.mjs') in proc.cmdline()
                    and Path(proc.parent().exe()) == h.APP / 'dsbot'
                    and Path(proc.parent().cwd()) == home):
                hosts.append(proc)
        except psutil.NoSuchProcess:
            continue
    if len(hosts) != 1:
        raise RuntimeError(f'expected one test host, found {len(hosts)}')
    return hosts[0]


def crash(home):
    proc = engine(home)
    import ctypes
    libc = ctypes.CDLL(None)
    fd = libc.pidfd_open(proc.pid, 0)
    if fd < 0:
        raise RuntimeError('pidfd_open failed')
    try:
        if proc != engine(home):
            raise RuntimeError('process changed')
        if libc.pidfd_send_signal(fd, signal.SIGKILL, None, 0) != 0:
            raise RuntimeError('pidfd_send_signal failed')
    finally:
        os.close(fd)
    return time.monotonic()


def wait(context, predicate):
    deadline = time.monotonic() + 30
    poll = context.browser.new_browser_cdp_session()
    while time.monotonic() < deadline:
        poll.send("Browser.getVersion")
        for p in context.pages:
            try:
                if predicate(p):
                    p.set_default_timeout(7000)
                    return p
            except Error:
                pass
        time.sleep(.15)
    raise TimeoutError('expected desktop view')


def ready(context, previous):
    return wait(context, lambda p: p.url.startswith('http://127.0.0.1:') and p.evaluate('performance.timeOrigin') != previous
                and p.locator('.bt-side').is_visible())


def check_approval(p, stage):
    h.prefs(p, 'Plugins')
    row = p.locator('.dsb-plug-row').filter(has_text='Hivebot Motion')
    expect(row).to_contain_text('Approval needed')
    print('Motion plugin still requires explicit approval:', stage)
    h.shot(p, stage)
    h.close(p)


def history(p, calls, messages):
    p.locator('.bt-row').filter(has_text=room).click()
    expect(p.locator('.bt-ububble').filter(has_text=question)).to_have_count(1)
    expect(p.locator('.dsb-composer textarea')).to_have_value(draft)
    p.wait_for_timeout(950)
    assert h.Replay.calls == calls
    assert messages == p.locator('.bt-bubble').all_inner_texts()
    print('one original message, draft retained, no extra requests', calls)


def exercise(p, home):
    check_approval(p, 'initial-permission')
    lead = api(p, 'state', since=0)['bots'][0]['id']
    api(p, 'update-bot', id=lead, name='Lead', model=h.MODEL)
    p.wait_for_timeout(700)
    api(p, 'create-bot', name='Scout', role='Research', instructions='Keep replies concise.', model=h.MODEL)
    p.wait_for_timeout(1600)
    members = [b['id'] for b in api(p, 'state', since=0)['bots']]
    assert len(members) == 2
    api(p, 'create-room', name=room, members=members, admin=lead, greet=False)
    p.locator('.bt-row').filter(has_text=room).click()
    p.wait_for_timeout(750)
    h.send(p, question)
    p.locator('.dsb-composer textarea').fill(draft)
    p.wait_for_timeout(1300)
    h.shot(p, 'before')
    messages = p.locator('.bt-bubble').all_inner_texts()
    assert messages
    calls = h.Replay.calls
    assert calls > 0
    context, previous = p.context, p.evaluate('performance.timeOrigin')
    start = crash(home)
    if not baseline:
        p = ready(context, previous)
        print('automatic return in seconds', round(time.monotonic() - start, 2))
        engine(home)
        history(p, calls, messages)
        h.shot(p, 'returned')
        check_approval(p, 'restored-permission')
        previous = p.evaluate('performance.timeOrigin')
        elapsed = crash(home) - start
        assert elapsed < 60
        print('second crash inside cooldown')
    failed = wait(context, lambda q: q.url.startswith('file:') and q.locator('[data-act=retry]:visible').count() == 1)
    failed.wait_for_timeout(4500)
    expect(failed.locator('[data-act=retry]:visible')).to_have_text('Try again')
    print('failure actions', failed.locator('button:visible').all_text_contents())
    h.shot(failed, 'manual')
    if baseline:
        return
    failed.locator('[data-act=retry]:visible').click()
    p = ready(context, previous)
    history(p, calls, messages)
    h.send(p, '新的检查，请回复。')
    assert h.Replay.calls == calls + 1
    print('manual retry accepted new request once')
    h.shot(p, 'continued')


def restart(p):
    if not baseline:
        p.locator('.bt-row').filter(has_text=room).click()
        expect(p.locator('.bt-ububble')).to_have_count(2)
        print('full relaunch retained both messages')


if __name__ == '__main__':
    h.desktop, h.exercise, h.restart = desktop, exercise, restart
    h.main()
