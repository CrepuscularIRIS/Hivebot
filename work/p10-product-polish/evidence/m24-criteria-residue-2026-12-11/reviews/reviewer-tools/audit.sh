#!/usr/bin/env bash
cd /tmp/bot-wt/r37-review || exit 1
M=work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11
echo "=== stored KILLED lines WITHOUT 'failed' (r37 format) ==="
grep -h "^R[0-9]* | KILLED" $M/mutations/*.txt | grep -vc "failed"
grep -h "^R[0-9]* | KILLED" $M/mutations/*.txt | grep -v "failed" | cut -c1-230 | head -5
echo "=== stored KILLED lines with ' 0 passed' / error / timeout ==="
grep -h "^R[0-9]* | KILLED" $M/mutations/*.txt | grep -E " 0 passed|[Ee]rror|[Tt]imeout" | cut -c1-200 | head -8
echo "=== mine/reviewer-format KILLED lines without a test_ name ==="
grep -h -E "^[MNGTHWE][0-9]+ \| KILLED" $M/mutations/*.txt | grep -vc "test_"
echo "=== total KILLED lines stored / my replay ==="
grep -h -c "KILLED" $M/mutations/*.txt | paste -sd+ | bc
grep -h "KILLED" /tmp/r37-review/author-mut/mutate-*.txt | wc -l
echo "=== R15 in stored records ==="
grep -n "R15" $M/mutations/*.txt | cut -c1-240 | head -5
echo "=== mutate-r37b.py header ==="
sed -n '1,6p' $M/patches/mutate-r37b.py | cut -c1-300
echo "=== my replay reviewer file: lines without test_ ==="
grep -v "test_" /tmp/r37-review/author-mut/mutate-reviewer-r37.txt | cut -c1-200 | head -4
echo "=== SHA256SUMS verification ==="
for d in $M work/p10-product-polish/evidence/m1-main-path-2026-12-09 work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08 work/p10-product-polish/evidence/m3-soak-20-2026-12-08; do
  printf '%s: entries=%s ' "$(basename $d)" "$(wc -l < $d/SHA256SUMS)"
  ( cd $d && sha256sum --quiet -c SHA256SUMS > /tmp/r37-review/sha.err 2>&1; rc=$?; echo "rc=$rc bad_or_missing=$(wc -l < /tmp/r37-review/sha.err)" )
done
echo "=== files in m24 not listed in SHA256SUMS / listed but missing ==="
( cd $M && comm -23 <(find . -type f ! -name SHA256SUMS | sed 's|^./||' | sort) <(awk '{print $2}' SHA256SUMS | sed 's|^\*||' | sort) | head -8 )
echo "--- untracked/modified in worktree now: [$(git status --porcelain | wc -l)]"
