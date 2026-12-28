"""Two real DSH child sessions from a local scripted model. No external tools or provider."""
from io import BytesIO
import json
from pathlib import Path
import sys
from threading import Event
sys.path.insert(0,str(Path(__file__).resolve().parent))
from team_smoke import Team, Fixture, api, execute
from playwright.sync_api import expect


class Replay(Fixture):
    def do_POST(self):
        raw=self.rfile.read(int(self.headers['Content-Length']))
        req=json.loads(raw)
        messages=str(req['messages'])
        if 'HIVE_PARENT' not in messages and 'HIVE_REJECT' in messages:
            self.server.scenario.rejected.set()
            self.send_error(400,'Synthetic provider refusal')
            return
        self.rfile=BytesIO(raw)
        super().do_POST()


class Subagents(Team):
    def __init__(self):
        self.started=Event()
        self.release=Event()
        self.rejected=Event()
        self.scheduled=0

    def reply(self,req):
        messages=str(req['messages'])
        if 'HIVE_PARENT' in messages and req.get('tools'):
            if self.scheduled==0:
                self.scheduled=1
                return 'subagent',dict(name='ledger',description='Check delivery totals',prompt='HIVE_CHECK return the totals.')
            if self.scheduled==1 and 'started subagent ledger' in messages:
                self.scheduled=2
                return 'subagent',dict(name='verify',description='Review test notes',prompt='HIVE_REJECT check the notes.')
        elif 'HIVE_CHECK' in messages:
            self.started.set()
            self.release.wait(60)

    def exercise(self,p,cdp,output):
        p.get_by_role('button',name='New…',exact=True).first.click()
        p.get_by_text('Add DSH Agent',exact=True).first.click()
        entry=p.get_by_placeholder('Message DSH Agent',exact=True)
        expect(entry).to_be_visible()
        state=api(p,'state',since=0)
        self.root=root=state['agents'][0]['sessions'][0]
        prompt='HIVE_PARENT Check the delivery and review the notes independently.'
        entry.fill(prompt)
        entry.press('Enter')
        try:
            p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
            panel=p.locator('.hv-children')
            ledger=panel.locator('.hv-child').filter(has_text='Check delivery totals')
            verify=panel.locator('.hv-child').filter(has_text='Review test notes')
            expect(ledger).to_have_attribute('data-child-state','running',timeout=20000)
            expect(verify).to_have_attribute('data-child-state','failed',timeout=20000)
            assert self.rejected.is_set() and self.started.is_set()
            expect(panel).not_to_contain_text('HIVE_')
            before=api(p,'session-subagents',hiveProgress=True,sessionId=root)['rows']
            assert {r['name']:r['status'] for r in before}=={'ledger':'running','verify':'failed'}
            expect(ledger).not_to_contain_text('Running · 0s',timeout=6000)
            p.screenshot(path=output/'children-running.png')
            print('PASS two DSH child sessions, elapsed time, provider failure isolated from running sibling',flush=True)
        finally:
            self.release.set()
        expect(ledger).to_have_attribute('data-child-state','done',timeout=20000)
        expect(verify).to_have_attribute('data-child-state','failed')
        p.screenshot(path=output/'children-settled.png')
        panel.get_by_role('button',name='Parent',exact=True).click()
        expect(p.get_by_text(prompt,exact=True).first).to_be_visible()
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=chats]').click()
        p.get_by_role('button',name='Chief, Chief of Staff').first.click()
        expect(entry).not_to_be_visible()
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
        ledger.click()
        detail=p.get_by_text('HIVE_CHECK return the totals.').first
        expect(detail).to_be_visible()
        expect(p.get_by_placeholder('Message Check delivery totals',exact=True)).to_be_visible()
        expect(p.get_by_text('Ready.',exact=True).first).to_be_visible()
        p.screenshot(path=output/'children-detail.png')
        verify.click()
        expect(p.get_by_text('HIVE_REJECT check the notes.').first).to_be_visible()
        expect(detail).not_to_be_visible()
        panel.get_by_role('button',name='Parent',exact=True).click()
        expect(entry).to_be_visible()
        expect(p.get_by_text(prompt,exact=True).first).to_be_visible()
        print('PASS Chief to completed and failed child transcripts and back to DSH parent',flush=True)


    def after_restart(self,p,cdp,output):
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=activity]').click()
        rows=api(p,'session-subagents',hiveProgress=True,sessionId=self.root)['rows']
        states={r['name']:r['status'] for r in rows}
        assert states=={'ledger':'done','verify':'interrupted'},states
        panel=p.locator('.hv-children')
        expect(panel).to_contain_text('Incomplete')
        panel.locator('[data-child-state=done]').click()
        expect(p.get_by_text('HIVE_CHECK return the totals.').first).to_be_visible()
        print('PASS cold restart preserves completed vs incomplete and child transcript navigation',flush=True)


if __name__=='__main__':
    execute(Subagents(),Replay)
