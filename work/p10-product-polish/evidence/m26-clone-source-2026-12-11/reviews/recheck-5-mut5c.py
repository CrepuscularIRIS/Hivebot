import os, re, sys, subprocess
R = '/tmp/bot-wt/r38-review6'
T = 'scripts/tests/product_docs_tables_test.py'; SPEC = 'docs/product/SPEC.md'
env = dict(PATH=os.environ['PATH'], HOME='/tmp/r38-review2/home', LANG='C.UTF-8', TMPDIR='/tmp/r38-review2/tmp', PYTHONDONTWRITEBYTECODE='1')
O = {p: open(os.path.join(R, p), 'rb').read() for p in (T, SPEC)}
def run():
    r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider', T], cwd=R, env=env, capture_output=True, text=True)
    ls = [x for x in r.stdout.splitlines() if x.strip()]
    return ('FAIL' if r.returncode else 'pass'), (ls[-1][:60] if ls else '')
def with_files(ch):
    try:
        for p, n in ch.items(): open(os.path.join(R, p), 'wb').write(n.encode('utf-8'))
        return run()
    finally:
        for p, b in O.items(): open(os.path.join(R, p), 'wb').write(b)
t = O[T].decode('utf-8')
sep_old = '        if len(rows) < 2 or not re.fullmatch('
i = t.index(sep_old); j = t.index(t.splitlines()[56].strip(), i) if False else None
lines = t.split(chr(10))
assert lines[56].lstrip().startswith('if len(rows) < 2 or not re.fullmatch('), lines[56][:50]
GM3 = chr(10).join(lines[:56] + ['        if len(rows) < 2:'] + lines[57:])
esc_i = [n for n, l in enumerate(lines) if 're.escape(chr(92) +' in l and 'line.strip()' in l]
assert len(esc_i) == 1, esc_i
GM4 = chr(10).join(lines[:esc_i[0]] + ['    text = line.strip()'] + lines[esc_i[0]+1:])
def d4():
    ls = O[SPEC].decode('utf-8').split(chr(10))
    for i, l in enumerate(ls):
        if l.startswith('|') and ls[i+1].startswith('|') and set(ls[i+1].replace('|', '').replace('-', '').replace(' ', '').replace(':', '')) == set():
            ls[i+1] = '| 不是分隔行 | 也不是 |'; return chr(10).join(ls)
out = []
out.append('原样守卫 | 真文档: %s | D4: %s' % (with_files({})[0][0], with_files({SPEC: d4()})[0][0]))
out.append('GM3 缺分隔行那一条不查 | 真文档: %s | D4: %s' % (with_files({T: GM3})[0][0], with_files({T: GM3, SPEC: d4()})[0][0]))
out.append('GM4 转义的竖线也算分隔符 | 真文档: %s %s' % with_files({T: GM4}))
for p, b in O.items(): assert open(os.path.join(R, p), 'rb').read() == b
import sys
out.append('restored: %r' % subprocess.run(['git', '-C', R, 'status', '--porcelain'], capture_output=True, text=True).stdout)
print(chr(10).join(out))
open('/tmp/r38-review5-out/mut5b.txt', 'w').write(chr(10).join(out) + chr(10))
