"""Local sidebar against DS Bot's real roster and loopback model fixture."""
import os
import sys
from functools import partial
from pathlib import Path
from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rakazo'))
from replay_native import api, harness


def tab(page, name):
    page.locator('.hv-tabs').get_by_text(name, exact=True).click()
    page.wait_for_timeout(520)


def exercise(page):
    lead = api(page, 'state', since=0)['bots'][0]['id']
    api(page, 'update-bot', id=lead, model=harness.MODEL, name='Lead')
    api(page, 'create-bot', name='Scout', model=harness.MODEL,
        role='Research', instructions='Keep replies concise.')
    row = page.locator('.bt-row').filter(has_text='Scout')
    expect(row).to_be_visible()
    tab(page, 'Computer')
    shelf = page.locator('.hv-shelf:not(.hv-clips)')
    shelf.locator('summary').click()
    shelf.get_by_text('1h', exact=True).click()
    expect(shelf).to_contain_text('Restore')
    harness.shot(page, 'snooze')
    tab(page, 'Chats')
    expect(row).to_have_count(0)
    tab(page, 'Computer')
    shelf.locator('summary').click()
    shelf.get_by_text('Restore', exact=True).click()
    shelf.get_by_text('Archive', exact=True).click()
    expect(shelf).to_contain_text('Archived')
    harness.shot(page, 'archived')
    print('PASS snooze, hide, restore and archive')


def restart(page):
    row = page.locator('.bt-row').filter(has_text='Scout')
    expect(row).to_have_count(0)
    tab(page, 'Computer')
    shelf = page.locator('.hv-shelf:not(.hv-clips)')
    shelf.locator('summary').click()
    expect(shelf).to_contain_text('Archived')
    shelf.get_by_text('Restore', exact=True).click()
    tab(page, 'Chats')
    expect(row).to_be_visible()
    harness.shot(page, 'restored')
    print('PASS archive survives restart and restore brings Scout back')


if __name__ == '__main__':
    harness.desktop = partial(harness.desktop, nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
    harness.exercise = exercise
    harness.restart = restart
    harness.main()
