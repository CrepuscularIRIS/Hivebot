import json, pathlib
p = pathlib.Path('/tmp/r32-run/mutants-r3.json')
m = json.loads(p.read_text(encoding='utf-8'))
assert len(m) == 34, len(m)
FB = 'node "$REPO/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/close-browser.mjs" "$CDP" >/dev/null 2>&1\n'
m += [
 {'id': 'F6', 'what': '故障注入：探针关不掉时不改走浏览器级的 close-browser（第二次整改复查第 1 条的修法拆掉）', 'kind': 'sub', 'path': 'FI',
  'old': '  [ -z "$(my_pids)" ] || ' + FB, 'neu': '', 'tests': ['scripts/tests/xvfb_reap_test.py'], 'k': 'before_the_team_window or still_waiting'},
 {'id': 'F7', 'what': '故障注入：不看应用在不在，每次收尾都再发一次浏览器级的 close', 'kind': 'sub', 'path': 'FI',
  'old': '  [ -z "$(my_pids)" ] || ' + FB, 'neu': '  ' + FB, 'tests': ['scripts/tests/xvfb_reap_test.py'], 'k': 'fault_injection_check'},
 {'id': 'G4', 'what': '判定库版故障注入：守卫里的 v_refuse 2 改成 true', 'kind': 'sub', 'path': 'NEWFI',
  'old': 'declare -F xvfb_reap_pidfile >/dev/null || v_refuse 2', 'neu': 'declare -F xvfb_reap_pidfile >/dev/null || true', 'tests': ['scripts/tests/xvfb_reap_test.py'], 'k': 'library_verdict'},
 {'id': 'P5', 'what': '探针：wait-quiet 那一支不把毫秒数传进去', 'kind': 'sub', 'path': 'PROBE',
  'old': 'const r = await waitQuietCommand(a1);', 'neu': 'const r = await waitQuietCommand(1);', 'tests': ['scripts/tests/fault_probe_quiet_test.py'], 'k': 'wait_quiet'},
 {'id': 'P6', 'what': '探针：waitQuietCommand 的默认读数换成假的', 'kind': 'sub', 'path': 'PROBE',
  'old': '{ evaluate: ev = evaluate, now = Date.now, pause = sleep } = {}', 'neu': '{ evaluate: ev = (async () => null), now = Date.now, pause = sleep } = {}', 'tests': ['scripts/tests/fault_probe_quiet_test.py'], 'k': 'binds'},
 {'id': 'P7', 'what': '探针：waitQuietCommand 的默认时钟换成假的', 'kind': 'sub', 'path': 'PROBE',
  'old': '{ evaluate: ev = evaluate, now = Date.now, pause = sleep } = {}', 'neu': '{ evaluate: ev = evaluate, now: () => 0, pause = sleep } = {}', 'tests': ['scripts/tests/fault_probe_quiet_test.py'], 'k': 'binds'},
]
assert len({x['id'] for x in m}) == 40
p.write_text(json.dumps(m, ensure_ascii=False, indent=1) + chr(10), encoding='utf-8')
print('变异表', len(m), '项')
