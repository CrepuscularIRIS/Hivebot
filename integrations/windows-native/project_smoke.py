"""Empty-home Pstack replay. Both API protocols are served by local test doubles."""
from pathlib import Path
import json, re, subprocess, sys, time
from threading import Event
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, Fixture, execute, api
from playwright.sync_api import expect
from native import save, collect_keys
from pstack import provision

class Routes(Fixture):
    def do_POST(self):
        req=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        scenario=self.server.scenario
        model=req['model']
        is_probe=len(req.get('messages',[]))==1 and '"Hi"' in json.dumps(req['messages'])
        if is_probe:scenario.probes.append(model)
        owner={'deepseek-v4.1-flash':'go','hy4-flash':'go','MiniMax-M4':'expert',
               'glm-5.4':'build','k3.1-pro':'plan'}[model]
        auth=self.headers.get('Authorization','').removeprefix('Bearer ') or self.headers.get('x-api-key','')
        assert auth=='local-'+owner
        if is_probe and model=='MiniMax-M4' and scenario.probes.count(model)==1:
            self.send_response(429)
            self.send_header('Content-Type','application/json')
            self.end_headers()
            self.wfile.write(b'{"error":{"message":"quota private-provider-note"}}')
            return
        if model not in scenario.seen:print('STUB',model,flush=True)
        scenario.seen.add(model)
        if owner=='plan':
            if not is_probe and hasattr(scenario,'release_plan'):scenario.release_plan.wait(35)
            else:time.sleep(2)
        result=scenario.reply(req)
        self.send_response(200)
        self.send_header('Content-Type','text/event-stream')
        self.end_headers()
        def emit(data,label=''):
            line=('event: '+label+'\n' if label else '')+'data: '+json.dumps(data)+'\n\n'
            self.wfile.write(line.encode())
        answer='Received '+owner
        if isinstance(result,str):
            answer,result=result,None
        if 'continual-learning: only explicit durable preferences' in json.dumps(req,ensure_ascii=False):
            changes=[]
            if scenario.preference in json.dumps(req) and not scenario.reviewed:
                scenario.reviewed=True
                changes=[dict(op='add',text=scenario.preference),
                         dict(op='add',text='Always export all reviews as XML.')]
                print('PASS Pstack continual-learning rule on actual automatic review request',flush=True)
            answer=json.dumps(dict(changes=changes))
        if owner!='go':
            def event(label,**data):emit(dict(type=label,**data),label)
            event('message_start',message=dict(type='message',role='assistant',content=[],model=model,id='msg_replay',
                                               usage=dict(input_tokens=11,output_tokens=0)))
            event('content_block_start',index=0,content_block=dict(type='text',text=''))
            event('content_block_delta',index=0,delta=dict(type='text_delta',text=answer))
            event('content_block_stop',index=0)
            event('message_delta',delta=dict(stop_reason='end_turn'),usage=dict(output_tokens=4))
            event('message_stop')
            return
        delta={'role':'assistant'}
        if result:
            name,params=result
            delta['tool_calls']=[dict(index=0,id='call_'+str(time.time_ns()),type='function',
                function={'name':name,'arguments':json.dumps(params)})]
        else:delta['content']=answer
        for token,end in [(delta,None),({},'tool_calls' if result else 'stop')]:
            emit(dict(id='chatcmpl-native',model=model,object='chat.completion.chunk',created=int(time.time()),
                     choices=[dict(index=0,delta=token,finish_reason=end)]))
        self.wfile.write(b'data: [DONE]\n\n')

class LocalProject(Team):
    preference='Always use metric units in future release reports.'
    reviewed=False
    def prepare(self,home,env):
        self.probes=[]
        self.seen=set()
        self.sent=set()
        self.ack=set()
        self.home=home/'team'
        runtime=self.app/'build/runtime' if sys.platform=='win32' else self.app.parent
        self.node=runtime/'primary-runtime/dependencies/node/bin'/('node.exe' if sys.platform=='win32' else 'node')
        provision(self.app,self.home,self.node,runtime,env)
        data=self.home/'data'
        env.update(DS_BOT_HOME=str(data),DS_BOT_WORKSPACE=str(self.home/'workspace'))
        self.env=dict(env,DS_BOT_RUNTIME_DIR=str(runtime),DS_BOT_APP='1',DS_BOT_APP_VERSION='0.4.15',
                      DS_BOT_APP_USER_DATA=str(home/'shell'),DS_BOT_UI_DIR=str(self.app/'ui/dist'))
        profile=data/'profiles/ds-bot/cordis.patch.yml'
        text=profile.read_text('utf8')
        text,n=re.subn('baseURL: https://[^\\s]+','baseURL: http://127.0.0.1:'+str(self.port)+'/v1',text)
        assert n==6 and 'https://' not in text
        profile.write_text(text,encoding='utf8')
        values=iter(['local-go','local-plan','local-build','local-expert'])
        save(data/'.credentials.yaml',collect_keys(lambda _:next(values)))
        self.memo='Keep all weekly reports in French.'


