"""Disposable Linux desktop and loopback RPC fixtures. No outside account."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import json
import os
import sys

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'quiet-replay'),str(root/'grok-ui')]
from guard import verify

verify()
import replay as h

user={'id':'owner','email':'owner@example.test'}
calls=[]
errors=[]
kinds=['ask','choice','mcp_approval','app_connect','tool_question']
titles=['Choose the build', 'Windows or Linux?', 'Review export', 'sensitive fixture', 'Destination folder']
bots=[{'id':'qa','name':'Finch'},{'id':'plan','name':'Robin'}]


def item(i):
    bot=bots[i%2]
    return dict(kind=kinds[i],block={'kind':kinds[i],'text':titles[i],'status':'pending','secret':'hidden field'},
                title=titles[i],messageId='m'+str(i),threadId='project',status='pending',botId=bot['id'],botName=bot['name'],
                groupId='group' if i%2 else None, groupName='Release' if i%2 else None)


def message(n):
    return dict(threadId='project',seq=n,id='q'+str(n),role='user' if n%2 else 'bot',
                blocks=[{'kind':'text','text':'Context '+str(n)},{'kind':'mcp_approval','payload':'hidden field'}])


class Mock(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def result(self,status,data):
        body=json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        if self.path.endswith('/sign-in/email'):
            self.send_header('Set-Cookie','team=fixture; HttpOnly; Path=/; SameSite=Lax')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_api(self):
        assert self.headers.get('Origin')==origin
        body=json.loads(self.rfile.read(int(self.headers['Content-Length']))) if self.command=='POST' else {}
        if self.path=='/api/auth/sign-in/email':
            assert body['email']==user['email'] and not body['rememberMe']
            return self.result(200,dict(user=user))
        assert self.headers.get('Cookie')=='team=fixture'
        if self.path=='/api/auth/get-session':
            return self.result(200,dict(user=user))
        if self.path=='/api/auth/sign-out':
            calls.append('logout')
            return self.result(200,dict(success=True))
        assert self.command=='POST' and self.headers['x-rakazo-expected-user-id']==user['id']
        assert self.headers['x-rakazo-space-id']=='studio'
        req=body['json']
        if self.path=='/rpc/dashboard/list':
            assert req['limit']==50
            calls.append(req['status']+':'+req.get('botId','all'))
            cards=[item(i) for i in range(len(kinds))]
            if req['status']=='resolved':
                cards=[dict(item(1),title='Release approved',status='resolved')]
            selected=[c for c in cards if c['botId']==req.get('botId',c['botId'])]
            return self.result(200,dict(json=dict(items=selected,bots=bots,pendingCount=5)))
        assert self.path=='/rpc/threads/replies'
        assert req['groupId']=='group' and req['messageId']=='m1'
        assert 'botId' not in req
        if 'before' in req:
            assert req['before']==51
            calls.append('older')
            return self.result(200,dict(json=dict(messages=[message(49),message(50)],runIds=['r1'],nextCursor=None)))
        calls.append('chain')
        return self.result(200,dict(json=dict(messages=[message(i) for i in range(51,101)],runIds=['r2'],nextCursor=51)))

    def do_GET(self):
        try:
            self.handle_api()
        except Exception as error:
            errors.append((self.path,type(error).__name__))
            self.result(400,{})
    do_POST=do_GET


def exercise(p):
    h.prefs(p,'General')
    p.wait_for_timeout(800)
    p.get_by_role("button",name="Open team questions",exact=True).click()
    d=p.locator('.hv-team-dialog')
    def press(name):
        d.get_by_role('button',name=name,exact=True).click()
    d.get_by_label('Rakazo server').fill(origin)
    press('Continue')
    d.get_by_label('Email').fill(user['email'])
    d.get_by_label('Password').fill('temporary')
    press('Sign in')
    press('Dashboard')
    entry=d.get_by_label('Dashboard link')
    entry.fill('https://example.org/app/dashboard?space=studio')
    press('Open dashboard')
    expect(d.get_by_role('alert')).to_be_visible()
    assert not calls
    entry.fill(origin+'/app/dashboard?space=studio')
    press('Open dashboard')
    rows=d.locator('.hv-board-item')
    expect(rows).to_have_count(5)
    assert 'sensitive fixture' not in d.inner_text() and 'hidden field' not in d.inner_text()
    h.shot(p,'pending')
    d.get_by_label('Filter by Bot').click()
    p.get_by_role('option',name='Robin',exact=True).click()
    expect(rows).to_have_count(2)
    rows.first.click()
    messages=d.locator('.hv-board-msg')
    expect(messages).to_have_count(50)
    press('Load older')
    expect(messages).to_have_count(52)
    expect(messages.first).to_contain_text('Context 49')
    expect(messages.last).to_contain_text('Context 100')
    assert 'hidden field' not in d.inner_text()
    expect(d.get_by_text('Load older',exact=True)).to_have_count(0)
    h.shot(p,'chain')
    press('Back to list')
    expect(rows).to_have_count(2)
    press('Resolved')
    expect(rows).to_have_count(1)
    expect(rows.first).to_contain_text('Release approved')
    h.shot(p,'resolved')
    press('Sign out')
    expect(d.get_by_label('Rakazo server')).to_be_visible()
    expect(rows).to_have_count(0)
    assert calls==['pending:all','pending:plan','chain','older','pending:plan','resolved:all','logout'],calls
    print('PASS',calls)
    print('PASS scoped requests, wrong origin refused, five kinds, protected content withheld, 52 ordered messages, logout')


with TemporaryDirectory(prefix='board-') as tmp, sync_playwright() as pw, ThreadingHTTPServer(('127.0.0.1',0),Mock) as server:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    origin='http://127.0.0.1:'+str(server.server_port)
    Thread(target=server.serve_forever,daemon=True).start()
    def run(p):
        try:
            exercise(p)
        except Exception:
            print('Response errors',errors,'calls',calls)
            h.shot(p,'failure')
            raise
    h.desktop(pw,home,run,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
    server.shutdown()
    assert not errors
