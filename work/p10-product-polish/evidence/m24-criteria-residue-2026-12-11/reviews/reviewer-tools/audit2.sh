#!/usr/bin/env bash
cd /tmp/bot-wt/r37-review/work/p10-product-polish/evidence/m24-criteria-residue-2026-12-11 || exit 1
echo "=== SHA256SUMS format (first 3 lines) ==="; head -3 SHA256SUMS | cut -c1-160
echo "=== counts: files on disk vs entries ==="; find . -type f ! -name SHA256SUMS | wc -l; wc -l < SHA256SUMS
echo "=== on disk but not in SHA256SUMS (normalising ./ and leading spaces) ==="
comm -23 <(find . -type f ! -name SHA256SUMS | sed 's|^\./||' | sort) <(sed -E 's/^[0-9a-f]{64} [ *]?//; s|^\./||' SHA256SUMS | sort) > /tmp/r37-review/unlisted.txt
wc -l < /tmp/r37-review/unlisted.txt; head -12 /tmp/r37-review/unlisted.txt
echo "=== in SHA256SUMS but not on disk ==="
comm -13 <(find . -type f ! -name SHA256SUMS | sed 's|^\./||' | sort) <(sed -E 's/^[0-9a-f]{64} [ *]?//; s|^\./||' SHA256SUMS | sort) | head -5
echo "=== was SHA256SUMS changed by this PR? ==="; git diff --stat a16da02c 6a1b916f -- SHA256SUMS | tail -1
