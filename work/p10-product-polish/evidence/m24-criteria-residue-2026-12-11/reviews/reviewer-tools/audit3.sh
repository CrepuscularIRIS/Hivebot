#!/usr/bin/env bash
cd /tmp/bot-wt/r37-review || exit 1
M=work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11
echo "=== m24 top-level and non-output files ==="; ls $M; ls $M/patches $M/probe
echo "=== bash -n on shell files added/changed by the PR ==="
for f in $(git diff --name-only --diff-filter=AM a16da02c 6a1b916f -- '*.sh'); do bash -n "$f" 2>/tmp/r37-review/bn.err; echo "rc=$? $f $(head -c 120 /tmp/r37-review/bn.err)"; done
echo "=== python ast parse on .py added/changed (no files written) ==="
for f in $(git diff --name-only --diff-filter=AM a16da02c 6a1b916f -- '*.py'); do python3 -c "import ast,sys; ast.parse(open(sys.argv[1],encoding='utf-8').read())" "$f" 2>/tmp/r37-review/py.err; echo "rc=$? $f $(head -c 120 /tmp/r37-review/py.err)"; done
echo "=== node --check on .mjs/.js added/changed ==="
for f in $(git diff --name-only --diff-filter=AM a16da02c 6a1b916f -- '*.mjs' '*.js'); do node --check "$f" 2>/tmp/r37-review/nd.err; echo "rc=$? $f $(head -c 160 /tmp/r37-review/nd.err)"; done
echo "=== facts cited: baseline 2.5s in gui-footprint-check; wait_gone 40s in walk ==="
git show a16da02c:work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh | grep -n "2\.5\|sleep" | head -8
grep -n "wait_gone\|40" work/p10-product-polish/evidence/m1-main-path-2026-12-09/scripts/main-path-walk.sh | head -12
echo "=== work/HANDOFF.md: last round mentions ==="
grep -n "第 3[5-7] 轮\|K-06[7-9]\|K-07\|PR #6[6-8]" work/HANDOFF.md | cut -c1-260 | head -12
git diff --stat a16da02c 6a1b916f -- work/HANDOFF.md | tail -1
echo "=== git status clean? [$(git status --porcelain | wc -l)] ==="
