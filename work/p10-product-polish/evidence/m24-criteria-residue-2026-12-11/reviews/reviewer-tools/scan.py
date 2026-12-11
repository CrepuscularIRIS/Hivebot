import subprocess, re, collections
root = "/tmp/bot-wt/r37-review"
diff = subprocess.run(["git", "-C", root, "diff", "a16da02c", "6a1b916f", "--", ".", ":!*.png", ":!*SHA256SUMS"], capture_output=True, text=True).stdout
added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
pats = {
 "url_with_token_param": r"https?://[^ \"'<>)]*[?&](?:token|key|api_key|secret|sig|signature|auth|access_token)=[^ \"'<>)]*",
 "email": r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}",
 "ipv4_non_loopback": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
 "home_path": r"/(?:home|Users)/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)?",
 "tmp_path": r"/tmp/[A-Za-z0-9_.-]+",
 "bearer_or_basic": r"(?i)\b(?:bearer|basic) [A-Za-z0-9._~+/=-]{12,}",
 "long_hex_or_base64": r"\b[A-Za-z0-9+/_-]{40,}\b",
 "websocket_or_host": r"wss?://[^ \"'<>)]+",
 "phone_cn": r"(?<!\d)1[3-9]\d{9}(?!\d)",
 "sk_like": r"\bsk-[A-Za-z0-9_-]{16,}",
}
for name, p in pats.items():
    rx = re.compile(p)
    c = collections.Counter()
    for l in added:
        for m in rx.findall(l):
            if name == "ipv4_non_loopback" and (m.startswith("127.") or m == "0.0.0.0"):
                continue
            c[m] += 1
    print("=== %s: %d distinct, %d total" % (name, len(c), sum(c.values())))
    for k, v in c.most_common(25):
        print("  %5d  %s" % (v, k[:150]))
