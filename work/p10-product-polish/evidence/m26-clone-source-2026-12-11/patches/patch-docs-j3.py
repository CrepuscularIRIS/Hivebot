import io
p = "/tmp/r38-run/docs-r38j.py"
s = io.open(p, encoding="utf-8").read()
old = '''            if root == R + "/" + E.rstrip("/") and f in ("README.md", "SHA256SUMS"):
                continue
'''
assert s.count(old) == 1, s.count(old)
new = '''            if os.path.relpath(os.path.join(root, f), R + "/" + E) in ("README.md", "SHA256SUMS"):
                continue
'''
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
compile(s, p, "exec")
print("ok")
