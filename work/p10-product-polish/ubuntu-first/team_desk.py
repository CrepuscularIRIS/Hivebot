"""Ubuntu Pstack replay with loopback model responses and a real isolated desktop."""
import json
from pathlib import Path
import secrets
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/'quiet-replay'), str(HERE.parents[2]/'integrations/windows-native')]
from guard import verify
from project_smoke import LocalProject, Routes, api, execute, expect


class TeamDesk(LocalProject):
    def prepare(self, home, env):
        self.root = home/'.hivebot-desks'
        self.token = 'Hive-' + secrets.token_hex(5)
        self.assigned = False
        self.step = 0
        super().prepare(home, env)
        self.acknowledged = False

    def reply(self, req):
        messages = req.get('messages', [])
        if not req.get('tools') or self.token not in str(messages):
            return
        last = messages[-1]
        if req['model'] == 'deepseek-v4.1-flash':
            if not self.assigned:
                self.assigned = True
                goal = 'In the team desktop, type ' + self.token + ' into Notes and click Save.'
                args = json.dumps(dict(to='Desktop', goal=goal))
                return 'run_code', dict(description='Delegate the save to Desktop',
                                        code='return await tools.delegate_work('+args+')')
            if last['role'] == 'tool' and 'Called Desktop in "Hive Lab"' in str(last['content']):
                self.acknowledged = True
                return 'Desktop has the task.'
            if 'Desktop completed ' + self.token in str(messages):
                return 'I received the Desktop report.'
            return
        assert req['model'] == 'hy4-flash' and self.assigned
        print('Desktop protocol step', self.step, last['role'], flush=True)
        if self.step in (1, 3, 5):
            assert 'image_url' in str(last), str(last)[:160]
        elif self.step:
            assert 'Input delivered' in str(last), str(last)[:160]
        if self.step == 5:
            self.step += 1
            return 'Desktop completed ' + self.token
        actions = [dict(op='frame'), dict(op='text', text=self.token), dict(op='frame'),
                   dict(op='click', x=40, y=65), dict(op='frame')]
        args = actions[self.step]
        self.step += 1
        return 'run_code', dict(description='Team desktop · '+args['op'],
                                code='return await tools.hive_desktop('+json.dumps(args)+')')

    def exercise(self, p, cdp, output):
        state = api(p, 'state', since=0)
        room = next(r['id'] for r in state['rooms'] if r['name']=='Hive Lab')
        bot = next(b['id'] for b in state['bots'] if b['name']=='Desktop')
        def seat(op, **kw):
            return api(p, 'hive-seat', botId=bot, op=op, **kw)
        assert not state['computer']['enabled']
        btn = p.locator('.hv-computer')
        btn.click()
        p.get_by_label('Let Bots use the computer', exact=True).first.click()
        expect(btn).to_contain_text('Ready', timeout=18000)
        p.keyboard.press('Escape')
        def tab(name):
            p.locator(f'.hv-tabs[data-placement=sidebar] [data-hive-pane="{name}"]').click()
        p.locator('.bt-row').filter(has_text='Desktop').first.click()
        tab('local')
        p.locator('[data-hive-open=computer]').click()
        p.locator('.hv-seat-entry button').click()
        panel = p.locator('.hv-seat')
        panel.get_by_label('Desktop sharing', exact=True).click(timeout=5000)
        p.get_by_text('Team · Hive Lab', exact=True).last.click(timeout=5000)
        panel.get_by_role('button', name='Start desktop').click()
        expect(panel.locator('.hv-seat-view')).to_be_visible(timeout=28000)
        current = seat('status')
        assert current['ready'] and current['groupId'] == room
        p.keyboard.press('Escape')
        expect(panel).to_have_count(0)
        tab('chats')
        p.locator('.bt-row').filter(has_text='Hive Lab').first.click()
        entry = p.locator('.dsb-composer textarea')
        expect(entry).to_have_attribute('placeholder', 'Message Hive Lab')
        entry.fill('Ask Desktop to save '+self.token+' in the isolated team desktop.')
        entry.press('Enter')
        def stored():
            return [x.read_text() for x in self.root.rglob('notes.txt')]
        for i, op in enumerate(['frame','text','frame','click','frame']):
            kind = 'Screenshot' if op=='frame' else 'Input'
            request = p.get_by_role('button', name='Desktop · Hive Lab · '+kind, exact=True)
            request.click(timeout=24000)
            sheet = p.locator('.hv-review-sheet')
            expect(sheet.locator('img')).to_be_visible()
            pending = seat('status')['waiting']
            assert pending['op'] == op and self.step == i+1
            if op == 'text':
                expect(sheet.locator('code')).to_contain_text(self.token)
            if op == 'click':
                expect(sheet.locator('code')).to_contain_text('Click (40, 65)')
                p.screenshot(path=output/'approve-save.png')
            if i < 4:
                assert self.token not in stored()
            else:
                assert stored() == [self.token], stored()
                p.screenshot(path=output/'saved.png')
            sheet.get_by_role('button', name='Allow once').click()
            expect(sheet).to_have_count(0)
            old = seat('answer', seat=current['seat'], requestId=pending['id'], approve=True)
            assert old == {'error':'expired'}
            print('PASS', op, 'approved once, stale approval rejected', flush=True)
        expect(p.get_by_text('Desktop completed '+self.token, exact=True).first).to_be_visible(timeout=20000)
        tab('activity')
        done = p.locator('.hv-jobs [data-status=done]')
        expect(done).to_have_count(1, timeout=20000)
        expect(done).to_contain_text('Desktop')
        assert self.acknowledged and self.step == 6 and stored()==[self.token]
        p.wait_for_timeout(650)  # let the sidebar transition finish before capture
        expect(done).to_be_visible()
        p.screenshot(path=output/'team-result.png')
        print('PASS Pstack Lead → Desktop, GTK Save click, notes.txt equals group token', self.token, flush=True)
        assert seat('stop', seat=current['seat']) == {}
        assert seat('inbox') == dict(running=0,requests=[])
        reopened = seat('start', groupId=room)
        assert reopened.get('ready') and reopened['seat'] != current['seat']
        assert stored() == [self.token]
        assert seat('stop', seat=reopened['seat']) == {}
        assert seat('inbox') == dict(running=0,requests=[])
        print('PASS persisted through desktop restart, no remaining guests or approvals', flush=True)


if __name__ == '__main__':
    verify()
    execute(TeamDesk(), Routes)
