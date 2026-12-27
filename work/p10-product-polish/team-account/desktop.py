"""Profile, sessions and export on a private disposable service."""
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
    import zipfile
    from urllib.parse import urlsplit
    url=urlsplit(fixture['origin'])
    if url.hostname!='127.0.0.1' or url.scheme!='http' or fixture['email']!='orchard@account.test':
        raise ValueError('Disposable service required')
    folder=home/'Downloads'
    folder.mkdir(exist_ok=True)
    stage=fixture['stage']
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
    fill('Password',fixture['password' if stage=='profile' else 'replacement'])
    press('Sign in')
    press('Server account')
    status('Display name')
    if stage=='delete':
        press('Delete server account')
        press('Review deletion')
        save('deletion')
        fill('Type account email',fixture['email'])
        fill('Current password',fixture['replacement'])
        d.get_by_role('checkbox').check()
        press('Permanently delete')
        status('Server account deleted')
        save('deleted')
        return
    save('overview')
    fill('Display name','Orchard editor')
    press('Change display name')
    press('Confirm')
    status('Display name updated')
    press('Sessions')
    status('Other session')
    save('sessions')
    press('Sign out other sessions')
    press('Confirm')
    status('Other sessions signed out')
    expect(d.get_by_text('Other session',exact=True)).to_have_count(0)
    press('Account overview')
    press('Passkeys')
    fill('Passkey name','Office example')
    press('Rename passkey')
    press('Confirm')
    status('Passkey renamed')
    save('passkey')
    press('Remove passkey')
    fill('Current password',fixture['password'])
    press('Confirm')
    status('No passkeys registered')
    press('Account overview')
    for cancel in (True,False):
        press('Export account data')
        if cancel:
            save('warning')
        fill('Current password',fixture['password'])
        press('Choose file')
        target=p.get_by_role('button',name='Save',exact=True)
        expect(target).to_be_visible(timeout=9000)
        directory=next(f for f in p.locator('input').all() if f.is_visible() and f.input_value().startswith('/'))
        if directory.input_value()!=str(folder):
            directory.fill(str(folder))
            p.get_by_role('button',name='Go',exact=True).click()
        expect(directory).to_have_value(str(folder))
        if cancel:
            p.get_by_role('button',name='Cancel',exact=True).last.click()
            status('Export canceled')
            assert not list(folder.glob('*.zip'))
        else:
            target.click()
            status('Account ZIP saved')
    save('exported')
    dest,=folder.glob('*.zip')
    assert dest.stat().st_mode & 0o077==0 and not list(folder.glob('*.part'))
    with zipfile.ZipFile(dest) as archive:
        assert archive.testzip() is None
        manifest=json.loads(archive.read('manifest.json'))
        assert manifest['user']['email']==fixture['email'] and manifest['user']['name']=='Orchard editor'
        assert manifest['spaces'] and all('spaces/'+s['id']+'/records.jsonl' in archive.namelist() for s in manifest['spaces'])
        for item in archive.namelist():
            data=archive.read(item)
            assert b'pear@account.test' not in data and fixture['password'].encode() not in data
    print('PASS canceled once, saved one private ZIP, CRC, email, name and space records verified, no other email or fixture password')
    press('Delete server account')
    press('Review deletion')
    press('Cancel')
    press('Change password')
    fill('Current password',fixture['password'])
    fill('New password',fixture['replacement'])
    fill('Repeat password',fixture['replacement'])
    press('Confirm')
    status('Password changed')
    save('password')
    press('Sign out')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
