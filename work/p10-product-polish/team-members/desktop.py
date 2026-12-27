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
import runpy
organization=runpy.run_path(str(root/'organization/fixture.py'))['OrganizationFixture']()

user={'id':'owner','email':'owner@example.test'}
calls=[]
errors=[]
owner=dict(userId='owner',name='Kai',role='owner',email='owner@example.test')
guest=dict(userId='guest',name='Mira',role='member',email='guest@example.test',guest=True)
roster=[owner,guest]
joined=False
opened=1
revoked=False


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
        if self.path.startswith('/rpc/organizations/'):
            return organization.handle(self,body)
        global joined,opened
        if self.path in ['/rpc/spacePolicy/get','/rpc/spaceSettings/overrides']:
            assert self.headers['x-rakazo-space-id']=='studio'
            data=dict(canEdit=True,model={'provider':'example','modelId':'Planner'},
                      membersCreateBots=False,allowedTools=[],tools=['hidden field'])
            return self.result(200,dict(json=data if self.path.endswith('/get') else ['voice']))
        req=body['json']
        route=self.path.removeprefix('/rpc/spaces/')
        assert self.path.startswith('/rpc/spaces/')
        unscoped=route in ['list','invites/preview','invites/accept']
        assert self.headers.get('x-rakazo-space-id')==(None if unscoped else req['spaceId'])
        if route=='list':
            spaces=[dict(id='studio',name='Studio',bots=[{'private':'hidden field'}])]
            if joined:
                spaces.append(dict(id='design',name='Design'))
            return self.result(200,dict(json=dict(current={'id':'studio'},spaces=spaces)))
        if route=='members/list':
            if req['spaceId']=='studio':
                return self.result(200,dict(json=dict(spaceName='Studio',members=roster,
                    canManage=True,openInvites=opened,organizationName='Studio HQ',enrollOrganizationMembers=False)))
            assert joined and req['spaceId']=='design'
            if revoked:
                return self.result(403,{'message':'hidden field'})
            return self.result(200,dict(json=dict(spaceName='Design',canManage=False,
                members=[dict(guest,role='owner',guest=False),dict(owner,role='member',guest=True)])))
        calls.append(route)
        if route=='members/remove':
            assert req==dict(spaceId='studio',userId='guest')
            roster.pop()
        elif route=='invites/cancel':
            assert req==dict(spaceId='studio')
            opened=0
        elif route=='invites/create':
            assert req==dict(spaceId='studio')
            opened+=1
            return self.result(200,dict(json=dict(url=origin+'/invite/'+'c'*43,expiresAt='2031-09-09T13:00:00Z')))
        elif route=='invites/preview':
            if req['token']=='b'*43:
                return self.result(404,{'message':'hidden field'})
            assert req=={'token':'a'*43}
            return self.result(200,dict(json=dict(spaceId='design',spaceName='Design',
                inviterName='Mira',alreadyMember=joined)))
        elif route=='invites/accept':
            assert req=={'token':'a'*43} and not joined
            joined=True
            return self.result(200,dict(json=dict(spaceId='design')))
        else:
            raise AssertionError('unexpected RPC')
        self.result(200,dict(json=dict(ok=True)))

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
    global revoked
    press('Spaces & members')
    rows=d.locator('.hv-space-person')
    expect(rows).to_have_count(2)
    expect(rows.last).to_contain_text('Guest')
    h.shot(p,'owner')
    press('Space rules')
    expect(d).to_contain_text('example / Planner')
    expect(d).to_contain_text('Restricted')
    expect(d.get_by_text('Space override',exact=True)).to_have_count(1)
    expect(d.get_by_text('Account default',exact=True)).to_have_count(3)
    assert 'hidden field' not in d.inner_text()
    h.shot(p,'rules')
    press('Back to members')
    press('Remove')
    expect(d).to_contain_text('stay in the space')
    press('Cancel')
    assert not calls
    press('Remove')
    press('Confirm')
    expect(rows).to_have_count(1)
    press('Create link')
    press('Confirm')
    press('Show link')
    expect(d.get_by_label('Single-use link')).to_have_value(origin+'/invite/'+'c'*43)
    press('Hide link')
    press('Revoke all links')
    press('Confirm')
    expect(d).to_contain_text('Unused links · 0')
    def invite(token):
        d.get_by_label('Invitation link').fill(origin+'/invite/'+token*43)
        press('Preview')
    invite('b')
    expect(d.get_by_role('alert')).to_contain_text('expired')
    expect(rows).to_have_count(0)
    invite('a')
    expect(d).to_contain_text('Invited by Mira')
    assert not joined and 'a'*43 not in d.inner_text()
    h.shot(p,'preview')
    press('Join space')
    expect(rows).to_have_count(2)
    expect(d.get_by_text('Create link',exact=True)).to_have_count(0)
    assert joined and 'hidden field' not in d.inner_text()
    h.shot(p,'guest')
    d.get_by_label('Team space').click()
    p.get_by_text('Studio',exact=True).last.click()
    expect(rows).to_have_count(1)
    invite('a')
    expect(d).to_contain_text('already belong')
    press('Open space')
    expect(rows).to_have_count(2)
    revoked=True
    press('Refresh')
    expect(d.get_by_role('alert')).to_contain_text('permission denied')
    expect(rows).to_have_count(0)
    assert 'Mira' not in d.inner_text() and 'hidden field' not in d.inner_text()
    h.shot(p,'revoked')
    press('Back to team')
    organization.english(p,d,press,h.shot)
    press('Sign out')
    expect(d.get_by_label('Rakazo server')).to_be_visible()
    assert calls==['members/remove','invites/create','invites/cancel']+['invites/preview']*3+[
        'invites/accept','invites/preview','invites/preview','logout'],calls
    print('PASS',calls)
    print('PASS owner cancel and confirm, link reveal and revoke, expiry, preview, join once, switch, revocation and logout')


