"""Run extra tests in a disposable upstream checkout. No real site or database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit
import os
import re
import secrets
import subprocess
import sys

here = Path(__file__).resolve().parent
root, kit = (Path(arg).resolve(strict=True) for arg in sys.argv[1:3])
db = urlsplit(os.environ["DATABASE_URL"])
sock = Path(parse_qs(db.query)["host"][0])
if not (sock.is_absolute() and sock.stat().st_mode & 0o077 == 0 and db.username == "fixture"
        and db.hostname == "localhost" and re.fullmatch(r"/share17[a-z0-9]*", db.path) and not db.password
        and db.port == 55437 and (sock/".s.PGSQL.55437").is_socket()):
    raise SystemExit("Require private share17 database")
rev = "13e476fff1d6a5627660706e071ef76047dcf999"
if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip() != rev:
    raise SystemExit("Unexpected testkit version")
if any((root/name).exists() for name in [".env", "apps/api/.env", "packages/db/.env"]):
    raise SystemExit("Use a disposable checkout")
fixture = root/"packages/testkit/src/product/bot-templates.postgres.test.ts"
probe = fixture.with_name("hive-template.postgres.test.ts")
source = fixture.read_text()
point = '  it("creates the bot, its skill and a paused routine'
if source.count(point) != 1 or source.count('"test-password-123"') != 2:
    raise SystemExit("Unexpected fixture")
source = source.replace('"test-password-123"', 'process.env.HIVE_PASSWORD!')
with TemporaryDirectory(dir=root) as tmp:
    module = Path(tmp)/'team-session.mjs'
    src = here.parents[2]/'integrations/rakazo'
    module.write_text((src/module.name).read_text().replace(
        '../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs',(kit/'team-kit.mjs').as_uri()))
    module.with_name('team-templates.mjs').write_bytes((src/'team-templates.mjs').read_bytes())
    env = dict(os.environ, VERIFY_DATABASE='1', HIVE_MODULE=str(module), NO_COLOR='1', HIVE_PASSWORD=secrets.token_hex(24))
    extra = (here/'bridge.ts').read_text()
    if len(sys.argv) == 5:
        app, out = map(lambda s: Path(s).resolve(),sys.argv[3:])
        if out.exists():
            raise SystemExit('Require fresh output path')
        for name in ('team-session.mjs','team-templates.mjs'):
            if (src/name).read_bytes() != (app/'resources/app/src'/name).read_bytes():
                raise SystemExit('Rebuild desktop')
        env.update(HIVE_APP=str(app),HIVE_OUT=str(out),HIVE_TMP=tmp,HIVE_CASE=str(here))
        extra += '\n'+(here/'live.ts').read_text()
    with probe.open('x') as f:
        f.write(source.replace(point,extra+'\n'+point))
    try:
        subprocess.run(['./node_modules/.bin/vitest','run','-t','Hivebot','--config',str(here/'vitest.mjs'),
                        str(probe.relative_to(root))], cwd=root,check=True,env=env)
    finally:
        probe.unlink()
