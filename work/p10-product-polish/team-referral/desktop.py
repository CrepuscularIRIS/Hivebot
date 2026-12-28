"""Referral links on a private disposable service."""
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
    if url.hostname!='127.0.0.1' or url.scheme!='http' or fixture['email'] not in ('orchard@account.test','pear@account.test'):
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
    press('Referrals')
    status('Free months earned')
    if fixture['stage']=='owner':
        save('offer')
        press('Show my link')
        press('Copy link')
        status('Copied')
        import subprocess
        value=subprocess.check_output([sys.executable,'-c',
            "import tkinter as t; r=t.Tk(); r.withdraw(); print(r.clipboard_get(),end='')"]).decode()
        assert value.startswith(fixture['origin']+'/sign-up?ref=') and value in d.inner_text()
        press('Hide')
        expect(d).not_to_contain_text('/sign-up')
        print('PASS displayed sign-up link copied into private X clipboard and hidden')
    else:
        status("Eligible trial length in days · 7")
        for cancel in [True,False]:
            fill('Referral link from another organization',fixture['link'])
            press('Review referral')
            status('permanently associate')
            save('confirm' if not cancel else 'review')
            if cancel:
                press('Cancel')
                status('Free months earned')
            else:
                press('Submit referral')
                status('Submitted.')
                status('Eligible trial length in days · 14')
                status('Free months earned · 0')
                save('submitted')
    press('Sign out')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
