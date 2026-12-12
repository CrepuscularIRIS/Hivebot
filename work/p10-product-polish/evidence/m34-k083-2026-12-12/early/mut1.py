#!/usr/bin/env python3
import io
p = "/tmp/bot-wt/r43/work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh"
s = io.open(p, encoding="utf-8").read()
i = s.index('const all = [...document.querySelectorAll("button")].filter(') + len("const all = [...")
j = s.index("); const b = all", i) + 1
a = s[i:j]
assert a.count("e.getClientRects().length > 0 && ") == 1 and '"Team"' in a, a
io.open(p, "w", encoding="utf-8").write(s[:i] + a.replace("e.getClientRects().length > 0 && ", "", 1) + s[j:])
print("mutated:", a.replace("e.getClientRects().length > 0 && ", "", 1)[:90])
