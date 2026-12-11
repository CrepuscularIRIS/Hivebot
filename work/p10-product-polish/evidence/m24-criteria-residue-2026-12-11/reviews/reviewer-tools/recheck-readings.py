import json, statistics
d = json.load(open("/tmp/bot-wt/r37-recheck/work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11/rerun4/soak/soak-out/soak.json"))
print({k: d[k] for k in d if k not in ("units_detail", "events", "plan")})
print("plan:", d.get("plan"))
us = d["units_detail"]
print("n:", len(us), "keys:", sorted(us[0].keys()))
normal = [u for u in us if not u.get("kind") or u.get("kind") == "normal"]
fm = sorted(u["fileMs"] for u in normal); tm = sorted(u["totalMs"] for u in normal)
print("normal:", len(normal), "fileMs min/max/median: %.3f %.3f %.3f" % (fm[0], fm[-1], statistics.median(fm)))
print("totalMs min/max/median: %.3f %.3f %.3f" % (tm[0], tm[-1], statistics.median(tm)))
n = len(normal); half = max(1, min(6, n // 2))
first = statistics.median(u["totalMs"] for u in normal[:half]); last = statistics.median(u["totalMs"] for u in normal[-half:])
print("first-half %.3f last-half %.3f (half=%d)" % (first, last, half))
for u in us:
    if u.get("kind"):
        print({k: u.get(k) for k in ("i", "kind", "busyMs", "fileMs", "idleMs", "ok", "paused", "autoResumed", "tailsAtEnd", "error", "errorCard", "leftoverPaused") if k in u})
print("tailsAtEnd all true:", all(u.get("tailsAtEnd") for u in us), " ok all:", all(u.get("ok") for u in us))
