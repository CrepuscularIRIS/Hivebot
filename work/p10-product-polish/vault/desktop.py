"""Real DS-Bot secret controls on an empty disposable profile. No provider account."""
from pathlib import Path
import secrets
import sys
from playwright.sync_api import expect

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'windows-local'))
import navigation_test


def exercise(p,out):
    p.set_default_timeout(7000)
    p.wait_for_timeout(950)
    skip=p.locator('.bt-tour-layer').get_by_text('跳过',exact=True)
    p.add_locator_handler(skip,lambda:skip.click())
    p.locator('.bt-account').first.click()
    p.locator('.bt-menu').get_by_text('设置',exact=True).click()
    p.locator('.bt-settings-nav').get_by_text('工具',exact=True).click()
    p.locator('.bt-settings-anchors').get_by_text('密钥',exact=True).click()
    add=p.locator('[data-tour=secret-add]')
    form=p.locator('.bt-secret-add')
    name='HIVE_TEST'
    sample=secrets.token_hex(16)
    row=p.locator('.bt-secret-item').filter(has_text=name)
    save=form.get_by_role('button',name='保存密钥',exact=True)
    access=row.get_by_text('保存权限',exact=True)

    def call(endpoint,payload):
        return p.evaluate("""async data => (await fetch('/api/bot',{method:'POST',
          headers:{'content-type':'application/json'},body:JSON.stringify(data)})).json()""",
          dict(endpoint=endpoint,payload=payload))

    def scope():
        state=call('state',dict(since=0))['value']
        assert sample not in str(state)
        secret=next(item for item in state['secrets'] if item['name']==name)
        assert 'value' not in secret
        return secret['scope']

    def shot(where,file):
        p.wait_for_timeout(400)
        assert sample not in p.locator('body').inner_text()
        where.screenshot(path=out/(file+'.png'))

    add.click()
    form.locator('input.bt-input').first.fill('hive-test')
    expect(form.get_by_role('status')).to_contain_text('暂不授权')
    expect(form.locator('.bt-secret-bot[aria-pressed=true]')).to_have_count(0)
    shot(form,'default')
    form.locator('textarea').fill(sample)
    save.click()
    expect(row.locator('.bt-tag')).to_have_text('没有 Bot')
    assert scope()==[]
    print('PASS no default grant, host metadata omits secret value')
    add.click()
    form.locator('input.bt-input').first.fill('DSH_SECRET_HIVE_TEST')
    expect(form.get_by_role('alert')).to_contain_text('已存在')
    expect(save).to_be_disabled()
    form.get_by_text('取消',exact=True).click()
    assert not call('secret-set',dict(createOnly=True,name=name,value=sample,scope='all'))['ok']
    assert scope()==[]
    print('PASS duplicate blocked in UI and concurrent create refused by Host')
    row.locator('.bt-secret-summary').click()
    bot=row.locator('.bt-secret-bot').first
    bot.click()
    access.click()
    expect(row.locator('.bt-secret-faces')).to_have_attribute('title','Chief')
    chief=call('state',dict(since=0))['value']['bots'][0]['id']
    assert scope()==[chief]
    shot(row,'assigned')
    replacement=row.locator('textarea').first
    replacement.fill(secrets.token_hex(16))
    replacement.locator('xpath=ancestor::div[contains(@class,"bt-secret-inline")]').get_by_role('button').last.click()
    expect(replacement).to_have_value('')
    assert scope()==[chief]
    print('PASS explicit access for Chief persists on value replacement')
    bot.click()
    access.click()
    expect(row.locator('.bt-tag')).to_have_text('没有 Bot')
    assert scope()==[]
    row.locator('.bt-secret-danger').click()
    shot(row,'revoke')
    assert scope()==[]
    row.locator('.bt-secret-danger').click()
    expect(row).to_have_count(0)
    assert all(s['name']!=name for s in call('state',dict(since=0))['value']['secrets'])
    print('PASS remove all access, confirm deletion and verify Host state')


if __name__=='__main__':
    navigation_test.main(exercise_ui=exercise)
