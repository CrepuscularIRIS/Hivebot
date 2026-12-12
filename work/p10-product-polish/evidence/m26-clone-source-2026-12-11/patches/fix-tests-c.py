from pathlib import Path
p = Path("/tmp/bot-wt/r38/scripts/tests/clone_source_test.py")
t = p.read_text(encoding="utf-8")
a = 'tuple(l[5:] for l in c.splitlines()'
assert t.count(a) == 1
t = t.replace(a, 'tuple(l[5:-1] for l in c.splitlines()')
a = 'APPIMAGE=不是真的 AppImage'
assert t.count(a) == 1
t = t.replace(a, 'APPIMAGE=dummy-appimage')
a = """="$\\{AC1_CLONE_URL:-"""
assert t.count(a) == 1, t.count(a)
t = t.replace(a, """="\\$\\{AC1_CLONE_URL:-""")
p.write_text(t, encoding="utf-8")
print("fixed")
