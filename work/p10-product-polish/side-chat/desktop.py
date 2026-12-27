"""Private main and side turns with distinct local responses in a managed desktop."""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time
from playwright.sync_api import sync_playwright,expect

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'spaces'))
from desktop import desktop,fixture,LocalReply,ThreadingHTTPServer

prompt='请核对明天的交付安排。'
reply='明天上午交付设计稿，下午核对验收记录。'
aside='上午需要准备哪些文件？'
answer='准备设计稿和改动说明。'
draft='主聊天草稿'
side_draft='侧边草稿'
requests=[]
invalid='测试侧边工具限制'
retries=[]


class Reply(LocalReply):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        text=json.dumps(req['messages'],ensure_ascii=False)
        message='Ready.'
        if invalid in text:
            retries.append((answer in text,'fixture-call' in text))
        elif aside in text:
            requests.append(('side',bool(req.get('tools')),prompt in text))
            message=answer
        elif prompt in text and req.get('tools'):
            requests.append(('main',True,False))
            message=reply
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.end_headers()
        body=dict(id='chatcmpl-fixture',object='chat.completion.chunk',created=int(time.time()),
                  model='ui-replay',choices=[dict(index=0,finish_reason='stop',
                  delta=dict(role='assistant',content=message))])
        if invalid in text:
            call={'index':0,'id':'fixture-call','type':'function','function':{'name':'fixture_only','arguments':'{}'}}
            body['choices']=[dict(index=0,finish_reason='tool_calls',delta=dict(role='assistant',tool_calls=[call]))]
        self.wfile.write(('data: '+json.dumps(body)+'\n\ndata: [DONE]\n\n').encode())


