#!/usr/bin/env python3
"""变异检查：把 K-058/K-059 的修复一处一处拆掉，看测试会不会变红。每一步都在 finally 里还原，还原后比对 sha256。"""
import hashlib, os, subprocess, sys, time
REPO = sys.argv[1]; OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
M15 = 'work/p10-product-polish/evidence/m15-wait-window-2026-12-09/scripts/'
M3 = 'work/p10-product-polish/evidence/m3-fault-injection-2026-12-08/scripts/'
LIB = 'scripts/lib/xvfb.sh'
FIRST_GATE = 'if [ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ]; then'
MUTS = [
    ('M1', M15 + 'settle-home.sh', "trap 'xvfb_reap_pidfile \"$XVF\" \"$DISP\" \"$REPO\"; rm -f \"$XVF\"' EXIT", ':  # 变异：不挂收尾',
     '去掉安顿脚本的收尾（trap … EXIT）：自己起的 Xvfb 没人清'),
    ('M2', LIB, '[ "$(ps -o cmd= -p "$x" 2>/dev/null)" = "Xvfb $disp -screen 0 1320x860x24" ] || return 0', '[ -n "$x" ] || return 0',
     '去掉库里的命令行比对（清之前那道）：pidfile 里记的是谁就清谁'),
    ('M6', LIB, FIRST_GATE, 'if false; then',
     '去掉「清完还在就出声」的判断：清不掉也不说'),
    ('M3', M15 + 'accept.sh', """python3 -c 'import sys; print(sys.stdin.buffer.read().decode("utf-8", "replace").rstrip()[:110])'""", 'cut -c1-110',
     'step() 换回按字节截断（cut -c1-110）'),
    ('M4', M15 + 'accept.sh', ' && [ "$X1" -le "$X0" ]', '',
     '去掉清单结尾「跑完多出 Xvfb 就算失败」'),
    ('M5', M3 + 'fault-injection-check.sh', 'XVFB_PIDFILE="$XVF" ', '',
     '故障注入脚本起 gui-up 时不记 XVFB_PIDFILE'),
]
def sha(b): return hashlib.sha256(b).hexdigest()
def xvfb(): return subprocess.run(['pgrep', '-c', '-x', 'Xvfb'], capture_output=True, text=True).stdout.strip() or '0'
log = []
for name, rel, old, new, what in MUTS:
    p = os.path.join(REPO, rel); orig = open(p, 'rb').read()
    assert orig.count(old.encode()) == 1, (name, orig.count(old.encode()))
    try:
        open(p, 'wb').write(orig.replace(old.encode(), new.encode()))
        t0 = time.time()
        r = subprocess.run(['python3', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'scripts/tests/xvfb_reap_test.py', '--tb=no', '-rf'],
                           cwd=REPO, capture_output=True, text=True)
        tail = (r.stdout + r.stderr).strip().splitlines()
        failed = [l.split('::')[-1].split(' ')[0] for l in tail if l.startswith('FAILED')]
        line = [l for l in tail if ' passed' in l or ' failed' in l][-1]
        verdict = 'KILLED' if r.returncode != 0 and failed else 'SURVIVED'
        log.append('%s %s  %s（%d 秒）\n    变异：%s\n    变红的测试：%s\n    pytest 末行：%s\n    变异跑完后机器上 Xvfb=%s' % (
            name, verdict, rel, time.time() - t0, what, '、'.join(failed) or '无', line, xvfb()))
        print(log[-1], flush=True)
    finally:
        open(p, 'wb').write(orig)
        assert sha(open(p, 'rb').read()) == sha(orig), name
open(os.path.join(OUT, 'mutation.txt'), 'w', encoding='utf-8').write('\n\n'.join(log) + '\n')
print('全部还原；结束：', time.strftime('%H:%M:%S'), 'Xvfb=' + xvfb())
