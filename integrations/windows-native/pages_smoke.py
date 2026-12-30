"""Isolated pages, conflict, link revoke and meeting replay."""
from contextlib import contextmanager
from pathlib import Path
import sys
import urllib.request
from urllib.error import HTTPError
from playwright.sync_api import expect
sys.path.insert(0,str(Path(__file__).parent))
from team_smoke import Team, execute, api

@contextmanager
def delayed_list(page):
    held=[]
    def pause(route):
        req=route.request
        body=req.post_data_json if req.method=='POST' else {}
        if body.get('endpoint')=='reply-pages' and body['payload'].get('op')=='list':
            held.append(route)
        else:
            route.continue_()
    page.route('**/api/bot',pause)
    try:
        yield
        # The DOM update can reach Playwright before the route callback.
        for _ in range(50):
            if held:break
            page.wait_for_timeout(20)
        assert len(held)==1
    finally:
        for route in held:route.continue_()
        page.unroute('**/api/bot',pause)

class Pages(Team):
    created=False
    def reply(self,req):
        import json
        if not self.created and req.get('tools') and 'Save review' in json.dumps(req['messages']):
            assert 'save_page' in [t['function']['name'] for t in req['tools']]
            self.created=True
            return 'save_page',dict(title='From Chief',source='Please review the desktop build.')

    def exercise(self,p,cdp,output):
        p.on('pageerror',lambda e:print('UI error',str(e)[:120]))
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        def start(name):
            p.locator('.hv-library').get_by_text(name,exact=True).click()
        start('Pages')
        dlg=p.locator('.hv-paper')
        def button(text):dlg.get_by_role('button',name=text,exact=True).click(timeout=6000)
        def save(n):
            button('Save')
            expect(dlg).to_contain_text(f'v{n} / {n}')
        def fill(label,value):dlg.get_by_label(label,exact=True).fill(value,timeout=4500)
        button('New page')
        fill('Title','Windows checklist')
        fill('Document text','Verify the native driver')
        save(1)
        row,=api(p,'reply-pages',op='list')
        fill('Document text','Test update')
        save(2)
        stale=p.evaluate("""async payload=>(await fetch('/api/bot',{method:'POST',headers:{'content-type':'application/json'},
          body:JSON.stringify({endpoint:'reply-pages',payload})})).json()""",
          dict(op='edit',expected=1,pageId=row['id'],title='Conflicting edit',text='Old draft'))
        assert not stale['ok']
        button('←')
        expect(dlg.get_by_label('Document text')).to_have_value('Verify the native driver')
        button('Compare versions')
        diff=dlg.locator('.hv-revision')
        expect(diff.locator('[data-change=del] code')).to_have_text('Verify the native driver')
        expect(diff.locator('[data-change=add] code')).to_have_text('Test update')
        expect(diff).to_contain_text('v1 → v2')
        assert api(p,'reply-pages',op='get',pageId=row['id'])['version']==2
        p.screenshot(path=output/'revision.png')
        button('Restore as new version')
        expect(dlg).to_contain_text('v3 / 3')
        expect(diff).to_have_count(0)
        button('Compare versions')
        expect(diff).to_contain_text('v2 → v3')
        expect(diff.locator('[data-change=add] code')).to_have_text('Verify the native driver')
        button('Hide changes')
        print('PASS read-only version comparison, restore creates v3, previous comparison cleared')
        p.screenshot(path=output/'page.png')
        button('Share locally')
        button('Confirm')
        link=dlg.get_by_label('Read-only link').input_value(timeout=5000)
        assert link.startswith('http://127.0.0.1:')
        fetch=urllib.request.build_opener(urllib.request.ProxyHandler({})).open
        with fetch(link,timeout=3) as resp:
            assert b'Verify the native driver' in resp.read()
        button('Revoke link')
        expect(dlg.get_by_label('Read-only link')).to_have_count(0)
        try:fetch(link,timeout=3)
        except HTTPError as error:assert error.code==404
        else:raise AssertionError('Link still live')
        print('PASS native page revisions, conflict, restore, read-only link and revoke',flush=True)
        fill('Document text','My unsaved correction')
        api(p,'reply-pages',op='edit',pageId=row['id'],expected=3,title='Windows checklist',text='Another author')
        button('Save')
        expect(dlg.get_by_role('alert')).to_be_visible()
        expect(dlg.get_by_label('Document text')).to_have_value('My unsaved correction')
        p.screenshot(path=output/'draft-conflict.png')
        button('Save private copy')
        expect(dlg).to_contain_text('v1 / 1')
        saved=api(p,'reply-pages',op='list')
        assert len(saved)==2
        copy,=[r for r in saved if r['id']!=row['id']]
        assert not copy['shared'] and not copy.get('botId') and not copy.get('groupId')
        assert api(p,'reply-pages',op='get',pageId=copy['id'])['text']=='My unsaved correction'
        assert api(p,'reply-pages',op='get',pageId=row['id'])['text']=='Another author'
        print('PASS concurrent edit keeps both authors and creates a separate private copy only on request',flush=True)
        button('Delete')
        button('Confirm')
        expect(dlg).to_contain_text('Windows checklist')
        p.keyboard.press('Escape')
        expect(dlg).to_have_count(0)
        start('Meetings')
        button('New meeting')
        fill('Title','Windows review')
        fill('Local time','2027-01-05T11:30')
        save(1)
        fill('Document text','Review the checklist.\nDecision: ship after testing.\nAction: check the Windows installer.')
        save(2)
        button('Summarize locally')
        expect(dlg.locator('.hv-minutes')).to_contain_text('Action: check the Windows installer.')
        expect(dlg.locator('input[type=checkbox]')).not_to_be_checked()
        p.screenshot(path=output/'meeting.png')
        dlg.get_by_role('checkbox').check()
        expect(dlg.get_by_text('Draft minutes',exact=True)).to_have_count(0)
        dlg.get_by_role('checkbox').uncheck()
        button('Draft minutes')
        expect(dlg.get_by_label('Title',exact=True)).to_have_value('Minutes · Windows review')
        expect(dlg.locator('textarea')).to_have_value('Windows review\n\n2027-01-05 11:30 · Meeting v2\n\nOpening points\n• Review the checklist.\n\nDecision excerpts\n• Decision: ship after testing.\n\nFollow-up excerpts\n• Action: check the Windows installer.')
        button('Back to meeting')
        button('Cancel')
        expect(dlg.get_by_text('Save',exact=True)).to_be_enabled()
        p.keyboard.press('Escape')
        button('Confirm')
        expect(dlg.get_by_label('Title',exact=True)).to_have_value('Windows review')
        expect(dlg.get_by_role('checkbox')).not_to_be_checked()
        assert len(api(p,'reply-pages',op='list'))==2
        print('PASS dictation blocks drafting, unsaved minutes can be kept or discarded without a new page',flush=True)
        button('Back')
        expect(dlg.locator('time')).to_have_text('2027-01-05 11:30')
        dlg.locator('time').click()
        button('Delete')
        button('Confirm')
        expect(dlg).to_contain_text('No meetings')
        assert len(api(p,'reply-pages',op='list'))==1
        print('PASS meeting calendar, transcript text, local summary, consent off and deletion',flush=True)
        p.keyboard.press('Escape')
        expect(dlg).to_have_count(0)
        lead=api(p,'state',since=0)['mainBotId']
        api(p,'update-bot',id=lead,model='litellm/ui-replay')
        p.wait_for_timeout(900)
        entry=p.locator('.dsb-composer textarea')
        entry.fill('Save review')
        entry.press('Enter')
        for _ in range(80):
            rows=api(p,'reply-pages',op='list')
            if len(rows)==2:break
            p.wait_for_timeout(180)
        assert self.created and len(rows)==2
        assert rows[0]['botId']==lead
        start('Pages')
        dlg.get_by_text('From Chief',exact=True).click()
        expect(dlg).to_contain_text('Chat members')
        fill('Document text','Revised by the reviewer')
        save(2)
        assert api(p,'reply-pages',op='get',pageId=rows[0]['id'])['text']=='Revised by the reviewer'
        print('PASS DSH save_page, chat binding and human revision',flush=True)

        # The library module loads before DS Bot resolves the profile's
        # locale. Check both the entry points and the dialogs after reload.
        p.evaluate("localStorage.setItem('ds-bot:language','zh')")
        p.reload()
        expect(p.locator('html')).to_have_attribute('lang','zh')
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        library=p.locator('.hv-library')
        expect(library).to_be_visible()
        print('Library labels',library.inner_text().splitlines(),flush=True)
        expect(library.get_by_role('button')).to_have_text(['文档','会议'])
        start('文档')
        expect(p.get_by_role('dialog',name='文档',exact=True)).to_be_visible()
        dlg.get_by_text('From Chief',exact=True).click()
        expect(dlg.get_by_label('正文')).to_have_value('Revised by the reviewer')
        fill('正文','复核 Windows 安装步骤。')
        button('保存')
        expect(dlg).to_contain_text('v3 / 3')
        assert api(p,'reply-pages',op='get',pageId=rows[0]['id'])['text']=='复核 Windows 安装步骤。'
        p.screenshot(path=output/'zh-page.png')
        fill('正文','未保存的改动')
        p.keyboard.press('Escape')
        expect(dlg).to_contain_text('放弃未保存内容？')
        button('取消')
        expect(dlg.get_by_label('正文')).to_have_value('未保存的改动')
        fill('正文','复核 Windows 安装步骤。')
        # Hold the real list request. Esc must still work during a slow
        # refresh and its eventual reply must not reopen the library.
        with delayed_list(p):
            button('返回')
            expect(dlg).to_have_attribute('aria-busy','true')
            p.keyboard.press('Escape')
            expect(dlg).to_have_count(0)
        start('会议')
        expect(p.get_by_role('dialog',name='会议',exact=True)).to_be_visible()
        expect(p.get_by_role('dialog',name='文档',exact=True)).to_have_count(0)
        print('PASS cancelled discard kept the draft, Escape during list refresh closed Pages without reopening',flush=True)
        button('新建会议')
        fill('标题','安装验收')
        fill('本地时间','2027-01-06T14:30')
        fill('正文','决定先验收后台操作。待办：核对接管和交还。')
        button('保存')
        expect(dlg).to_contain_text('v1 / 1')
        button('本机摘要')
        expect(dlg.locator('.hv-minutes section')).to_have_text(['决策摘录决定先验收后台操作。','待办摘录待办：核对接管和交还。'])
        expect(dlg.locator('input[type=checkbox]')).not_to_be_checked()
        p.screenshot(path=output/'zh-meeting.png')
        self.original='\n'.join(['开场介绍。']*60)+'\n发布日待确认。不同意直接上线。是否决定上线？\n决定先验收后台操作。\n待办由小林负责。'
        fill('正文',self.original)
        expect(dlg.get_by_text('起草纪要',exact=True)).to_have_count(0)
        button('保存')
        expect(dlg).to_contain_text('v2 / 2')
        button('本机摘要')
        expect(dlg.locator('[data-excerpt=decisions] button')).to_have_text(['决定先验收后台操作。'])
        expect(dlg.locator('[data-excerpt=review] button')).to_have_text(['发布日待确认。','不同意直接上线。','是否决定上线？'])
        dlg.locator('textarea').evaluate('e=>e.scrollTop=0')
        button('不同意直接上线。')
        p.wait_for_timeout(250)
        assert dlg.locator('textarea').evaluate('e=>e.scrollTop>0'), 'Selected transcript sentence is off screen'
        p.screenshot(path=output/'zh-minutes-source.png')
        assert dlg.locator('textarea').evaluate('e=>e.value.slice(e.selectionStart,e.selectionEnd)')=='不同意直接上线。'
        print('PASS exact source selection and tentative, negative and question excerpts kept out of decisions',flush=True)
        dlg.get_by_text('起草纪要',exact=True).scroll_into_view_if_needed()
        p.wait_for_timeout(260)
        p.screenshot(path=output/'zh-minutes-review.png')
        button('起草纪要')
        expect(dlg.get_by_label('标题',exact=True)).to_have_value('纪要 · 安装验收')
        assert len(api(p,'reply-pages',op='list'))==3
        self.report=dlg.locator('textarea').input_value()
        assert '会议记录 v2' in self.report and '待核对\n• 发布日待确认。' in self.report
        self.report=self.report.replace('• 是否决定上线？','• 上线时间留待下一次评审。')
        fill('正文',self.report)
        button('保存')
        expect(dlg).to_contain_text('v1 / 1')
        expect(dlg).to_contain_text('已单独存入文档')
        row,=[r for r in api(p,'reply-pages',op='list') if r['title']=='纪要 · 安装验收']
        self.report_id=row['id']
        assert not row.get('botId') and not row.get('groupId') and not row['shared']
        p.screenshot(path=output/'zh-minutes-saved.png')
        button('返回会议')
        expect(dlg.locator('textarea')).to_have_value(self.original)
        expect(dlg.get_by_role('checkbox')).not_to_be_checked()
        print('PASS only explicit Save creates one private minutes page, source text and version retained',flush=True)
        button('返回')
        expect(dlg.locator('time')).to_have_text('2027-01-06 14:30')
        day=dlg.locator('[data-date="2027-01-06"]')
        expect(day).to_have_attribute('data-meetings','1')
        button('上月')
        expect(dlg.get_by_label('月份')).to_have_value('2026-12')
        button('下月')
        day.click()
        expect(day).to_have_attribute('aria-pressed','true')
        fill('搜索标题','不存在此项')
        expect(day).to_have_attribute('data-meetings','0')
        expect(dlg.locator('time')).to_have_count(0)
        fill('搜索标题','')
        expect(day).to_have_attribute('data-meetings','1')
        button('新建会议')
        expect(dlg.get_by_label('本地时间')).to_have_value('2027-01-06T09:00')
        fill('标题','界面走查')
        button('保存')
        expect(dlg).to_contain_text('v1 / 1')
        button('返回')
        expect(day).to_have_attribute('data-meetings','2')
        expect(dlg.locator('time')).to_have_text(['2027-01-06 09:00','2027-01-06 14:30'])
        dlg.locator('[data-date="2027-01-07"]').click()
        expect(dlg.locator('time')).to_have_count(0)
        button('整月')
        expect(dlg.locator('time')).to_have_count(2)
        day.click()
        p.wait_for_timeout(300)
        p.screenshot(path=output/'zh-calendar.png')
        print('PASS calendar year boundary, day filtering, search counts, chosen day default and ordered agenda',flush=True)
        print('PASS Chinese library and dialog titles, cross-language v3, calendar, excerpts and consent off',flush=True)

    def after_restart(self,p,cdp,output):
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        library=p.locator('.hv-library')
        # A forced process kill can discard the temporary renderer locale.
        # Use the actual UI language, keeping all document checks identical.
        expect(library).to_be_visible()
        locale=p.locator('html').get_attribute('lang')
        labels=library.get_by_role('button')
        print('Pages restart locale',locale,'labels',labels.all_text_contents(),flush=True)
        p.screenshot(path=output/'pages-restart.png')
        assert locale in ('en','zh'),locale
        def label(en,zh):return zh if locale=='zh' else en
        pages=label('Pages','文档')
        meetings=label('Meetings','会议')
        expect(labels).to_have_text([pages,meetings])
        library.get_by_text(pages,exact=True).click()
        paper=p.locator('.hv-paper')
        paper.get_by_text('纪要 · 安装验收',exact=True).click()
        expect(paper.locator('textarea')).to_have_value(self.report)
        paper.locator('textarea').fill(self.report+'\n已复查')
        paper.get_by_text(label('Save','保存'),exact=True).click()
        expect(paper).to_contain_text('v2 / 2')
        assert api(p,'reply-pages',op='get',pageId=self.report_id,version=1)['text']==self.report
        p.keyboard.press('Escape')
        expect(paper.get_by_text('纪要 · 安装验收',exact=True)).to_be_visible()
        p.keyboard.press('Escape')
        expect(paper).to_have_count(0)
        library.get_by_text(meetings,exact=True).click()
        paper.get_by_label(label('Month','月份'),exact=True).fill('2027-01')
        paper.get_by_text('安装验收',exact=True).click()
        expect(paper.locator('textarea')).to_have_value(self.original)
        expect(paper).to_contain_text('v2 / 2')
        paper.get_by_text(label('Delete','删除'),exact=True).click()
        with delayed_list(p):
            paper.get_by_text(label('Confirm','确认'),exact=True).click()
            expect(paper.locator('time')).to_have_text(['2027-01-06 09:00'])
            expect(paper.locator('[data-date="2027-01-06"]')).to_have_attribute('data-meetings','1')
            expect(paper).to_have_attribute('aria-busy','true')
        expect(paper).to_have_attribute('aria-busy','false')
        expect(paper.locator('time')).to_have_text(['2027-01-06 09:00'])
        print('PASS deleted meeting removed before slow list refresh returned, correct count after refresh',flush=True)
        assert not any('安装验收' in r['title'] and r['id']!=self.report_id for r in api(p,'reply-pages',op='list'))
        assert api(p,'reply-pages',op='get',pageId=self.report_id)['text']==self.report+'\n已复查'
        print('PASS restart, independent document v1 and v2, original meeting intact until deletion, minutes retained',flush=True)

if __name__=='__main__':execute(Pages())