def exercise(app,out,tmp,pw,port):
    base,root,index,connect=fixture(app,tmp,pw,port,multiple=True)
    errors=[]
    def api(endpoint,**payload):
        result=p.evaluate("""async data => (await fetch('/api/bot', {method:'POST',
          headers:{'content-type':'application/json'},body:JSON.stringify(data)})).json()""",
          dict(endpoint=endpoint,payload=payload))
        assert result['ok'],endpoint
        return result.get('value')

    def shot(name):
        p.wait_for_timeout(470)
        p.screenshot(path=out/(name+'.png'))

    def menu(row):
        row.locator('.bt-bubble').last.hover()
        row.get_by_label('更多操作',exact=True).last.click()
        return p.get_by_role('menu').get_by_text('新建侧边对话',exact=True)

    def main():
        return p.locator('.dsb-composer textarea')

    def side():
        return p.locator('.bt-side-input')

    def original():
        return p.locator('[data-bt-message-role=response][data-bt-message-id]').filter(has_text=reply).first

    def check():
        expect(main()).to_have_value(draft)
        expect(side()).to_have_value(side_draft)
        expect(original().locator('.hv-side-link')).to_have_count(1)
        expect(p.locator('.bt-sidechat')).to_contain_text(answer)
        expect(p.locator('[data-bt-message-role=prompt]')).to_have_count(1)
        assert not errors,errors
        assert requests==[('main',True,False),('side',True,True)],requests

    with desktop(app,base) as proc:
        p,q,first,pid=connect(proc,base,'Hivebot')
        p.on('pageerror',lambda e:errors.append(str(e)))
        api('update-bot',id=first,model='litellm/ui-replay',name='Lead')
        p.wait_for_timeout(800)
        main().fill(prompt)
        main().press('Enter')
        expect(original()).to_be_visible(timeout=18000)
        expect(p.locator('.bt-typing')).to_have_count(0)
        main().fill(draft)
        target=menu(original())
        shot('menu')
        target.click()
        shot('new')
        expect(side()).to_be_visible()
        side().fill(aside)
        p.locator('.bt-side-send').click()
        p.wait_for_timeout(1250)
        shot('reply')
        expect(p.locator('.bt-sidechat')).to_contain_text(answer,timeout=12000)
        side().fill(side_draft)
        check()
        print('PASS local main and side responses, one main prompt, context included, native tool schemas retained')
        p.get_by_label('关闭面板',exact=True).last.click()
        expect(side()).to_have_count(0)
        expect(original().locator('.hv-side-link')).to_contain_text(aside)
        shot('receipt')
        original().locator('.hv-side-link').click()
        check()
        shot('restored')
        print('PASS receipt on original message, separate drafts after closing and reopening panel')
        p.wait_for_timeout(1200)
        import signal
        os.kill(int(pid),signal.SIGTERM)
        proc.wait(timeout=25)
    with desktop(app,base) as proc:
        p,q,again,_=connect(proc,base,'Hivebot')
        p.on('pageerror',lambda e:errors.append(str(e)))
        assert again==first
        original().locator('.hv-side-link').click()
        check()
        shot('restart')
        print('PASS persisted message receipt, independent main and side drafts after restart, no model replay')


        side().fill(invalid)
        p.locator('.bt-side-send').click()
        expect(p.locator('.bt-side-fail')).to_be_visible(timeout=12000)
        assert retries==[(True,False),(True,False)],retries
        assert 'tool' in p.locator('.bt-side-fail').inner_text() or '工具' in p.locator('.bt-side-fail').inner_text()
        expect(main()).to_have_value(draft)
        shot('refusal')
        print('PASS followup includes previous side reply, two simulated tool requests, no result fed back, visible refusal')

        p.get_by_label('关闭面板',exact=True).last.click()
        api('create-bot',name='Nova',role='Research',instructions='Be concise.',model='litellm/ui-replay')
        nova=p.locator('.bt-row').filter(has_text='Nova').first
        expect(nova).to_be_visible()
        delayed=[]
        def intercept(route):
            if route.request.method=='POST' and route.request.post_data_json.get('endpoint')=='side-new':
                delayed.append((route,route.fetch()))
            else:
                route.continue_()
        p.route('**/api/bot',intercept)
        target=menu(original())
        target.click()
        for _ in range(65):
            if delayed: break
            p.wait_for_timeout(100)
        assert len(delayed)==1
        nova.click()
        expect(p.locator('.bt-row[aria-current=page]')).to_contain_text('Nova')
        route,result=delayed[0]
        assert result.json()['ok']
        route.fulfill(response=result)
        p.wait_for_timeout(800)
        expect(side()).to_have_count(0)
        expect(p.locator('.bt-row[aria-current=page]')).to_contain_text('Nova')
        expect(p.locator('.hv-side-link')).to_have_count(0)
        shot('late')
        p.unroute('**/api/bot',intercept)
        p.locator('.bt-tile').filter(has_text='Lead').click()
        expect(original().locator('.hv-side-link')).to_have_count(2)
        expect(main()).to_have_value(draft)
        assert not errors,errors
        print('PASS delayed side-new response after navigation leaves Nova active and both receipts under Lead')
        question=p.locator('[data-bt-message-role=prompt]').filter(has_text=prompt).first
        question.hover()
        question.locator('.hv-side-new').click()
        expect(side()).to_be_visible()
        expect(side()).to_have_value('')
        expect(question.locator('.hv-side-link')).to_have_count(1)
        expect(original().locator('.hv-side-link')).to_have_count(2)
        shot('prompt')
        p.locator('.bt-ptab-side[data-selected] .bt-ptab-x').click()
        expect(question.locator('.hv-side-link')).to_have_count(0)
        expect(original().locator('.hv-side-link')).to_have_count(2)
        assert requests==[('main',True,False),('side',True,True)]
        print('PASS distinct prompt and response receipts, native tab deletion removes only its receipt')
        bots=api('state',since=0)['bots']
        api('create-room',name='Launch',members=[b['id'] for b in bots],admin=first,
            workDir=str(base/'DS Bot/Hive Desk'),greet=False)
        p.locator('.bt-row').filter(has_text='Launch').first.click()
        expect(p.locator('.bt-row[aria-current=page]')).to_contain_text('Launch')
        expect(p.locator('.hv-side-link,.hv-side-new')).to_have_count(0)
        assert not errors,errors
        print('PASS no private side entries carried to group')


if __name__=='__main__':
    os.umask(0o077)
    app,out=[Path(v).resolve() for v in sys.argv[1:]]
    out.mkdir(exist_ok=True,parents=True)
    with TemporaryDirectory(prefix='hive-sides-') as tmp,sync_playwright() as pw:
        with ThreadingHTTPServer(('127.0.0.1',0),Reply) as server:
            Thread(target=server.serve_forever,daemon=True).start()
            try:
                exercise(app,out,Path(tmp),pw,server.server_port)
            finally:
                server.shutdown()