def native_chinese(p):
    sys.path.insert(0,str(root/'inbox'))
    import inbox
    inbox.target_home=home
    h.choose(p,label='DeepSeek',mode='Dark')
    h.prefs(p,'General')
    row=p.locator('.bt-set-row').filter(has=p.get_by_text('Language',exact=True))
    p.wait_for_timeout(1050)
    inbox.click(p,row.locator('.bt-set-control button').first)
    inbox.click(p,p.get_by_text('简体中文',exact=True).last)
    expect(p.locator('.bt-settings-nav')).to_contain_text('通用')
    p.wait_for_timeout(500)
    inbox.click(p,p.get_by_role('button',name='打开团队待答',exact=True))
    d=p.locator('.hv-team-dialog')
    def press(name):
        target=d.get_by_role('button',name=name,exact=True)
        expect(target).to_be_enabled()
        inbox.click(p,target)
    d.get_by_label('Rakazo 服务地址').fill(origin)
    press('继续')
    d.get_by_label('邮箱').fill(user['email'])
    d.get_by_label('密码').fill('temporary')
    press('登录')
    press('空间成员')
    expect(d.locator('.hv-space-person')).to_have_count(2)
    h.shot(p,'zh-owner')
    press('空间规则')
    expect(d).to_contain_text('空间单独设置')
    h.shot(p,'zh-rules')
    press('返回成员')
    press('移除')
    expect(d).to_contain_text('留在空间内')
    press('取消')
    assert not calls
    organization.chinese(p,d,press,h.shot)
    p.emulate_media(reduced_motion='reduce')
    p.set_viewport_size({'width':390,'height':844})
    p.wait_for_timeout(800)
    size=d.locator('.hv-team-body').evaluate('e=>[e.clientWidth,e.scrollWidth]')
    assert size[0]==size[1] and size[1]<=390,size
    h.shot(p,'org-zh-narrow')
    d.get_by_role('button',name='退出登录',exact=True).click()
    expect(d.get_by_label('Rakazo 服务地址')).to_be_visible()
    assert calls==['logout']
    print('PASS native clicks, Chinese dark, rules, remove canceled, reduced motion, no horizontal overflow',size)


native=sys.argv[3:]==['native']
with TemporaryDirectory(prefix="hive-agent-" if native else "team-members-") as tmp, sync_playwright() as pw, ThreadingHTTPServer(('127.0.0.1',0),Mock) as server:
    home=Path(tmp)
    for sub in ['tmp','run']:
        (home/sub).mkdir(mode=0o700)
    origin='http://127.0.0.1:'+str(server.server_port)
    Thread(target=server.serve_forever,daemon=True).start()
    def run(p):
        try:
            native_chinese(p) if native else exercise(p)
        except Exception:
            print('Response errors',errors,'calls',calls)
            h.shot(p,'failure')
            raise
    h.desktop(pw,home,run,nested=(os.environ['INNER'],os.environ['INNER_AUTH']))
    server.shutdown()
    assert not errors
