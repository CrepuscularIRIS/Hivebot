#!/usr/bin/env bash
# Disposable Linux verification, with PostgreSQL 16 on PATH. No TCP database.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
app=$(realpath "${2:?assembled Hivebot required}")
out=$(realpath -m "${3:?new screenshot directory required}")
test ! -e "$out"
cmp "$here/../../../integrations/rakazo/team-session.mjs" "$app/resources/app/src/team-session.mjs"
cmp "$here/../../../integrations/rakazo/team-referral.mjs" "$app/resources/app/src/team-referral.mjs"
root=$(realpath "${1:?disposable Rakazo checkout required}")
test "$(git -C "$root" rev-parse HEAD)" = 13e476fff1d6a5627660706e071ef76047dcf999
git -C "$root" diff --quiet HEAD -- apps packages
test ! -e "$root/.env" && test ! -e "$root/apps/api/.env" && test ! -e "$root/packages/db/.env" || exit 1
tmp=$(mktemp -d /tmp/hive-referral.XXXXXXXX)
cleanup() {
  if [[ -e "$tmp/data/postmaster.pid" ]]; then
    pg_ctl -D "$tmp/data" -m fast -w stop || return 1
  fi
  rm -rf -- "$tmp"
}
trap cleanup EXIT
initdb -D "$tmp/data" --auth-local=trust --auth-host=reject -U fixture --no-locale -E UTF8 > "$tmp/setup.log"
pg_ctl -D "$tmp/data" -l "$tmp/db.log" -o "-h '' -k $tmp -p 55441" -w start
export PGHOST="$tmp" PGUSER=fixture PGPORT=55441 PGDATABASE=referral21
unset PGSERVICE PGSERVICEFILE PGHOSTADDR PGPASSWORD PGOPTIONS
createdb referral21
# Direct SQL replay. One migration explicitly revokes access to Prisma's bookkeeping table.
psql -X -q -v ON_ERROR_STOP=1 -c 'CREATE TABLE _prisma_migrations(id text primary key)'
count=0
export LC_ALL=C
for file in "$root"/packages/db/prisma/migrations/*/migration.sql; do
  flags=(-1)
  if grep -qiE '(concurrently|^BEGIN;)' "$file"; then flags=(); fi
  psql -X -v ON_ERROR_STOP=1 -q "${flags[@]}" -f "$file" >> "$tmp/setup.log" 2>&1 ||
    { tail -4 "$tmp/setup.log" >&2; exit 1; }
  ((count+=1))
done
echo "Replay: $count migrations; $(postgres --version); private Unix socket"
mkdir "$tmp/home"
cd "$root"
env -i HOME="$tmp/home" PATH="$PATH" LANG=C.UTF-8 CI=true NO_COLOR=1 VERIFY_DATABASE=1 \
  DATABASE_URL="postgresql://fixture@localhost:55441/referral21?host=$tmp" \
  ./node_modules/.bin/vitest run --reporter=verbose --config "$here/../template-share/vitest.mjs" \
    apps/api/src/billing/referrals.postgres.test.ts

mkdir "$out"
probe="$root/packages/testkit/src/product/hive-referral.postgres.test.ts"
(set -C; cat "$here/service.ts" > "$probe")
trap 'rm -f -- "$probe"; cleanup' EXIT
env -i HOME="$tmp/home" PATH="$PATH" LANG=C.UTF-8 CI=true NO_COLOR=1 VERIFY_DATABASE=1 \
  DATABASE_URL="postgresql://fixture@localhost:55441/referral21?host=$tmp" \
  HIVE_CASE="$here" HIVE_OUT="$out" HIVE_APP="$app" \
  ./node_modules/.bin/vitest run --config "$here/../template-share/vitest.mjs" "$probe"
