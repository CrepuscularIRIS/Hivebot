"""Native command palette against real DS-Bot and a loopback provider fixture."""
from functools import partial
import os
from pathlib import Path
import sys

from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'rakazo'))
from replay_native import api, harness as h


def search(p, query):
    p.locator('.bt-side-top').get_by_role('button', name='Search', exact=True).click()
    entry = p.locator('.bt-palette input')
    entry.fill(query)
    p.wait_for_timeout(350)
    return entry


def exercise(p):
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    lead = api(p, 'state', since=0)['bots'][0]['id']
    api(p, 'update-bot', id=lead, model=h.MODEL, name='Lead')
    api(p, 'create-bot', name='Scout', role='Research', instructions='Keep replies concise.', model=h.MODEL)
    expect(p.locator('.bt-row').filter(has_text='Scout')).to_be_visible()
    p.wait_for_timeout(800)
    entry = search(p, 'Scout')
    expect(p.locator('.bt-palette-kbd').first).to_contain_text('Ctrl1')
    h.shot(p, 'number')
    entry.press('Control+1')
    expect(p.locator('.bt-palette')).to_have_count(0)
    p.wait_for_timeout(850)
    h.shot(p, 'scout')
    assert 'Scout' in p.title(), p.title()
    print('PASS filtered Ctrl+1 opens Scout')
    draft = '设计稿还未发送'
    p.locator('.dsb-composer textarea').fill(draft)
    entry = search(p, '看板')
    expect(p.locator('.bt-palette-row')).to_have_count(1)
    expect(p.locator('.bt-palette-row')).to_contain_text('Hive Desk')
    entry.press('Enter')
    expect(p.locator('.hv-screen')).to_have_attribute('data-control', 'false')
    expect(p.locator('.bt-palette')).to_have_count(0)
    p.keyboard.press('Escape')
    expect(p.locator('.hv-screen')).to_have_count(0)
    expect(p.locator('.dsb-composer textarea')).to_have_value(draft)
    print('PASS Chinese alias -> view only -> Escape preserves draft')
    for key, action in [('文件', 'Open files'), ('命令行', 'New terminal'), ('permissions', 'Computer control'),
                        ('routines', 'Schedules'), ('技能', 'Skills'), ('extensions', 'Plugins')]:
        entry = search(p, key)
        expect(p.locator('.bt-palette-row').filter(has_text=action)).to_have_count(1)
        entry.press('Escape')
        expect(p.locator('.bt-palette')).to_have_count(0)
        print('PASS', key, action)
    assert not errors, errors


def restart(p):
    h.choose(p, mode='Dark')
    p.set_viewport_size({'width': 680, 'height': 730})
    p.emulate_media(reduced_motion='reduce')
    p.wait_for_timeout(600)
    p.keyboard.press('Control+k')
    entry = p.locator('.bt-palette input')
    entry.fill('computer')
    p.wait_for_timeout(300)
    entry.press('ArrowDown')
    expect(p.locator('.bt-palette-row[aria-selected=true]')).to_contain_text('Computer control')
    h.shot(p, 'narrow')
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    entry.press('ArrowUp')
    entry.press('Enter')
    expect(p.locator('.hv-screen')).to_be_visible()
    h.shot(p, 'narrow-desk')
    assert p.locator('.hv-screen').bounding_box()['width'] <= 680
    print('PASS restart, 680x730 reduced motion, arrows + Enter')


if __name__ == '__main__':
    h.desktop = partial(h.desktop, nested=(os.environ['INNER'], os.environ['INNER_AUTH']))
    h.exercise, h.restart = exercise, restart
    h.main()
