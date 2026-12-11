import re, collections, subprocess
c = collections.Counter()
for l in open('/tmp/r37-review/tests3/collect.txt', encoding='utf-8'):
    if '::' in l and l.startswith('scripts/tests/'):
        c[l.split('::')[0].replace('scripts/tests/', '')] += 1
row = open('/tmp/bot-wt/r37-recheck2/docs/product/ACCEPTANCE.md', encoding='utf-8').read().split('\n')
BT = chr(96)
line = [l for l in row if l.startswith('| ' + BT + 'python3 -m pytest')][0]
doc = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'([a-z0-9_]+_test\.py)' + BT + r' (\d+) 条', line))
print('collected files:', len(c), 'doc files:', len(doc), 'same set:', set(c) == set(doc))
print('mismatches:', {k: (c[k], doc.get(k)) for k in c if c[k] != doc.get(k)})
print('total collected:', sum(c.values()), 'doc total:', re.search(r'(\d+) 条全过', line).group(1))
