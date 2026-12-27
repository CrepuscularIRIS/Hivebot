"""Run only on the two disposable QA profiles after the app has stopped."""
from pathlib import Path
import json
import sqlite3
import sys

def check(ok, message):
    if not ok:
        raise ValueError(message)

def audit(path, expected, marker):
    root = path/'.ds-bot/bot'
    check(not (root/'state.lock').exists(), 'Close the test app first')
    state = json.loads((root/'state.json').read_text())
    rooms = {r['name']:r for r in state['rooms'].values()}
    check(set(rooms) == {'Hive QA','Control'}, 'Use disposable test groups only')
    room = rooms['Hive QA']
    goal = room['goal']
    check(goal['flow']==1 and goal['status']=='complete', 'Unfinished Pstack goal')
    check(len(goal['stages'])==len(expected), 'stage count')
    receipts=[]
    for i,(stage,owners) in enumerate(zip(goal['stages'],expected)):
        check(stage['status']=='passed' and stage.get('evidence'), 'missing stage evidence')
        names=[]
        for task in stage['tasks']:
            names.append(state['bots'][task['botId']]['name'])
            check(task['status']=='done' and len(task['reportedCards'])==1, 'missing report')
            card_id, = task['reportedCards']
            card = room['tasks'][card_id]
            binding = '/'.join((goal['id'],task['id'],str(task.get('attempt',0))))
            check(card.get('flowTask')==binding and card['botId']==task['botId'], 'mismatched task')
            check(card['status']=='done' and card['result'].strip(), 'missing result')
            receipts.append(card_id)
        check(sorted(names)==sorted(owners),'unexpected assignment')
        print('PASS stage',i+1,', '.join(names))
    check(len(receipts)==len(set(receipts))==len(room['tasks']), 'unexpected duplicate or orphan cards')
    print('PASS cards',len(receipts),'Pstack goal seconds',round((goal['endedAt']-goal['startedAt'])/1000))
    notes=list((root/'memory/groups').glob('*/MEMORY.md'))
    check(len(notes)==1 and notes[0].parent.name==room['id'],'unexpected group memory')
    entries=[l for l in notes[0].read_text().splitlines() if l.startswith('- ')]
    check(len(entries)==1 and marker in entries[0] and 'by: Lead' in entries[0], 'wrong memory')
    check(rooms['Control']['log'][-1]['text'].strip() in ['未设置','本群未设置'], 'wrong control reply')
    if marker=='青柠小结':
        check('海盐小结' not in entries[0] and 'updated:' in entries[0], 'stale memory')
        check('Plan' in goal['summary'] and 'Expert' in goal['summary'], 'substitution not disclosed')
        check(any(b.get('blocked',{}).get('code')=='QUOTA' and b['name']=='Expert' for b in state['bots'].values()),'missing quota')
    print('PASS single group entry, control group negative')
    db=sqlite3.connect((root/'usage.sqlite').as_uri()+'?mode=ro&immutable=1',uri=True)
    for row in db.execute('select provider,model,sum(calls),sum(output) from calls group by provider,model order by provider'):
        print('usage',*row)
    db.close()

if __name__=='__main__':
    root=Path(sys.argv[1]).resolve()
    audit(root/'first',[['Plan','Scout'],['Build 1'],['Verify']],'蓝舟验收')
    audit(root/'second',[['Plan'],['Verify']],'青柠小结')
