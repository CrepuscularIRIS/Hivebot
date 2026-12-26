"""Actual first-use UI. Every run has a fresh HOME and no configured provider."""
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rakazo'))
from replay_native import api, harness as h

desktop = (os.environ['INNER'], os.environ['INNER_AUTH'])


def inspect(p, local, narrow=False):
    errors = []
    p.on('pageerror', lambda error: errors.append(str(error)))
    if narrow:
        p.set_viewport_size({'width': 680, 'height': 730})
        p.emulate_media(reduced_motion='reduce')
    link = p.get_by_role('button', name='Explore Hive Desk')
    model = p.get_by_text('Open settings to set up a custom model', exact=True)
    expect(model).to_be_visible()
    expect(p.get_by_text('Sign in to DeepSeek', exact=True)).to_be_visible()
    state = lambda: api(p, 'state', since=0)
    before = state()
    assert not before['computer']['enabled'] and not before['bots'][0].get('model')
    name = 'small' if narrow else 'local' if local else 'connector'
    p.wait_for_timeout(1500)
    h.shot(p, name)
    if not local:
        expect(link).to_have_count(0)
        print('PASS no local action in connector mode')
        return
    expect(link).to_be_visible()
    assert link.bounding_box()['x'] >= 0
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if narrow:
        link.focus()
        link.press('Enter')
    else:
        link.click()
    expect(p.locator('.hv-screen')).to_have_attribute('data-control', 'false')
    p.keyboard.press('Escape')
    expect(p.locator('.hv-screen')).to_have_count(0)
    expect(link).to_be_visible()
    after = state()
    assert not after['computer']['enabled'] and not after['bots'][0].get('model')
    assert [b['id'] for b in before['bots']] == [b['id'] for b in after['bots']]
    assert not errors, errors
    model.click()
    expect(p.get_by_role('button', name='Add a provider', exact=True)).to_be_visible()
    h.shot(p, name + '-providers')
    print('PASS', name, 'view only, no bot/model/permission change, original settings still open')


with sync_playwright() as pw:
    for local in (True, False):
        with TemporaryDirectory(prefix='sand-') as folder:
            home = Path(folder)
            for d in ('run', 'tmp'):
                (home / d).mkdir(mode=0o700)
            h.desktop(pw, home, lambda p: inspect(p, local), nested=desktop if local else None)
            if local:
                h.desktop(pw, home, lambda p: inspect(p, True, True), nested=desktop)
print('PASS')
