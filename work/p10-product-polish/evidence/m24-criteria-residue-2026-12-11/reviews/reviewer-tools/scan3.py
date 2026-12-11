import subprocess, re, collections, os
root = "/tmp/bot-wt/r37-recheck"
def run(*a): return subprocess.run(["git","-C",root,*a],capture_output=True,text=True).stdout
diff = run("diff","6a1b916f","5a7a836b","--",".",":!*.png",":!*SHA256SUMS")
added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
print("added lines:", len(added))
Q = "[^\\x22\\x27 <>)]*"
pats = {
 "url_with_token_param": "https?://" + Q + "[?&](?:token|key|api_key|secret|sig|signature|auth|access_token)=" + Q,
 "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}",
 "ipv4_non_loopback": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
 "bearer_or_basic": r"(?i)\b(?:bearer|basic) [A-Za-z0-9._~+/=-]{12,}",
 "sk_like": r"\bsk-[A-Za-z0-9_-]{16,}",
 "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
 "hex32plus": r"(?<![0-9a-f])[0-9a-f]{32,}(?![0-9a-f])",
 "home_path": r"/(?:home|Users)/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?(?:/[A-Za-z0-9_.-]+)?",
 "tmp_path": r"/tmp/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?",
 "key_literal": r"(?i)(?:key|token|secret|password)[A-Za-z_]*\s*[=:]\s*[\x22\x27]?([A-Za-z0-9_\-./+=]{12,})",
 "ws_url": "wss?://" + Q,
}
for name, p in pats.items():
    rx = re.compile(p); c = collections.Counter()
    for l in added:
        for m in rx.findall(l):
            if name == "ipv4_non_loopback" and (m.startswith("127.") or m == "0.0.0.0"): continue
            c[m] += 1
    print("=== %s: %d distinct, %d total" % (name, len(c), sum(c.values())))
    for k, v in c.most_common(30):
        print("  %5d  %s" % (v, k[:170]))
c = collections.Counter(m for l in added for m in re.findall(r"(?i).{0,40}token=.{0,60}", l))
print("=== lines with 'token=' : %d" % sum(c.values()))
for k, v in c.most_common(8): print("  %5d  %s" % (v, k[:160]))
