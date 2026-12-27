"""Real service sign-in and template sharing on an isolated Linux desktop."""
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
    rows=d.locator('.hv-tpl-row')
    row=rows.filter(has_text='Orchard editor')
    def press(name):
        target=d.get_by_role('button',name=name,exact=True)
        expect(target).to_be_enabled(timeout=10000)
        inbox.click(p,target)
    def login(who):
        print('Role',who)
        d.get_by_label('Rakazo server').fill(fixture['origin'])
        press('Continue')
        d.get_by_label('Email').fill(fixture[who])
        d.get_by_label('Password').fill(fixture['password'])
        press('Sign in')
        press('Server templates')
        expect(d.get_by_label('Filter templates')).to_be_visible()
        if who!='admin':
            expect(d.get_by_role('button',name='Pending',exact=True)).to_have_count(0)
    def open_editor():
        expect(row).to_have_count(1)
        inbox.click(p,row)
        expect(d.locator('.hv-tpl-content')).to_be_visible()
    def save(name):
        assert d.evaluate('(d)=>d.scrollWidth<=d.clientWidth+1')
        h.shot(p,name)
    login('owner')
    press('My bots')
    open_editor()
    inbox.click(p,d.get_by_text('Weekly digest',exact=True))
    expect(d).to_contain_text('Lead with decisions.')
    expect(d).not_to_contain_text('Excluded')
    save('draft')
    for decision in ['Cancel','Confirm']:
        d.get_by_label('Summary',exact=True).fill('Friday overview')
        press('Submit for review')
        press(decision)
        if decision=='Cancel':
            open_editor()
    expect(d).to_contain_text('Sent for review')
    press('Sign out')
    login('reader')
    expect(row).to_have_count(0)
    press('Sign out')
    login('admin')
    press('Pending')
    open_editor()
    press('Approve')
    save('review')
    press('Confirm')
    expect(d).to_contain_text('Listed on this server')
    press('Sign out')
    login('reader')
    d.get_by_label('Filter templates').fill('Friday overview')
    expect(rows).to_have_count(1)
    save('catalog')
    open_editor()
    d.get_by_label('Bot name',exact=True).fill('Orchard copy')
    press('Create bot')
    save('create')
    press('Confirm')
    expect(d).to_contain_text('Bot created on this server. Routines are paused.')
    press('Back to list')
    expect(row).to_contain_text('Created')
    open_editor()
    expect(d).to_contain_text('Already created in this space')
    press('Sign out')
    login('owner')
    press('My bots')
    open_editor()
    press('Stop sharing')
    press('Confirm')
    expect(d).to_contain_text('Sharing stopped')
    press('Sign out')
    login('reader')
    expect(row).to_have_count(0)
    press('My bots')
    expect(rows.filter(has_text='Orchard copy')).to_have_count(1)
    save('retained')
    press('Sign out')
    print('PASS native clicks, cancel, submit, pending hidden, approve, filter, create once, stop sharing, copy retained')


with TemporaryDirectory(prefix='hive-agent-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
