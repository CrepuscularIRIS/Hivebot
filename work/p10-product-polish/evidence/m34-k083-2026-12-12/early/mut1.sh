#!/usr/bin/env bash
set -uo pipefail
cd /tmp/bot-wt/r43
S=work/p10-product-polish/evidence/m2-ui-footprint-2026-12-08/scripts/gui-footprint-check.sh
O=/tmp/r43-run
python3 $O/mut1.py && ! cmp -s $O/gui-footprint-check.sh.orig $S && echo "变异 1 改进去了：$(diff $O/gui-footprint-check.sh.orig $S | grep '^>' | cut -c1-200 | head -n 1)"
env -u DSH_HOME -u DSH_PROFILE -u DSH_PROFILE_DIR python3 -B -m pytest -q -p no:cacheprovider scripts/tests/ui_footprint_goto_team_test.py 2>&1 | grep -E '^FAILED|passed|failed' | tee $O/mut-1.txt
cp $O/gui-footprint-check.sh.orig $S; cmp $O/gui-footprint-check.sh.orig $S && echo 还原了; git status --porcelain
