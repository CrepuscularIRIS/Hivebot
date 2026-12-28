"""Exercise real managed Local launch, private IPC, dialogs, clipboard and navigation."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright, expect

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'spaces'))
from desktop import desktop, fixture, read, LocalReply, ThreadingHTTPServer, release


def exercise(app,out,tmp,pw,port):
    base,root,index,connect=fixture(app,tmp,pw,port,multiple=True)
    prefix='hivebot://preview/app'
    models=prefix+'?space=main&settings=models'
    errors=[]

    def send(url,ok=True):
        result=subprocess.run(['/usr/bin/python3','-IB',app/'resources/app/src/hive_spaces.py',
                               'run','--open-link',url],env=dict(HOME=str(base),PATH='/usr/bin:/bin'),
                              capture_output=True,timeout=16)
        assert (result.returncode==0)==ok, result.stderr
        if ok:
            expect(dialog).to_be_visible()
        else:
            assert b'pending link' in result.stderr

    def button(label):
        dialog.get_by_role('button',name=label,exact=True).click()

    def shot(name):
        p.wait_for_timeout(430)
        p.screenshot(path=out/(name+'.png'))

    def api(endpoint,**payload):
        r=p.evaluate("""async data => (await fetch('/api/bot', {method:'POST',
          headers:{'content-type':'application/json'},body:JSON.stringify(data)})).json()""",
          dict(endpoint=endpoint,payload=payload))
        assert r['ok'],endpoint
        return r.get('value')

    with desktop(app,base,'--open-link',models) as proc:
        p,q,first,pid=connect(proc,base,'Hivebot')
        p.on('pageerror',lambda e:errors.append(str(e)))
        dialog=p.locator('.hv-local-link')
        shot('cold')
        expect(dialog).to_contain_text('模型')
        assert b'hivebot://' not in Path('/proc',pid,'cmdline').read_bytes()
        send(prefix+'?space=main',False)
        button('打开')
        expect(dialog).to_have_count(0)
        shot('settings')
        expect(p.get_by_text('添加服务商',exact=True)).to_be_visible()
        print('PASS cold start, selected Models, single pending ticket, no link on Electron argv')
        p.keyboard.press('Escape')
        api('update-bot',id=first,model='litellm/ui-replay',name='Lead')
        api('create-bot',name='Nova',role='Research',instructions='Be concise.',model='litellm/ui-replay')
        p.wait_for_timeout(700)
        bots=api('state',since=0)['bots']
        nova=next(b['id'] for b in bots if b['name']=='Nova')
        api('create-room',name='Launch',members=[b['id'] for b in bots],admin=first,
            workDir=str(base/'DS Bot/Hive Desk'),greet=False)
        rid=api('state',since=0)['rooms'][0]['id']
        p.wait_for_timeout(800)
        p.locator('textarea').fill('留在 Lead 的草稿')
        p.get_by_text('Nova',exact=True).first.click(button='right')
        shot('copy')
        p.get_by_text('复制本机链接',exact=True).click()
        p.wait_for_timeout(500)
        p.context.grant_permissions(['clipboard-read','clipboard-write'])
        url=p.evaluate('navigator.clipboard.readText()')
        assert url==prefix+'/'+nova+'?space=main', (url,errors)
        send(url)
        expect(dialog).to_contain_text('Nova')
        button('打开')
        shot('bot')
        expect(p.locator('.bt-row[aria-current=page]')).to_contain_text('Nova')
        print('PASS copied local Bot URL read from private X clipboard and opened in original process')
        send(prefix+'/g/'+rid+'?space=main')
        shot('room')
        expect(dialog).to_contain_text('Launch')
        button('打开')
        shot('opened')
        selected=p.locator('.bt-row[aria-current=page]')
        expect(selected).to_contain_text('Launch')
        assert os.readlink(base/'.config/DS Bot/SingletonLock').endswith('-'+pid)
        print('PASS warm private socket opens group in original process')
        p.locator('.hv-space-trigger').click()
        q.get_by_role('button',name='打开本机链接').click()
        q.locator('input').fill(url)
        shot('paste')
        q.locator('input').press('Enter')
        expect(dialog).to_contain_text('Nova')
        button('取消')
        expect(dialog).to_have_count(0)
        expect(selected).to_contain_text('Launch')
        p.locator('.bt-row').filter(has_text='Nova').first.click(button='right')
        p.get_by_text('本机归档',exact=True).click()
        shot('shelf')
        for path,issue in [(url,'会话不可用'),(prefix+'/gone?space=main','会话不可用'),
                           (prefix+'?space=deadbeefaffecafe','空间不可用'),
                           (models.replace('preview','team'),'链接无效'),
                           (models+'&send=1','链接无效')]:
            send(path)
            expect(dialog.get_by_role('alert')).to_contain_text(issue)
            expect(dialog.get_by_role('button',name='打开')).to_have_count(0)
            if path==url:shot('archived')
            p.keyboard.press('Escape')
            expect(dialog).to_have_count(0)
            expect(selected).to_contain_text('Launch')
        print('PASS paste and cancel, local archive, missing Bot, unknown space, wrong profile and extra query rejected')
        send(prefix+'/'+first+'?space=main')
        button('打开')
        expect(p.locator('textarea')).to_have_value('留在 Lead 的草稿')
        p.locator('.hv-space-trigger').click()
        q.get_by_role('button',name='新建私有空间').click()
        q.locator('input').fill('发布复盘')
        q.get_by_role('button',name='保存').click()
        expect(q.locator('.hv-space-row')).to_have_count(2)
        p.keyboard.press('Escape')
        key=read(index)['rows'][1]['id']
        other=root/key
        target=models.replace('space=main','space='+key)
        send(target)
        expect(dialog).to_contain_text('发布复盘')
        shot('switch')
        button('取消')
        expect(dialog).to_have_count(0)
        assert read(index)['active']=='main'
        send(target)
        dialog.get_by_role('button',name='切换空间').click(no_wait_after=True)
        p,q,second,pid2=connect(proc,other,'发布复盘')
        p.on('pageerror',lambda e:errors.append(str(e)))
        assert second!=first and pid2!=pid
        dialog=p.locator('.hv-local-link')
        expect(dialog).to_contain_text('模型')
        expect(p.locator('textarea')).to_have_value('')
        shot('confirm')
        button('打开')
        expect(p.get_by_text('添加服务商',exact=True)).to_be_visible()
        p.keyboard.press('Escape')
        send(prefix+'/'+first+'?space=main')
        dialog.get_by_role('button',name='切换空间').click(no_wait_after=True)
        p,q,again,pid3=connect(proc,base,'Hivebot')
        dialog=p.locator('.hv-local-link')
        assert first==again and pid3!=pid
        expect(dialog).to_contain_text('Lead')
        button('打开')
        expect(dialog).to_have_count(0)
        expect(p.locator('textarea')).to_have_value('留在 Lead 的草稿')
        assert not errors,errors
        assert not p.locator('[data-bt-message-role=prompt]').count()
        print('PASS switch cancelled then confirmed twice, separate Chief, original draft restored, no prompt submitted')


if __name__=='__main__':
    os.umask(0o077)
    app,out=[Path(v).resolve() for v in sys.argv[1:]]
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(prefix='hive-links-') as tmp,sync_playwright() as pw:
        with ThreadingHTTPServer(('127.0.0.1',0),LocalReply) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                exercise(app,out,Path(tmp),pw,server.server_port)
            finally:
                release.set()
                server.shutdown()
