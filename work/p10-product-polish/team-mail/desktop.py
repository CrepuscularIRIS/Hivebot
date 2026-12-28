"""Workspace mail on a private disposable service."""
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
        field=d.get_by_role('textbox',name=name,exact=True) if name=='Body' else d.get_by_label(name,exact=True)
        field.fill(value)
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
    press('Workspace mail')
    status('Delivery checklist')
    save('inbox')
    d.get_by_text('Manage labels',exact=True).click()
    fill('New label','Delivery')
    press('Add label')
    press('Confirm change')
    status('Mailbox updated')
    press('Back to list')
    def thread():
        status('Delivery checklist')
        inbox.click(p,d.locator('.hv-mail-row').first)
        status('Confirm folder selection')
    thread()
    press('+ Delivery')
    press('Confirm change')
    status('Mailbox updated')
    press('Back to list')
    thread()
    press('Mark read')
    status('Mailbox updated')
    press('Back to list')
    thread()
    status('Mark unread')
    save('thread')
    press('Reply')
    expect(d.get_by_label('To',exact=True)).to_have_value('peer@orchard.test')
    fill('Body','Selected folder')
    press('Back to list')
    status('Delivery checklist')
    press('Compose')
    expect(d.get_by_role('textbox',name='Body',exact=True)).to_have_value('')
    fill('Body','Independent draft')
    fill('To','Peer <peer@Orchard.test>, "Team, Day" <day@orchard.test>')
    review=d.get_by_role('button',name='Review email',exact=True)
    expect(review).to_be_disabled()
    status('Add a subject')
    fill('Subject','Delivery plan')
    fill('Cc','peer@orchard.test')
    expect(review).to_be_disabled()
    status('Remove duplicate recipients')
    save('duplicate')
    fill('Cc','morning@orchard.test evening@orchard.test')
    press('Review email')
    status('peer@orchard.test, day@orchard.test')
    status('morning@orchard.test, evening@orchard.test')
    status('Delivery plan')
    save('recipients')
    press('Edit')
    expect(d.get_by_role('textbox',name='Body',exact=True)).to_have_value('Independent draft')
    print('PASS subject and duplicate checks, two recipients and two copies reviewed without sending')
    press('Back to list')
    thread()
    press('Resume draft')
    expect(d.get_by_role('textbox',name='Body',exact=True)).to_have_value('Selected folder')
    print('PASS independent new and reply drafts')
    press('Review email')
    status('This sends an external email')
    press('Edit')
    expect(d.get_by_role('textbox',name='Body',exact=True)).to_have_value('Selected folder')
    fill('Body','Selected team folder')
    press('Review email')
    status('Selected team folder')
    save('review')
    press('Confirm send')
    status('The service accepted the email')
    press('Back to list')
    thread()
    status('Selected team folder')
    save('reply')
    expect(d.get_by_role('button',name='Resume draft',exact=True)).to_have_count(0)
    press('Back to list')
    press('Resume draft')
    expect(d.get_by_role('textbox',name='Body',exact=True)).to_have_value('Independent draft')
    press('Discard')
    press('Confirm discard')
    status('Delivery checklist')
    expect(d.get_by_role('button',name='Compose',exact=True)).to_be_visible()
    print('PASS sent reply cleared independently. Explicitly discarded new draft.')
    print('PASS label, explicit read receipt, reply, edit and conversation readback')
    press('Sign out')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
