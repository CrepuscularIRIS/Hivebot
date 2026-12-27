"""Use the existing isolated blank HOME launcher. Only run against a test build."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'windows-local'))
import navigation_test


def exercise(p,output):
    p.set_default_timeout(8500)
    p.wait_for_timeout(1000)
    skip=p.locator(".bt-tour-layer").get_by_text("跳过",exact=True)
    p.add_locator_handler(skip,lambda:skip.click())
    p.locator('.bt-account').first.click()
    p.locator('.bt-menu').get_by_text('设置',exact=True).click()
    nav=p.locator('.bt-settings-nav')
    nav.get_by_text('通用',exact=True).click()
    n=p.locator('[data-item=notifications]')
    n.wait_for()
    assert n.count()==1
    button=n.get_by_text('测试通知',exact=True)
    switch=n.locator('[role=switch]')
    switch.click()
    assert button.is_disabled()
    switch.click()
    assert button.is_enabled()
    button.click()
    n.get_by_role('status').filter(has_text='系统通知').wait_for()
    p.wait_for_timeout(350)
    print('PASS settings toggles and notify request',n.get_by_role('status').inner_text())
    n.screenshot(path=output/'settings.png')
    nav.get_by_text('关于 DS Bot',exact=True).click()
    status=p.locator('[data-hive-release]')
    row=status.locator('xpath=ancestor::*[contains(@class,"bt-set-row")][1]')
    row.wait_for()
    p.wait_for_timeout(420)
    row.screenshot(path=output/'version.png')
    row.get_by_role('button',name='检查更新').click()
    p.wait_for_function("""()=>!['idle','checking'].includes(document.querySelector('[data-hive-release]').dataset.hiveRelease)""",timeout=12500)
    if status.get_attribute('data-hive-release')=='failed':
        assert row.get_by_role('button').is_enabled()
        row.screenshot(path=output/'retry.png')
        print('PASS check failed and retry enabled')
    else:
        print('PASS published revision',status.get_attribute('data-hive-release'))
        row.screenshot(path=output/'checked.png')
    p.keyboard.press('Escape')
    p.wait_for_timeout(450)
    # Only the event source and the navigation action are fixtures. Mount the
    # exact compiled watcher and React runtime already loaded by this empty app.
    assert p.evaluate("""async()=>{
      const modules=performance.getEntriesByType('resource').map(e=>e.name)
      const react=await import(modules.find(x=>x.includes('/vendor-react-')))
      const libs=Object.values(react).map(f=>f())
      const {createElement}=libs.find(x=>x.createElement)
      const {createRoot}=libs.find(x=>x.createRoot)
      const watcher=Object.values(await import(modules.find(x=>x.includes('/notification-watcher-')))).find(x=>x.NotificationWatcher)
      const target=document.createElement('div')
      document.body.append(target)
      const root=createRoot(target), id='test-bot-local', source='test-session-local'
      const roster={ready:true,bots:[{id,name:'Build 1',sessionId:source}],rooms:[],inbox:{items:[]}}
      const sessions={byId:{}}
      const opened=[]
      const actions={openSession:id=>opened.push(id)}
      const render=status=>root.render(createElement(watcher.NotificationWatcher,{
      useRoster:f=>f(roster),useSessions:f=>f(sessions),
      useSessionStatus:f=>f(new Map([[source,status]])),actions}))
      window.checkNotice={render,opened,close:()=>{root.unmount();target.remove()},mute:()=>watcher.toggleMuted(id)}
      render({})
      return document.hasFocus()

    }""")
    banner=p.locator('.hv-notice')
    def event(state):
        p.evaluate('s=>checkNotice.render(s)',state)
        p.wait_for_timeout(340)
    p.wait_for_timeout(500)
    assert not banner.count()
    event({'completionUnread':True})
    banner.wait_for()
    event({'completionUnread':True})
    assert banner.count()==1
    banner.screenshot(path=output/'reply.png')
    banner.locator('button').first.click()
    assert p.evaluate('checkNotice.opened')==['test-bot-local']
    event({})
    event({'pendingInteraction':{'id':'request-1','text':'fixture-private'}})
    banner.wait_for()
    assert 'fixture-private' not in banner.inner_text()
    banner.screenshot(path=output/'question.png')
    event({})
    assert not banner.count()
    event({'pendingInteraction':{'id':'request-2'}})
    banner.wait_for()
    p.evaluate('checkNotice.mute()')
    banner.wait_for(state='hidden')
    event({'pendingInteraction':{'id':'request-3'}})
    assert not banner.count()
    p.evaluate('checkNotice.mute()')
    p.wait_for_timeout(240)
    assert not banner.count()
    p.evaluate('checkNotice.close()')
    print('PASS compiled watcher with synthetic events: seed, reply, dedup, click target, privacy, resolution, mute, no replay')


if __name__=='__main__':
    navigation_test.exercise=exercise
    navigation_test.main()
