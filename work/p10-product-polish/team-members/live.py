"""Real space RPCs with a temporary loopback sign-in adapter."""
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
    rows=d.locator('.hv-space-person')
    def press(name):
        d.get_by_role('button',name=name,exact=True).click()
    def login(who,org=False):
        d.get_by_label('Rakazo server').fill(fixture['origin'])
        press('Continue')
        d.get_by_label('Email').fill(fixture[who])
        d.get_by_label('Password').fill(fixture['password'])
        press('Sign in')
        press('Organizations' if org else 'Spaces & members')
        expect(rows).to_have_count(1)
    def orchard():
        d.get_by_label('Team space').click()
        p.get_by_text('Orchard',exact=True).last.click()
        expect(d.get_by_label('Team space')).to_contain_text('Orchard')
    def preview():
        d.get_by_label('Invitation link').fill(link)
        press('Preview')
    login('owner')
    orchard()
    press('Create link')
    press('Confirm')
    press('Show link')
    link=d.get_by_label('Single-use link').input_value()
    press('Hide link')
    press('Sign out')
    login('guest')
    preview()
    expect(d).to_contain_text('Invited by Kai')
    h.shot(p,'live-preview')
    press('Join space')
    expect(rows).to_have_count(2)
    press('Space rules')
    expect(d.get_by_text('Account default',exact=True)).to_have_count(4)
    press('Back to members')
    preview()
    press('Open space')
    expect(rows).to_have_count(2)
    h.shot(p,'live-joined')
    press('Sign out')
    login('owner')
    orchard()
    expect(rows).to_have_count(2)
    press('Remove')
    press('Confirm')
    expect(rows).to_have_count(1)
    press('Sign out')
    login('guest')
    preview()
    expect(d.get_by_role('alert')).to_contain_text('expired')
    expect(rows).to_have_count(0)
    h.shot(p,'live-denied')
    press('Sign out')
    expect(d.get_by_label('Rakazo server')).to_be_visible()
    print('PASS Electron desktop real create, preview, join, rules, reopen, remove, denial and logout')
    import runpy
    organization=runpy.run_path(str(root/'organization/desktop.py'))
    organization['exercise'](p,d,fixture,press,login,h.shot,expect,home)


with TemporaryDirectory(prefix='live-members-') as tmp, sync_playwright() as pw:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    h.desktop(pw,home,exercise,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
