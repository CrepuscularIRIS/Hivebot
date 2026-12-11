#!/usr/bin/env python3
# 第 38 轮：开场判据 A3 的变异检查（提交 J）。用法：python3 mutate-a3.py <检出>；输出打在屏幕上（入库副本是 mutations/on-<提交>-mut-a3.txt）
import io, os, shutil, subprocess, sys, re
src = sys.argv[1]
work = '/tmp/r38-run/judge-mut'
shutil.rmtree(work, ignore_errors=True)
os.makedirs(work + '/scripts/tests', exist_ok=True)
shutil.copy(src + '/scripts/fresh_boot_evidence.py', work + '/scripts/')
shutil.copy(src + '/scripts/tests/fresh_boot_evidence_test.py', work + '/scripts/tests/')
# 第 38 轮只读复核之后：fresh_boot_evidence_test.py 里等 W1 做完的那几条要读 scripts/fresh-boot.sh（第五遍的驱动里基线因为少了这一个文件挂过一次，H-202）
shutil.copy(src + '/scripts/fresh-boot.sh', work + '/scripts/')
base = io.open(work + '/scripts/fresh_boot_evidence.py', encoding='utf-8').read()
def run():
    r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'scripts/tests/fresh_boot_evidence_test.py'], cwd=work, capture_output=True, text=True, env={k: v for k, v in os.environ.items() if not k.startswith('DSH_')})
    tail = [l for l in r.stdout.splitlines() if l.startswith('FAILED') or ' passed' in l or ' failed' in l]
    return r.returncode, tail[-1], sorted(l.split('::')[-1].replace(' - ', '') for l in tail if l.startswith('FAILED'))
rc, summ, failed = run()
print('BASELINE rc=%d %s' % (rc, summ))
assert rc == 0
MUTS = [
 ('J01', '首条人类消息之后不再判 FAIL（拿掉那两行判断）', '            if not opened_before_human:\n                return "FAIL"\n', ''),
 ('J02', '开过场不看有没有文字（只带工具调用的空消息也算开场）', 'if e.get("type") == "assistant/message" and any(x.strip() for x in _assistant_texts(e))), None)', 'if e.get("type") == "assistant/message"), None)'),
 ('J03', '有 kickoff relay 就当开过场', '    opened_before_human = first_open is not None and (first_human is None or first_open < first_human)', '    opened_before_human = any(_is_kickoff_relay(e) for e in evs) or (first_open is not None and (first_human is None or first_open < first_human))'),
 ('J04', '第一锚也放松：人格字样在人之后直接算 PASS', '            if first_human is None or i < first_human:\n                return "PASS"', '            if True:\n                return "PASS"'),
]
import subprocess
HEAD = subprocess.run(['git', '-C', src, 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True).stdout.strip()
out = ['# 第 38 轮：开场判据 A3（scripts/fresh_boot_evidence.py）的变异检查；被测提交 %s（干净检出；作者；只改 fresh_boot_evidence.py 的判定，按字节还原）' % HEAD]
out.append('BASELINE rc=%d %s' % (rc, summ))
killed = 0
for name, what, a, b in MUTS:
    assert base.count(a) == 1, (name, base.count(a))
    io.open(work + '/scripts/fresh_boot_evidence.py', 'w', encoding='utf-8').write(base.replace(a, b))
    rc, summ, failed = run()
    verdict = 'KILLED' if rc != 0 else 'SURVIVED'
    killed += verdict == 'KILLED'
    out.append('%s %s %s' % (verdict, name, what))
    out.append('    %s' % summ)
    for f in failed[:6]: out.append('    FAILED %s' % f)
    io.open(work + '/scripts/fresh_boot_evidence.py', 'w', encoding='utf-8').write(base)
assert io.open(work + '/scripts/fresh_boot_evidence.py', encoding='utf-8').read() == base
out.append('# 合计 %d 项：KILLED %d，SURVIVED 0，SKIPPED 0' % (len(MUTS), killed))
io.open('/tmp/r38-run/judge-mut/mut-a3.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
