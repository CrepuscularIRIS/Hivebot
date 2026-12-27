"""Feedback on a private disposable service."""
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
    if url.hostname!='127.0.0.1' or url.scheme!='http' or fixture['email'] !='orchard@account.test':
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
    press('Send feedback')
    description=d.get_by_label('Description',exact=True)
    expect(description).to_be_visible()
    expect(d.get_by_role('button',name='Review feedback',exact=True)).to_be_disabled()
    d.get_by_label('Feedback type',exact=True).click()
    p.get_by_text('Bug report',exact=True).last.click()
    fill('Description','Folder picker')
    press('Review feedback')
    status('Send this text')
    press('Edit')
    expect(description).to_have_value('Folder picker')
    fill('Description','Folder picker\n切换空间后保留目录')
    save('compose')
    press('Review feedback')
    status('切换空间后保留目录')
    status('Bug report')
    save('review')
    press('Confirm send')
    status('Thanks for your feedback')
    save('sent')
    press('Send another')
    expect(description).to_have_value('')
    fill('Description','Keep these notes')
    press('Review feedback')
    press('Confirm send')
    status('Feedback limit reached')
    copy=d.get_by_label('Feedback copy',exact=True)
    expect(copy).to_have_value('Keep these notes')
    expect(copy).not_to_be_editable()
    expect(d.get_by_role('button',name='Confirm send',exact=True)).to_have_count(0)
    save('quota')
    press('Account overview')
    expect(copy).to_have_count(0)
    print('PASS live 429 preserves a read-only copy with no resubmit. Leaving clears it.')
    status('Display name')
    print('PASS empty guard, review, edit, confirm and blank new report')
    press('Sign out')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
