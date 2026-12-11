#!/usr/bin/env bash
mkdir -p /tmp/r37-review/author-mut3
cd /tmp/bot-wt/r37-recheck2 || exit 2
export HOME=/tmp/r37-review/home TMPDIR=/tmp/r37-review/tmp DBUS_SESSION_BUS_ADDRESS=unix:path=/tmp/r37-review/no-bus PYTHONDONTWRITEBYTECODE=1
python3 /tmp/r37-review/recheck2-mutate.py > /tmp/r37-review/mutations3.log 2>&1
echo "MINE rc=$? $(tail -n 1 /tmp/r37-review/mutations3.log)" >> /tmp/r37-review/mutations3.log
cp /tmp/r37-run/mutate-r37v.py /tmp/r37-review/mutate-r37v-copy.py
python3 /tmp/r37-review/mutate-r37v-copy.py /tmp/bot-wt/r37-recheck2 /tmp/r37-review/author-mut3/mut-r37v.txt > /tmp/r37-review/author-mut3/log.txt 2>&1
echo "LEAD rc=$?" >> /tmp/r37-review/author-mut3/log.txt
python3 -m pytest --collect-only -q -p no:cacheprovider scripts/tests > /tmp/r37-review/tests3/collect.txt 2>&1
echo "status lines after: $(git status --porcelain | wc -l)" > /tmp/r37-review/mutations3.done
echo ALLDONE2 >> /tmp/r37-review/mutations3.done
