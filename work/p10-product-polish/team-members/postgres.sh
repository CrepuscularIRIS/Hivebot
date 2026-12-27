#!/usr/bin/env bash
# Disposable Linux verification, with PostgreSQL 16 on PATH. No TCP database.
set -euo pipefail
umask 077
here=$(cd "$(dirname "$0")" && pwd)
root=$(realpath "${1:?disposable Rakazo checkout required}")
app=$(realpath "${2:?assembled Hivebot required}")
out=$(realpath -m "${3:?new screenshot directory required}")
test ! -e "$out"
test "$(git -C "$root" rev-parse HEAD)" = 13e476fff1d6a5627660706e071ef76047dcf999
git -C "$root" diff --quiet HEAD -- apps packages
test ! -e "$root/.env" && test ! -e "$root/packages/db/.env" || exit 1
kit="$app/resources/app/node_modules/ds-bot/src/host/upstream/page-kit"
for module in team-session.mjs team-organization.mjs team-vault.mjs team-audit.mjs; do
  cmp "$here/../../../integrations/rakazo/$module" "$app/resources/app/src/$module"
done
tmp=$(mktemp -d /tmp/hive-rooms.XXXXXXXX)
cleanup() {
  if [[ -e "$tmp/data/postmaster.pid" ]]; then
    pg_ctl -D "$tmp/data" -m fast -w stop || return 1
  fi
  rm -rf -- "$tmp"
}
trap cleanup EXIT
initdb -D "$tmp/data" --auth-local=trust --auth-host=reject -U fixture --no-locale -E UTF8 > "$tmp/setup.log"
pg_ctl -D "$tmp/data" -l "$tmp/db.log" -o "-h '' -k $tmp -p 55432" -w start
export PGHOST="$tmp" PGUSER=fixture PGPORT=55432 PGDATABASE=round13b
unset PGSERVICE PGSERVICEFILE PGHOSTADDR PGPASSWORD PGOPTIONS
createdb round13b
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
# Separate reference run. This requires the queue schema but never starts a worker.
if [[ ${4-} == --upstream-only ]]; then
  test ! -e /tmp/rakazo-organization-members-test
  printf '%s\n' 'export default {test:{testTimeout:30000}}' > "$tmp/reference.mjs"
  isolated=(env -i HOME="$tmp/home" PATH="$PATH" CI=true LANG=C.UTF-8 NO_COLOR=1
    VERIFY_DATABASE=true DATABASE_URL="postgresql://fixture@localhost:55432/round13b?host=$tmp")
  cd "$root"
  "${isolated[@]}" ./node_modules/.bin/tsx -e '
    import {migrateJobQueue} from "./packages/adapters/src/runs/wakeups/migrate-job-queue.ts"
    migrateJobQueue(process.env.DATABASE_URL).then(()=>console.log("Installed private Graphile schema"))
  '
  "${isolated[@]}" ./node_modules/.bin/vitest run --config "$tmp/reference.mjs" \
    apps/api/src/spaces/organization-members.postgres.test.ts apps/api/src/routes/organization-vault.test.ts
  exit 0
fi
browser=()
if [[ ${4-} == --chrome ]]; then
  chrome=$(command -v google-chrome)
  core=$(python3 -IB -c 'from pathlib import Path;import playwright;print(Path(playwright.__file__).parent/"driver/package/index.mjs")')
  test -f "$core"
  env -i HOME="$tmp/home" PATH="$PATH" "$chrome" --version
  python3 -IB -c 'from importlib.metadata import version;print("Playwright", version("playwright"))'
  browser=(HIVE_TEST_CHROME="$chrome" HIVE_TEST_CORE="$core")
fi
env -i HOME="$tmp/home" PATH="$PATH" CI=true LANG=C.UTF-8 "${browser[@]}" \
  DATABASE_URL="postgresql://fixture@localhost:55432/round13b?host=$tmp" \
  python3 -B "$here/bridge.py" "$root" "$kit" "$app" "$out"
