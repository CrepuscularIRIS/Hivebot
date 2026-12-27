"""Loopback contract double for the CI desktop and native-input replay."""
from playwright.sync_api import expect

class OrganizationFixture:
    def __init__(self):
        self.sent=[]
        self.role='owner'
        self.mine=dict(userId='owner',name='Kai',email='owner@example.test',manageable=False,roleChangeable=False)

    def handle(self,server,body):
        path=server.path.removeprefix('/rpc/organizations/')
        assert server.headers.get('x-rakazo-space-id')==('studio' if path=='integrations' else None)
        manager=self.role=='owner'
        if path=='list':
            info=dict(id='alpha',name='Orchard',defaultSpaceId='studio',spaceIds=['studio'],role=self.role,canManage=manager)
            if manager:
                info['policy']=dict(allowGuests=True,allowPersonalMcp=True,allowCustomApis=True,allowPersonalPlugins=True,
                                    allowPersonalModels=False,allowNeverAsk=False,allowPermanentApprovals=False)
            result=dict(activeOrganizationId='alpha',organizations=[info])
        elif path=='integrations':
            assert manager
            result=[dict(kind='app',name='Calendar',connectedMembers=2,shared=0),
                    dict(kind='mcp',name=None,connectedMembers=1,shared=1)]
        elif path=='members/list':
            assert body['json']=={'organizationId':'alpha'}
            peer=dict(userId='guest',name='Mira',email='guest@example.test',role='member',
                      manageable=manager,roleChangeable=manager)
            if manager:
                peer['monthlyUsage']=dict(calls=7,tokens=1650,missingTokens=2,unpriced=1,measuredUsd=0.14,estimatedUsd=0.0005,
                                          settledUsd=0.1,reservedUsd=0.04,budgetCents=1250,editable=True)
            result=dict(members=[dict(self.mine,role=self.role),peer],allowedDomains=['example.test'],
                        canManage=manager,invitations=[])
        elif path=='invitations/createMany':
            assert body['json']==dict(organizationId='alpha',emails=['a@example.test','b@example.test'])
            self.sent.append(path)
            result=dict(failed=['b@example.test'],manual=[])
        else:
            raise AssertionError('unexpected organization write')
        return server.result(200,dict(json=result))

    def english(self,p,d,press,shot):
        press('Organizations')
        d.get_by_text('Monthly usage',exact=True).click()
        expect(d).to_contain_text('Known tokens')
        expect(d).to_contain_text('Unpriced calls · 1')
        expect(d).to_contain_text('Held · $0.04')
        shot(p,'org-usage')
        press('Policies')
        press('Load summary')
        expect(d).to_contain_text('Calendar')
        expect(d).to_contain_text('Members · 1 / Shared · 1')
        press('Invitations · 0')
        box=d.get_by_placeholder('Up to 50 emails',exact=False)
        box.fill('a@example.test, b@example.test, A@example.test')
        press('Review')
        expect(d.get_by_text('a@example.test',exact=True)).to_have_count(1)
        assert not self.sent
        press('Send invitations')
        expect(d.get_by_role('status')).to_contain_text('Email sent by service · 1')
        expect(d.get_by_role('status')).to_contain_text('Not invited · b@example.test')
        press('Members · 2')
        press('Make admin')
        expect(d).to_contain_text('Grant admin rights')
        self.role='member'
        press('Confirm')
        expect(d.get_by_role('alert')).to_contain_text('changed')
        expect(d.get_by_text('Mira',exact=True)).to_have_count(0)
        press('Reload organizations')
        expect(d.get_by_text('Mira',exact=True)).to_be_visible()
        expect(d.get_by_text('Make admin',exact=True)).to_have_count(0)
        expect(d.get_by_text('Monthly usage',exact=True)).to_have_count(0)
        assert self.sent==['invitations/createMany']
        print('PASS organization usage and inventory, batch review, dedup, partial failure, demotion denies write and clears stale member controls')

    def chinese(self,p,d,press,shot):
        press('返回团队')
        press('组织管理')
        expect(d.get_by_text('成员 · 2',exact=True)).to_be_visible()
        shot(p,'org-zh')
        press('策略')
        expect(d).to_contain_text('永久审批')
        shot(p,'org-zh-policy')
        press('邀请 · 0')
        box=d.get_by_placeholder('最多 50 个邮箱',exact=False)
        box.fill('a@example.test，b@example.test，A@example.test')
        press('核对')
        expect(d.get_by_text('a@example.test',exact=True)).to_have_count(1)
        shot(p,'org-zh-review')
        press('取消')
        expect(box).to_be_visible()
        assert not self.sent
        print('PASS native organization controls and canceled batch with zero recipients contacted')
