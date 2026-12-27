"""Run the native app in the existing profile with a separate, confined Hive Desk."""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys

app = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(app/'resources/app/src'))
import workspace

def launch():
    env = os.environ.copy()
    display = env['DISPLAY']
    if not re.fullmatch(r':\d+', display) or display == env['HIVE_OUTER_DISPLAY'].split('.')[0]:
        raise RuntimeError('Independent Hive Desk display required')
    auth = Path(env['XAUTHORITY'])
    if not re.fullmatch(r'/tmp/xvfb-run\.[\w-]+/Xauthority',str(auth)):
        raise RuntimeError('Private X authority required')
    shell = Path(env['DS_BOT_SHELL_DATA'])
    saved = json.loads((shell/'locations.json').read_text())
    if Path(saved['dataDir']).resolve() != Path.home()/'.ds-bot' or env.get('DS_BOT_HOME'):
        raise RuntimeError('Unexpected team directory')
    folder = Path(saved['workspace']).resolve(strict=True)
    root = folder / 'Hive Desk'
    if root.is_symlink():
        raise RuntimeError('Unexpected Hive Desk link')
    root.mkdir(mode=0o700,exist_ok=True)
    if root.resolve(strict=True) != root:
        raise RuntimeError('Unexpected Hive Desk path')
    shelf = shell / 'Hivebot'
    if shelf.is_symlink() or shelf.resolve() != shelf:
        raise RuntimeError('Unexpected Hive shelf path')
    shelf.mkdir(mode=0o700,exist_ok=True)
    style = auth.with_name('appearance')
    style.touch(mode=0o600,exist_ok=False)
    desk = workspace.start_desk(app, root, display, env, style)
    child = None
    def stop(*_):
        if child is not None and child.poll() is None:
            child.terminate()
        raise SystemExit(0)
    signal.signal(signal.SIGTERM, stop)
    try:
        workspace.register_window(desk)
        outer = env.copy()
        outer.update(DISPLAY=env['HIVE_OUTER_DISPLAY'], XAUTHORITY=env['HIVE_OUTER_AUTH'],
                     HIVE_CU_DISPLAY=display, HIVE_CU_AUTH=str(auth),
                     HIVE_DESK_ROOT=str(root), HIVE_SHELF_ROOT=str(shelf))
        for key in ('HIVE_OUTER_DISPLAY','HIVE_OUTER_AUTH','DSH_HOME','DS_BOT_WORKSPACE'):
            outer.pop(key,None)
        child = subprocess.Popen([app/'dsbot', *sys.argv[1:]], env=outer)
        return child.wait()
    finally:
        if desk.poll() is None:
            desk.terminate()
            desk.wait(timeout=5)
        style.unlink(missing_ok=True)

if __name__ == '__main__':
    sys.exit(launch())
