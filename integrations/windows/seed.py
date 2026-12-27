"""Initialize a new, stable HOME. DS Bot stores absolute workspace paths."""
import json
import os
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.path.insert(0, str(here.parent/'rakazo/wish'))
from profile import configure, install_ui
from prepare import publish

os.umask(0o077)
app = Path(sys.argv[1]).resolve(strict=True)
home = Path(sys.argv[2]).resolve()
home.mkdir()
data = home/'.ds-bot'
shell = home/'.config/DS Bot'
shell.mkdir(parents=True)
publish(shell/'locations.json', json.dumps(dict(dataDir=str(data),workspace=str(home/'DS Bot'))))
(home/'DS Bot').mkdir()
install_ui(data,app)
if sys.argv[3:] == ['preview']:
    (home/'.hive-ready').touch()
    sys.exit(0)
profile = data/'profiles/ds-bot'
profile.mkdir(parents=True)
publish(profile/'cordis.patch.yml', (here/'wish/examples/cordis.patch.example.yml').read_text())
from keys import collect
if not sys.stdin.isatty():
    raise SystemExit("Enter credentials in an interactive terminal.")
collect(data)
configure(data)
env = dict(HOME=str(home), LANG='C.UTF-8', PATH='/usr/bin:/bin', DSBOT_APP=str(app),
           HIVE_PROVISION='1', DS_BOT_APP='1', DS_BOT_APP_VERSION='0.4.15', DS_BOT_APP_USER_DATA=str(shell),
           DS_BOT_UI_DIR=str(app/'resources/app/ui/dist'))
subprocess.run([app/'resources/primary-runtime/dependencies/node/bin/node',here/'team.mjs'],
               cwd=home,env=env,check=True,timeout=120)
(home/'.hive-ready').touch()
