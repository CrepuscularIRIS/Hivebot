"""Exercise account options only against a disposable loopback service."""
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
    stage=fixture['stage']
    def press(name):
        target=d.get_by_role('button',name=name,exact=True)
        expect(target).to_be_enabled(timeout=8000)
        inbox.click(p,target)
    def prepare():
        d.get_by_label('Rakazo server').fill(fixture['origin'])
        press('Continue')
    def options():
        press('Register or reset password')
        expect(d.locator('.hv-team-entry')).to_be_visible()
    def register(mismatch=False):
        d.get_by_label('Display name').fill('Orchard reader')
        d.get_by_label('Email',exact=True).fill(fixture['email'])
        d.get_by_label('New password').fill(fixture['password'])
        d.get_by_label('Repeat password').fill(fixture['password']+('1' if mismatch else ''))
        press('Create account')
    def save(name):
        assert d.locator('input[type=password]').evaluate_all('(fields)=>fields.every(x=>!x.value)')
        assert d.evaluate('(d)=>d.scrollWidth<=d.clientWidth+1')
        h.shot(p,name)
    prepare()
    if stage=='return':
        d.get_by_label('Email').fill(fixture['email'])
        d.get_by_label('Password').fill(fixture['password'])
        press('Sign in')
        expect(d).to_contain_text('Server templates')
        save('verified')
        press('Sign out')
        print('PASS verified account signed in on a fresh desktop')
        return
    options()
    press('Register')
    register(True)
    expect(d).to_contain_text('Passwords do not match')
    save('mismatch')
    register()
    if stage=='verified':
        expect(d).to_contain_text('Check your inbox')
        save('check-mail')
        press('Back to sign in')
        press('Change server')
        print('PASS mailbox verification prompt, password fields removed')
        return
    expect(d).to_contain_text('Server templates')
    save('registered')
    press('Sign out')
    prepare()
    options()
    press('Register')
    register()
    expect(d).to_contain_text('If already registered')
    save('duplicate')
    prepare()
    options()
    press('Forgot password')
    d.get_by_label('Email',exact=True).fill(fixture['email'])
    press('Send reset email')
    expect(d).to_contain_text('If the account can receive')
    save('recovery')
    press('Back to sign in')
    press('Change server')
    print('PASS mismatched password blocked, immediate session, duplicate handled, recovery requested once')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
