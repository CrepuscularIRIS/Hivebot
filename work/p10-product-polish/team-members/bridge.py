"""Run on a disposable, migrated Rakazo checkout with a private test-only database."""
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit
import os
import subprocess
import sys

here = Path(__file__).resolve().parent
root, kit = (Path(arg).resolve() for arg in sys.argv[1:3])
rev = '13e476fff1d6a5627660706e071ef76047dcf999'
db = urlsplit(os.environ['DATABASE_URL'])
sock = Path(parse_qs(db.query)['host'][0])
if not (sock.is_absolute() and sock.stat().st_mode & 0o077 == 0 and
        db.username == 'fixture' and db.hostname == 'localhost' and db.path == '/round13b'
        and not db.password and db.port == 55432 and (sock/'.s.PGSQL.55432').is_socket()):
    raise SystemExit('Requires a disposable fixture database on a private local socket')
if subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()!=rev:
    raise SystemExit('Unexpected test checkout')
fixture = root/'apps/api/src/spaces/space-members.postgres.test.ts'
probe = fixture.with_name('hive-roundtrip.postgres.test.ts')
point = '  afterAll(async () => {'
src = fixture.read_text().replace('        webOrigin,', '        invitationRecipientKey: randomUUID(),\n        webOrigin,')
vault = here.parent/'organization-vault'
src = src.replace('import { FakeSandboxProvider,', 'import { EncryptedSecretStore, FakeSandboxProvider,')
src = src.replace('  beforeAll(async () => {',(vault/'fixture.ts').read_text()+'\n  beforeAll(async () => {')
src = src.replace('      sandbox: new FakeSandboxProvider(),',
                  '      organizationLoginBrowser: { launch:vaultLaunch, encryption:vaultEncryption },\n      sandbox: new FakeSandboxProvider(),')
src = src.replace('billing: { syncSeats },','billing: { syncSeats, cancelOrganizationSubscriptions: vi.fn(async()=>{}) },')
assert src.count(point) == 1 and src.count('organizationLoginBrowser:') == 1
with TemporaryDirectory(dir=root) as tmp:
    module = Path(tmp)/'team-session.mjs'
    module.write_text((here.parents[2]/'integrations/rakazo/team-session.mjs').read_text().replace(
        '../node_modules/ds-bot/src/host/upstream/page-kit/team-kit.mjs',(kit/'team-kit.mjs').as_uri()))
    module.with_name("team-organization.mjs").write_bytes((here.parents[2]/"integrations/rakazo/team-organization.mjs").read_bytes())
    module.with_name('team-vault.mjs').write_bytes((here.parents[2]/'integrations/rakazo/team-vault.mjs').read_bytes())
    module.with_name('team-audit.mjs').write_bytes((here.parents[2]/'integrations/rakazo/team-audit.mjs').read_bytes())
    config = Path(tmp)/'config.mjs'
    config.write_text('export default {test:{testTimeout:30000}}')
    extra=(here/'bridge.ts').read_text()+'\n'+(here.parent/'organization/bridge.ts').read_text()
    extra+='\n'+(vault/'bridge.ts').read_text()
    env=dict(os.environ,VERIFY_DATABASE='true',HIVE_MODULE=str(module),NO_COLOR='1')
    if len(sys.argv)==5:
        app,output=map(lambda arg: str(Path(arg).resolve()),sys.argv[3:])
        env.update(HIVE_APP=app,HIVE_OUT=output,HIVE_TMP=tmp,HIVE_CASE=str(here))
        extra+='\n'+(here/'live.ts').read_text()
        src=src.replace('  let handler:', '  let desktopEnv: RouterDeps["env"];\n  let handler:').replace(
            '    handler = new RPCHandler(', '    desktopEnv = deps.env;\n    handler = new RPCHandler(')
    with probe.open('x') as out:
        out.write(src.replace(point,extra+'\n'+point))
    try:
        subprocess.run(['./node_modules/.bin/vitest','run','--config',str(config),str(probe.relative_to(root))],
                       cwd=root,check=True,env=env)
    finally:
        probe.unlink()
