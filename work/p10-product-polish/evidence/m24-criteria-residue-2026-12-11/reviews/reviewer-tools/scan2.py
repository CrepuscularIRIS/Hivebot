import subprocess, re, collections
root = "/tmp/bot-wt/r37-review"
diff = subprocess.run(["git","-C",root,"diff","a16da02c","6a1b916f","--",".",":!*.png",":!*SHA256SUMS"],capture_output=True,text=True).stdout
added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
# 1) pure hex strings 32+ chars, with file context
files = {}
cur = None
for l in diff.splitlines():
    if l.startswith("+++ b/"): cur = l[6:]
    elif l.startswith("+") and not l.startswith("+++"):
        for m in re.findall(r"(?<![0-9a-f])[0-9a-f]{32,}(?![0-9a-f])", l):
            files.setdefault(m, set()).add(cur)
print("=== pure hex >=32 chars: %d distinct" % len(files))
for k, v in sorted(files.items(), key=lambda kv: -len(kv[1]))[:40]:
    print("  %s  len=%d  files=%d  e.g. %s" % (k[:70], len(k), len(v), sorted(v)[0][:110]))
# 2) 'key' assignments with literal values (not variables) in added lines
rx = re.compile(r"(?i)(key|token|secret|password|authorization)([\w]*)(\s*[=:]\s*)([\"']?)([A-Za-z0-9_\-./+=]{12,})")
c = collections.Counter()
for l in added:
    for m in rx.finditer(l):
        c[(m.group(1).lower()+m.group(2), m.group(5))] += 1
print("=== key/token/secret/password assignments with literal values: %d distinct" % len(c))
for (k, v), n in c.most_common(25):
    print("  %3d  %s = %s" % (n, k, v[:90]))
