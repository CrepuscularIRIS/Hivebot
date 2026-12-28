"""Run the native app in the existing profile with a separate, confined Hive Desk."""
import json
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import sys
import time

app = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(app/'resources/app/src'))


def monitor(child):
    """Preserve stderr. Recognize only Chromium's fatal GPU diagnostic from the main PID.

    The Linux browser can abort before delivering its last child-process-gone event.
    Do not await EOF from long-lived descendants or accumulate logs in memory.
    """
    prefix = b'[' + str(child.pid).encode() + b':'
    fatal = False
    pending = b''
    with child.stderr, selectors.DefaultSelector() as ready:
        ready.register(child.stderr, selectors.EVENT_READ)
        drain = 16
        while True:
            finished = child.poll() is not None
            if finished:
                if not drain:
                    break
                drain -= 1
            if not ready.select(0 if finished else .25):
                if finished:
                    break
                continue
            block = os.read(child.stderr.fileno(),65536)
            if not block:
                break
            try:
                sys.stderr.buffer.write(block)
                sys.stderr.buffer.flush()
            except OSError:
                pass
            lines = (pending + block).split(b'\n')
            pending = lines.pop()[-1024:]
            for line in lines:
                if (line.startswith(prefix) and b':FATAL:content/browser/gpu/gpu_data_manager_impl_private.cc:' in line
                        and b"GPU process isn't usable." in line):
                    fatal = True
    code = child.wait()
    return code, fatal and code in (-signal.SIGTRAP, -signal.SIGABRT)


def launch():
    import workspace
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
        outer.pop('HIVE_GPU_RECOVERED',None)
        command = [app/'dsbot', *sys.argv[1:]]
        # Never replay a deep link, file or action during a retry.
        if not outer.get('HIVE_SPACE_SESSION') or any(
                a != '--remote-debugging-port=0' and not re.fullmatch(r'--lang=[a-zA-Z-]+',a) for a in sys.argv[1:]):
            child = subprocess.Popen(command, env=outer)
            return child.wait()
        child = subprocess.Popen(command, env=outer, stderr=subprocess.PIPE)
        code, fatal = monitor(child)
        if not fatal or desk.poll() is not None:
            return code
        print('Hivebot: GPU unavailable. Retrying once in software mode.',file=sys.stderr)
        time.sleep(1)
        child = subprocess.Popen(command,env=dict(outer,HIVE_GPU_RECOVERED='1'))
        return child.wait()
    finally:
        if desk.poll() is None:
            desk.terminate()
            desk.wait(timeout=5)
        style.unlink(missing_ok=True)

if __name__ == '__main__':
    sys.exit(launch())
