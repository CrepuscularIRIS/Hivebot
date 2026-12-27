"""Exercise the native connector catalog, local stdio MCP handshake and access metadata."""
from pathlib import Path
import shutil
import sys

from playwright.sync_api import expect

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'windows-local'))
import navigation_test


def seed(app,home):
    global fixture
    fixture=home/'Field Notes.py'


def exercise(p,out):
    p.set_default_timeout(12000)
    p.wait_for_timeout(950)
    skip=p.locator('.bt-tour-layer').get_by_text('跳过',exact=True)
    p.add_locator_handler(skip,lambda:skip.click())
    p.locator('.bt-account').first.click()
    p.locator('.bt-menu').get_by_text('设置',exact=True).click()
    p.locator('.bt-settings-nav').get_by_text('连接',exact=True).click()
    p.locator('.bt-app-pill').filter(has_text='自定义').click()
    form=p.locator('.bt-connector-form').first
    form.get_by_text('命令',exact=True).click()
    form.locator('input').first.fill('Field Notes')
    arg=form.locator('input').last
    add=form.get_by_text('添加',exact=True)
    arg.fill('/usr/bin/python3 "incomplete')
    expect(form.get_by_role('alert')).to_be_visible()
    expect(add).to_be_disabled()
    arg.fill(f'/usr/bin/python3 -IB "{fixture}"')
    expect(add).to_be_enabled()
    add.click()
    tile=p.locator('.bt-app').filter(has_text='Field Notes')
    summary=p.locator('.bt-app-summary')

    def shot(loc,name):
        p.wait_for_timeout(400)
        loc.screenshot(path=out/(name+'.png'))

    def call(endpoint,**payload):
        return p.evaluate("""async data => (await fetch('/api/bot',{method:'POST',
            headers:{'content-type':'application/json'},body:JSON.stringify(data)})).json()""",
            dict(endpoint=endpoint,payload=payload))

    def state():
        return call('state',since=0)['value']

    def connection():
        return next(a for a in state()['connectors']['connectors'] if a['name']=='Field Notes')

    expect(tile).to_have_attribute('data-state','error',timeout=30000)
    expect(summary).to_contain_text('已连接 0 个')
    expect(summary).to_contain_text('1 个待处理')
    shot(summary,'pending')
    print('PASS malformed argv refused and failed executable excluded from connected count')
    shutil.copy(Path(__file__).with_name('fixture.py'),fixture)
    tile.get_by_text('重试',exact=True).click()
    expect(tile).to_have_attribute('data-state','ready',timeout=30000)
    expect(summary).to_contain_text('已连接 1 个')
    assert '待处理' not in summary.inner_text()
    shot(tile,'ready')
    print('PASS retry with quoted script path, stdio MCP connected')
    item = connection()
    chief=state()['bots'][0]['id']
    assert item['scoped'] and item['offFor']==[chief]
    assert not call('connector-set',id=item['id'],offFor=['missing'])['ok']
    assert not call('connector-set',id=item['id'],botId='missing',enabled=True)['ok']
    nav=p.locator('.bt-settings-nav')
    nav.get_by_text('团队',exact=True).click()
    p.locator('.bt-set-bot .bt-row-title').filter(has_text='Chief').first.click()
    switch=p.get_by_role('switch',name='Field Notes',exact=True)
    expect(switch).to_have_attribute('aria-checked','false')
    for enabled in (True,False):
        switch.click()
        expect(switch).to_have_attribute('aria-checked',str(enabled).lower())
        assert connection()['offFor']==([] if enabled else [chief])
        shot(switch.locator('..'),'allowed' if enabled else 'revoked')
    nav.get_by_text('连接',exact=True).click()
    print('PASS Host default off, invalid legacy list refused, unknown Bot refused, grant and revoke Chief')
    summary.click()
    row=p.locator('.bt-app-sub .bt-connector').filter(has_text='Field Notes')
    expect(row).to_have_attribute('data-state','ready')
    shot(row,'connected')
    row.locator('.bt-connector-actions button').first.click()
    expect(row).to_have_count(0)
    assert not any(a['name']=='Field Notes' for a in state()['connectors']['connectors'])
    print('PASS remove connector and check Host list')


if __name__=='__main__':
    navigation_test.main(exercise_ui=exercise,prepare_home=seed)
