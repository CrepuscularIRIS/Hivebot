from pathlib import Path
import re
p = Path('/tmp/bot-wt/r38/scripts/tests/clone_source_test.py')
t = p.read_text(encoding='utf-8')
a = '''span(text, 'CLONE="${ACCEPT_CLONE_URL:-', lambda l: l.endswith('"')),'''
assert t.count(a) == 1, t.count(a)
t = t.replace(a, '''span(text, 'CLONE="${ACCEPT_CLONE_URL:-', lambda l: True),      # 这一行后面带着注释，不是以引号结尾：只取它本身''')
a = '''        out.summary = (r / "summary.txt").read_text(encoding="utf-8")
'''
assert t.count(a) == 1, t.count(a)
t = t.replace(a, a + '''        out.steps = {n: (r / "out" / (n + ".txt")).read_text(encoding="utf-8") for n in ("11-clean-install-walk", "12-demo")}   # step() 把每一步的输出写进文件，不在标准输出里
''')
n1 = len(re.findall(r'(walk saw [^\n]*?), out\.stdout\)', t))
n2 = len(re.findall(r'(demo saw [^\n]*?), out\.stdout\)', t))
assert (n1, n2) == (3, 3), (n1, n2)
t = re.sub(r'(walk saw [^\n]*?), out\.stdout\)', r'\1, out.steps["11-clean-install-walk"])', t)
t = re.sub(r'(demo saw [^\n]*?), out\.stdout\)', r'\1, out.steps["12-demo"])', t)
p.write_text(t, encoding='utf-8')
print('fixed')