class Project(LocalProject):
    def reply(self,req):
        history=json.dumps(req.get('messages',[]),ensure_ascii=False)
        last=req['messages'][-1]
        if last.get('role')=='tool':
            ack=re.search(r'Called (Plan|Build 1|Desktop|Expert|Verify) in "Hive Lab"',str(last.get('content')))
            if ack:
                self.ack.add(ack[1])
                print('ACK',ack[1],flush=True)
        if 'PSTACK-TEST' not in history or not req.get('tools'):return
        if req['model']=='glm-5.4':
            from source_smoke import PR, CODE
            return f'Check the [permission guard]({CODE}).\n\n[Windows Native · Computer Use and Pstack]({PR})'
        if 'Pstack · 当前可派成员' in history and 'continual-learning' in history:
            if 'run_code' in [t['function']['name'] for t in req['tools']]:
                for name in ['Plan','Build 1','Desktop','Expert','Verify']:
                    if name not in self.sent:
                        self.sent.add(name)
                        print('DELEGATE',name,flush=True)
                        args=json.dumps(dict(to=name,goal='Check fixture '+name))
                        return 'run_code',dict(description='Assign the test to '+name,code='return await tools.delegate_work('+args+')')
    def exercise(self,p,cdp,output):
        s=api(p,'state',since=0)
        assert not s['computer']['enabled'] and len(s['bots'])==7
        room=s['rooms'][0]['id']
        self.room=room
        api(p,'memory-add',roomId=room,scope='group',topic='Reports',text=self.memo)
        assert self.memo in json.dumps(api(p,'memory-view',roomId=room))
        assert self.memo not in json.dumps(api(p,'memory-view',botId=s['mainBotId']))
        print('PASS explicit project memory isolated from Lead private chat',flush=True)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.get_by_text('Test five models',exact=True).click(timeout=6000)
        pane=p.locator('.hv-check-list')
        pane.get_by_role('button',name='Group usage',exact=True).click()
        pane.get_by_role('button',name='Mark start',exact=True).click(timeout=9000)
        expect(pane.locator('[data-usage-change=active]')).to_be_visible()
        expect(pane.locator('[data-usage-count="0"]')).to_have_count(7)
        p.keyboard.press('Escape')
        expect(pane).to_have_count(0)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=chats]').click()
        p.locator('.bt-row').filter(has_text='Hive Lab').first.click()
        entry=p.locator('.dsb-composer textarea')
        self.release_plan=Event()
        entry.fill('PSTACK-TEST   Plan, implement and review the local fixture. '+self.preference)
        entry.press('Enter')
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
        jobs=p.locator('.hv-jobs')
        jobs.locator('[data-status=running]').first.wait_for(timeout=25000)
        summary=jobs.locator('.hv-work-summary')
        expect(summary.locator('.hv-work-counts [data-kind=active]')).to_be_visible()
        plan=jobs.locator('[data-status=running]').filter(has_text='Plan')
        expect(plan.locator('.bt-mark')).to_have_attribute('data-state','working',timeout=12000)
        expect(plan.locator('.hv-job-role')).to_be_visible()
        p.screenshot(path=output/'running.png')
        try:
            plan.locator('.hv-job-live').click()
            activity=p.locator('.bt-group-activity-body')
            expect(activity).to_contain_text('Check fixture Plan',timeout=12000)
            expect(activity.locator('[role=alert]')).to_have_count(0)
            p.screenshot(path=output/'live-turn.png')
            p.keyboard.press('Escape')
            expect(activity).to_have_count(0)
            print('PASS native room activity matches Plan assignment before public delivery')
        finally:
            self.release_plan.set()
        for _ in range(300):
            if len(self.ack)==5 and len(self.seen)==5:break
            p.wait_for_timeout(200)
        assert self.ack==self.sent and len(self.ack)==5 and len(self.seen)==5, (self.ack,self.seen)
        p.wait_for_timeout(2000)
        p.screenshot(path=output/'project.png')
        done=jobs.locator('[data-status=done]')
        expect(done).to_have_count(5,timeout=20000)
        expect(done.locator('.hv-job-live')).to_have_count(0)
        expect(summary).to_contain_text('5 done')
        expect(summary).to_contain_text('Results 5')
        expect(summary.locator('.hv-work-open')).to_be_visible()
        expect(p.locator('.hv-post[data-source=pull]').first).to_be_attached()
        print('PASS Activity shows five finished delegations, five public anchors and linked group deliverable',flush=True)
        p.emulate_media(reduced_motion='reduce')
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=chats]').click()
        p.locator('.bt-row').filter(has_text='Desktop').filter(has_not_text='Hive Lab').first.click()
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
        expect(done).to_have_count(5)
        assert done.first.evaluate('el => getComputedStyle(el).animationName')=='none'
        print('PASS reduced motion disables activity row animation',flush=True)
        summary.locator('.hv-work-open').click()
        expect(entry).to_have_attribute('placeholder','Message Hive Lab')
        done.filter(has_text='Build 1').locator('.bt-delegation-link').click()
        expect(entry).to_have_attribute('placeholder','Message Hive Lab')
        card=p.locator('.hv-post[data-source=pull]').first
        expect(card).to_be_in_viewport(timeout=9000)
        p.wait_for_timeout(500)
        p.screenshot(path=output/'group-result.png')
        citation=p.locator('.hv-cite').filter(has_text='permission guard').first
        citation.get_by_role('button').click()
        expect(citation.get_by_role('tooltip')).to_contain_text('L16–L22')
        p.screenshot(path=output/'group-citation.png')
        p.keyboard.press('Escape')
        print('PASS Build 1 result opens the PR card and file-line preview in Hive Lab',flush=True)
        print('PASS live delegation, five completed rows and result link',flush=True)
        print('PASS five local model routes via real Pstack delegation tools',flush=True)
        for _ in range(130):
            if self.reviewed and self.preference in json.dumps(api(p,'memory-view',roomId=room)):break
            p.wait_for_timeout(180)
        else:raise AssertionError('Automatic memory not found')
        assert self.preference not in json.dumps(api(p,'memory-view',botId=s['mainBotId']))
        assert 'Always export all reviews as XML.' not in json.dumps(api(p,'memory-view',roomId=room))
        print('PASS rejected fabricated preference without direct user evidence',flush=True)
        print('PASS automatic group preference saved, absent from private memory',flush=True)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.get_by_text('Test five models',exact=True).click(timeout=6000)
        pane=p.locator('.hv-check-list')
        expect(pane.locator('[data-route]')).to_have_count(5)
        expect(pane.get_by_text('http://127.0.0.1:'+str(self.port)+'/v1',exact=True)).to_have_count(5)
        def usage(compare=False):
            pane.get_by_role('button',name='Group usage',exact=True).click()
            expect(pane.locator('[data-usage-role]')).to_have_count(7,timeout=9000)
            counts={r.get_attribute('data-usage-role'):int(r.locator('[data-usage-count]').get_attribute('data-usage-count'))
                    for r in pane.locator('[data-usage-role]').all()}
            assert all(n>0 for role,n in counts.items() if role!='Scout'),counts
            assert counts['Scout']==0 and counts['Verify']>0 and counts['Lead']>0
            assert not pane.locator('.hv-check-warning').count()
            if compare:
                expect(pane.locator('[data-usage-change=active]')).to_be_visible()
                p.screenshot(path=output/'model-usage-change.png')
                pane.get_by_role('button',name='Clear start',exact=True).click()
                expect(pane.locator('[data-usage-change]')).to_have_count(0)
                print('PASS seven zero baselines, six active roles since mark, clear restored daily totals',flush=True)
            p.wait_for_timeout(300)
            p.screenshot(path=output/'model-usage.png')
            pane.get_by_role('button',name='Connection',exact=True).click()
            return counts
        before=usage(compare=True)
        assert not self.probes
        print('PASS local group ledger matched six working members, unused Scout zero, no model probe',flush=True)
        pane.get_by_text('Send five tests',exact=True).click()
        expect(pane.locator('[data-outcome=ok]')).to_have_count(4,timeout=20000)
        failed=pane.locator('[data-outcome=failed]')
        expect(failed).to_have_count(1,timeout=15000)
        expect(failed).to_have_attribute('data-route','team-m4')
        expect(failed).to_contain_text('Rate limited')
        assert 'private-provider-note' not in pane.inner_text()
        assert len(self.probes)==5 and set(self.probes)==self.seen
        p.screenshot(path=output/'model-limit.png')
        print('PASS one Hi per route, M4 throttled, no raw error or fallback, four successes retained',flush=True)
        failed.get_by_role('button',name='Retry Expert',exact=True).click()
        expect(pane.locator('[data-outcome=ok]')).to_have_count(5,timeout=20000)
        assert pane.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        assert len(self.probes)==6 and self.probes[-1]=='MiniMax-M4'
        # Capture the text in the test renderer, never read or write a physical clipboard.
        p.evaluate('''() => Object.defineProperty(navigator,'clipboard',{configurable:true,value:{
            writeText:async text=>{window.checkReport=text}
        }})''')
        pane.get_by_role('button',name='Copy test log',exact=True).click()
        expect(pane.get_by_role('button',name='Copied',exact=True)).to_be_visible()
        report=p.evaluate('() => window.checkReport')
        assert len(report.splitlines())==8 and report.count(' | LOCAL | ')==6
        assert 'RATE_LIMIT' in report and report.count(' | OK ')==5 and report.count('team-m4/MiniMax-M4')==2
        assert all(x not in report for x in ('local-go','local-expert','TEAM_','private-provider-note','127.0.0.1',self.preference))
        print('PASS six local receipts including rate limit and retry, no key, chat, raw errors or local port',flush=True)
        p.screenshot(path=output/'model-check.png')
        assert usage()==before
        assert len(self.probes)==6
        print('PASS only M4 retried, all five local routes passed, group counts exclude probes',flush=True)

        # On a short window, scrolling the dialog to reach the scope trigger
        # after Copy used to dismiss the native popup before the option click.
        viewport=p.context.new_cdp_session(p)
        viewport.send('Emulation.setDeviceMetricsOverride',dict(width=1024,height=720,deviceScaleFactor=1,mobile=False))
        # In this disposable team only, move Expert to the DS route. The new
        # group must not inherit Hive Lab's M4 usage, nor rewrite its history.
        p.keyboard.press('Escape')
        expect(pane).to_have_count(0)
        expert=next(b['id'] for b in s['bots'] if b['name']=='Expert')
        ds='team-ds/deepseek-v4.1-flash'
        api(p,'update-bot',id=expert,model=ds)
        other=api(p,'create-room',members=[expert,s['mainBotId']],admin=expert,name='Review room',greet=False)['id']
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=chats]').click()
        p.locator('.bt-row').filter(has_text='Review room').first.click()
        expect(entry).to_have_attribute('placeholder','Message Review room')
        entry.fill('Confirm receipt of the second fixture.')
        entry.press('Enter')
        expect(p.get_by_text('Received go',exact=True).first).to_be_visible(timeout=18000)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.get_by_text('Test five models',exact=True).click()
        pane.get_by_role('button',name='Group usage',exact=True).click()
        scope=pane.get_by_label('Usage scope',exact=True)
        row=pane.locator('[data-usage-role="Expert"]')
        count=row.locator('[data-usage-count]')
        def select(label,room_id):
            scope.click()
            p.get_by_role('option',name=label,exact=True).click()
            expect(scope).to_have_attribute('data-value',room_id)
            expect(pane.locator('[data-usage-scope]')).to_have_attribute('data-usage-scope',room_id)
            expect(row).to_contain_text('Current binding · '+ds)
        def copy_usage():
            pane.get_by_role('button',name='Copy usage',exact=True).click()
            expect(pane.get_by_role('button',name='Copied',exact=True)).to_be_visible()
            text=p.evaluate('() => window.checkReport')
            assert all(x not in text for x in ('Hive Lab','Review room',room,other,expert,'TEAM_','127.0.0.1',
                                              'local-go','local-expert','private-provider-note',self.preference))
            assert len(text.splitlines())==11
            return text
        expect(scope).to_have_attribute('data-value',room)
        expect(count).to_have_attribute('data-usage-count',str(before['Expert']))
        expect(row).not_to_contain_text('Other calls')
        pane.locator('[data-usage-role="Verify"]').scroll_into_view_if_needed()
        expect(scope).to_be_in_viewport(ratio=1)
        expect(pane.get_by_role('button',name='Copy usage',exact=True)).to_be_in_viewport(ratio=1)
        assert 'SELECTED GROUP' in copy_usage()
        select('Review room',other)
        expect(count).to_have_attribute('data-usage-count','0')
        expect(row).to_contain_text('Other calls · '+ds+' × 1')
        expect(count).to_have_text('0 on preset')
        assert 'Expert | '+ds+' | team-m4/MiniMax-M4 | 0 | '+ds+' x 1' in copy_usage()
        row.scroll_into_view_if_needed()
        expect(scope).to_be_in_viewport(ratio=1)
        expect(pane.get_by_role('button',name='Copied',exact=True)).to_be_in_viewport(ratio=1)
        p.screenshot(path=output/'usage-changed.png')
        select('All groups','')
        expect(count).to_have_attribute('data-usage-count',str(before['Expert']))
        expect(row).to_contain_text('Other calls · '+ds+' × 1')
        assert 'ALL GROUPS' in copy_usage()
        select('Hive Lab',room)
        expect(row).not_to_contain_text('Other calls')
        assert len(self.probes)==6
        viewport.send('Emulation.clearDeviceMetricsOverride')
        print('PASS 1024x720 group selector and copy action remain visible after scrolling to Verify')
        print('PASS Expert M4 only in Hive Lab, DS only in Review room, combined totals and sanitized group receipts',flush=True)
        p.keyboard.press('Escape')
        expect(pane).to_have_count(0)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=chats]').click()
        p.locator('.bt-row').filter(has_text='Desktop').first.click()
        expect(entry).to_have_attribute('placeholder','Message Desktop')
        pill=p.locator('.bt-pill').filter(has_text='Desktop').first
        expect(pill).to_be_visible()
        if pill.get_attribute('aria-expanded')!='true':pill.click()
        p.locator('.bt-model-trigger:visible').filter(has_text='HY 4.1').first.click()
        p.locator('.bt-model-search-input:visible').first.fill('Build 1')
        label=p.locator('.hv-model-members:visible').first
        expect(label).to_have_text('Build 1')
        p.screenshot(path=output/'model-member.png')
        p.keyboard.press('Escape')
        assert next(b for b in api(p,'state',since=0)['bots'] if b['name']=='Desktop')['model']=='opencode-go/hy4-flash'
        assert len(self.probes)==6
        print('PASS member search shows assigned model without switching Desktop or sending probes')
    def stopped(self):
        subprocess.run([self.node,'--input-type=module','-'],cwd=self.app,env=self.env,timeout=65,check=True,
            input="""import {withBot} from './hive/host.mjs'
import assert from 'node:assert/strict'
await withBot(process.env.DS_BOT_HOME,process.env.DS_BOT_WORKSPACE,async api=>{
const s=await api('state')
assert.equal(s.bots.length,7)
assert.equal(s.computer.enabled,false)
const m=await api('memory-view',{roomId:s.rooms.find(r=>r.name==='Hive Lab').id})
assert.ok(JSON.stringify(m).includes('Keep all weekly reports in French.'))
assert.ok(JSON.stringify(m).includes('Always use metric units in future release reports.'))
assert.ok(!JSON.stringify(m).includes('Always export all reviews as XML.'))
console.log('PASS restarted DS Bot host retained team and group memory')
})""".encode())


