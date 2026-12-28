"""Explicit saves in an isolated HOME. The downloaded records never go in the repository."""
import json


def exercise(p,d,press,shot,expect,home):
    folder=home/'Downloads'
    folder.mkdir(exist_ok=True)
    press('Audit log')
    expect(d).to_contain_text('Organization events')
    press('Filters')
    d.get_by_label('Action',exact=True).fill('credential.changed')
    press('Apply filters')
    events=d.locator('.hv-audit-event')
    expect(events.first).to_contain_text('credential.changed')
    shot(p,'audit')
    for cancel in (True,False):
        press('Export')
        press('Choose file')
        save=p.get_by_role('button',name='Save',exact=True)
        expect(save).to_be_visible(timeout=9000)
        inputs=[f for f in p.locator('input').all() if f.is_visible()]
        directory=next(f for f in inputs if f.input_value().startswith('/'))
        if directory.input_value()!=str(folder):
            directory.fill(str(folder))
            p.get_by_role('button',name='Go',exact=True).click()
        expect(directory).to_have_value(str(folder))
        if cancel:
            p.get_by_role('button',name='Cancel',exact=True).last.click()
            expect(d).to_contain_text('Export canceled')
            assert not list(folder.glob('*.jsonl'))
        else:
            save.click()
            expect(d).to_contain_text('Export saved')
    dest,=folder.glob('*.jsonl')
    assert dest.stat().st_mode & 0o077==0
    records=[json.loads(line) for line in dest.read_text().splitlines()]
    assert records and all(row['action']=='credential.changed' for row in records)
    assert len({row['organizationId'] for row in records})==1
    assert len({row['id'] for row in records})==len(records)
    assert len(records)==events.count()
    shot(p,'exported')
    print('PASS filtered audit export, canceled once, private permissions and matching records',len(records))
    press('Clear filters')
    press('Back to organization')
