"""AI data sharing on a private disposable service."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import sys

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'quiet-replay'),str(root/'grok-ui')]
from guard import verify

verify()
import replay as h

fixture=json.loads(Path(sys.argv[3]).read_text())


def exercise(p):
    h.prefs(p,'General')
    p.get_by_role('button',name='Open team questions',exact=True).click()
    d=p.locator('.hv-team-dialog')
    sys.path.insert(0,str(root/'inbox'))
    import inbox
    inbox.target_home=home
    from urllib.parse import urlsplit
    url=urlsplit(fixture['origin'])
    if url.hostname!='127.0.0.1' or url.scheme!='http' or fixture['email']!='orchard@account.test':
        raise ValueError('Disposable service required')
    def press(name):
        print('Open',name,flush=True)
        target=d.get_by_role('button',name=name,exact=True)
        expect(target).to_be_enabled(timeout=8000)
        inbox.click(p,target)
    def fill(name,value):
        d.get_by_label(name,exact=True).fill(value)
    def save(name):
        assert d.locator('input[type=password]').evaluate_all('(fields)=>fields.every(x=>!x.value)')
        assert d.evaluate('(d)=>d.scrollWidth<=d.clientWidth+1')
        h.shot(p,name)
    def status(text):
        expect(d).to_contain_text(text,timeout=9000)
    fill('Rakazo server',fixture['origin'])
    press('Continue')
    fill('Email',fixture['email'])
    fill('Password',fixture['password'])
    press('Sign in')
    press('Server account')
    status('Display name')
    press('AI data sharing')
    status('Undecided')
    expect(d.get_by_text('Undecided',exact=False)).to_have_count(2)
    expect(d.get_by_role('button',name='Reset all choices')).to_be_in_viewport(ratio=1)
    save('overview')
    press('Not now')
    status('Skip this optional service')
    save('optional')
    press('Cancel')
    press('Not now')
    press('Confirm')
    status('Declined')
    save('declined')
    def primary(name):
        card=d.locator('.hv-space-review').filter(has_not_text='Optional.')
        inbox.click(p,card.get_by_role('button',name=name,exact=True))
    primary('Allow')
    status('Allow this recipient')
    save('review')
    press('Confirm')
    status('Allowed')
    save('allowed')
    primary('Reset choice')
    status('Clear this choice')
    press('Confirm')
    status('Undecided')
    status('Declined')
    press('Reset all choices')
    status('Clear all your approvals')
    save('reset')
    press('Confirm')
    expect(d.get_by_text('Undecided',exact=False)).to_have_count(2)
    save('cleared')
    press('Account overview')
    status('Display name')
    press('Sign out')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