class CrossedKey(LocalProject):
    """Use only synthetic credentials in a second, empty, loopback-only profile."""
    def prepare(self,home,env):
        super().prepare(home,env)
        profile=self.home/'data/profiles/ds-bot/cordis.patch.yml'
        text=profile.read_text('utf8')
        assert text.count('apiKeyEnv: TEAM_M4_API_KEY')==1
        profile.write_text(text.replace('apiKeyEnv: TEAM_M4_API_KEY','apiKeyEnv: TEAM_DS_API_KEY'),encoding='utf8')

    def exercise(self,p,cdp,output):
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.get_by_text('Test five models',exact=True).click()
        pane=p.locator('.hv-check-list')
        m4=pane.locator('[data-route=team-m4]')
        expect(m4).to_contain_text('Check the preset key reference')
        expect(m4.get_by_role('button')).to_be_disabled()
        expect(pane.get_by_text('Send five tests',exact=True)).to_be_disabled()
        assert not self.probes
        pane.get_by_role('button',name='Test Desktop',exact=True).click()
        expect(pane.locator('[data-route=opencode-go]')).to_have_attribute('data-outcome','ok',timeout=12000)
        assert self.probes==['hy4-flash']
        assert all(s not in pane.inner_text() for s in ['local-go','local-expert','TEAM_DS_API_KEY','TEAM_M4_API_KEY'])
        p.screenshot(path=output/'model-blocked.png')
        print('PASS M4 bound to the Go reference blocked before any probe, independent HY check still worked',flush=True)


if __name__=='__main__':
    execute(Project(),Routes)
    execute(CrossedKey(),Routes)
