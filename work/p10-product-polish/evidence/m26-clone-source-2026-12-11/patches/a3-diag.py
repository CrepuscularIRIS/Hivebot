#!/usr/bin/env python3
import sys, os, json, glob
sys.path.insert(0, sys.argv[1] + '/scripts')
import fresh_boot_evidence as fb
fresh = sys.argv[2]
sessions, main_ids = fb.load_evidence(fresh)
print('main_ids', main_ids)
for key, evs in sessions.items():
    main = fb._is_main_session(key, main_ids)
    first_human = next((i for i, e in enumerate(evs) if fb._is_human_user(e)), None)
    persona = [i for i, e in enumerate(evs) if e.get('type') == 'assistant/message' and any(fb.PERSONA in x.lower() for x in fb._assistant_texts(e))]
    relays = [i for i, e in enumerate(evs) if fb._is_kickoff_relay(e)]
    print('---', 'MAIN' if main else '    ', key.replace(fresh, '')[:110], 'events', len(evs), 'judge', fb.judge_a3(evs) if main else '-', 'first_human', first_human, 'persona_at', persona, 'relays', relays)
    if main:
        for i, e in enumerate(evs):
            t = e.get('type'); d = e.get('data') or {}
            src = d.get('source') if isinstance(d.get('source'), dict) else None
            if t in ('user/message', 'assistant/message'):
                txt = fb._user_text(e) if t == 'user/message' else ' | '.join(fb._assistant_texts(e))
                print('   ', i, t, (src or {}).get('kind', ''), (src or {}).get('role', ''), (src or {}).get('form', ''), 'human' if (t == 'user/message' and fb._is_human_user(e)) else '', repr(txt[:150]))
            elif t == 'tool/call':
                print('   ', i, t, d.get('name'), repr(json.dumps(d.get('arguments', ''), ensure_ascii=False)[:100]))
