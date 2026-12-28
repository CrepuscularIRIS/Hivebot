"""Read stopped, disposable Hive Lab test homes. Output only allowlisted labels and counts."""
from pathlib import Path
import json
import sqlite3
import sys

ROUTES = {
    'Scout': 'team-ds-scout/deepseek-v4.1-flash',
    'Plan': 'team-kimi/k3.1-pro',
    'Build 1': 'team-glm/glm-5.4',
    'Expert': 'team-m4/MiniMax-M4',
    'Desktop': 'opencode-go/hy4-flash',
    'Lead': 'team-ds/deepseek-v4.1-flash',
    'Verify': 'team-ds/deepseek-v4.1-flash',
}

def check(ok, message):
    if not ok:
        raise SystemExit(message)

def load(home):
    root = Path(home).resolve()/'.ds-bot/bot'
    check(not (root/'state.lock').exists(), 'Close the test host first')
    state = json.loads((root/'state.json').read_text())
    room, = state['rooms'].values()
    check(room['name']=='Hive Lab' and len(state['bots'])==7, 'Expected isolated Hive Lab fixture')
    bots = {b['name']:b for b in state['bots'].values()}
    check(set(bots)==set(ROUTES), 'Unexpected team')
    for name, route in ROUTES.items():
        check(bots[name]['model']==route and bots[name]['permission']=='workspace-write', 'Role drift')
    return root, state, room, bots

def ledger(root):
    return sqlite3.connect((root/'usage.sqlite').as_uri()+'?mode=ro',uri=True)

def private(home):
    root, _, _, bots = load(home)
    db = ledger(root)
    for name in ('Scout','Plan','Build 1','Expert','Desktop'):
        bot = bots[name]
        tail = json.loads((root/'chat-tails'/(bot['id']+'.json')).read_text())
        check(tail.get('lastBotAt') and tail['lastAt']==tail['lastBotAt'] and
              tail['preview']=='HIVE_OK', 'Expected final bot reply')
        rows = db.execute("""select provider, model, sum(calls), sum(output), sum(output=0)
            from calls where session=? and kind='turn' group by provider,model""",(tail['session'],)).fetchall()
        check(len(rows)==1 and '/'.join(rows[0][:2])==ROUTES[name] and rows[0][3]>0, 'Unexpected turn route')
        print('PASS',name,ROUTES[name],'HIVE_OK calls/output/zero-output-rows',*rows[0][2:])
    db.close()

def group(home):
    root, state, room, _ = load(home)
    check(room['permission']=='workspace-write','Group permissions changed')
    count = 0
    for path in (root.parent/'storages').rglob('session-*.json'):
        rows = json.loads(path.read_text()).get('record',{}).get('rows',{})
        permissions = rows.get('permissions',{}).get('val') or {}
        if permissions.get('sandbox') or permissions.get('approval'):
            check(permissions.get('sandbox')=='workspace-write' and permissions.get('approval')=='ask',
                  'Unexpected session permission')
            count += 1
    check(count>0,'No explicit session permissions found')
    print('PASS explicit session permission records workspace-write/ask',count)
    goal = room['goal']
    check(goal.get('flow')==1 and goal['status']=='complete', 'Incomplete Pstack flow')
    check(sum(m['who']=='User' for m in room['log'])==1, 'Expected one user request')
    seen, order = set(), {}
    for i, stage in enumerate(goal['stages'],1):
        check(stage['status']=='passed' and stage.get('evidence'),'Stage missing evidence')
        for task in stage['tasks']:
            owner = state['bots'][task['botId']]['name']
            check(owner not in order and task['status']=='done','Duplicate or unfinished task')
            order[owner] = i
            binding = '/'.join((goal['id'],task['id'],str(task.get('attempt',0))))
            cards = [c for c in room['tasks'].values() if c.get('flowTask')==binding]
            check(len(cards)==1,'Missing or duplicate task card')
            card, = cards
            check(card['botId']==task['botId'] and card['status']=='done' and card['result'].strip(),
                  'Card owner or result mismatch')
            if owner!='Lead':
                check(task.get('reportedCards')==[card['id']],'Missing member report')
            seen.add(card['id'])
            print('PASS stage',i,owner,'bound card and result')
    check(set(order)>={'Plan','Expert','Build 1','Verify'} and
          max(order['Plan'],order['Expert'])<order['Build 1']<order['Verify'],'Dependency order')
    check(seen==set(room['tasks']),'Orphan cards')
    check(not any(p.read_text().strip() for p in (root/'memory/groups').glob('*/MEMORY.md')),
          'Review unexpected group memory')
    check(room["log"][-1]["who"]=="Lead" and room["log"][-1]["text"].strip(),"Missing closing reply")
    print("PASS request to final Lead reply seconds",round((room["log"][-1]["time"]-room["log"][0]["time"])/1000))
    print('PASS single request, cards',len(seen),'seconds',round((goal['endedAt']-goal['startedAt'])/1000))
    db = ledger(root)
    routes = set()
    for provider,model,calls,output in db.execute("""select provider,model,sum(calls),sum(output)
        from calls where kind='turn' group by provider,model order by provider"""):
        route = provider+'/'+model
        check(route in ROUTES.values(),'Unrecognized provider')
        if output:
            routes.add(route)
        print('group turn',route,calls,output)
    check(routes=={ROUTES[k] for k in ('Lead','Plan','Expert','Build 1')}, 'Unexpected group routes')
    db.close()

if __name__=='__main__':
    {'private':private,'group':group}[sys.argv[1]](sys.argv[2])
