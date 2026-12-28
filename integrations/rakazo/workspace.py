"""Start an authenticated, disposable display and the normal DS window on different displays."""
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path
from zipfile import ZipFile

def register_window(desk, env=None):
    # The window manager sees a namespace-local _NET_WM_PID. CU needs the real PID outside the bubblewrap PID namespace.
    # Cold GTK/font initialization may take longer than a warm start.
    # Bound elapsed time even if the X server itself is slow to respond.
    deadline = time.monotonic() + 15
    reason = 'window did not appear'
    while time.monotonic() < deadline:
        code = desk.poll()
        if code is not None:
            raise RuntimeError(f'Hive Desk exited before registration (code {code}). Check bubblewrap, GTK 3 and Xvfb.')
        try:
            query = subprocess.run(['xdotool','search','--onlyvisible','--name','^Hive Desk$'],
                                   stdout=subprocess.PIPE,text=True,timeout=min(2, max(.01, deadline - time.monotonic())),env=env)
            if query.returncode==0 and query.stdout.strip().isdigit():
                reason = 'window owner could not be verified'
                pid = desk.pid
                for _ in range(3):
                    process = Path('/proc')/str(pid)
                    if b'/app/notebook.py' in (process/'cmdline').read_bytes().split(b'\0') and (process/'exe').resolve()==Path('/usr/bin/python3').resolve():
                        subprocess.run(['xprop','-id',query.stdout.strip(),'-f','_NET_WM_PID','32c',
                                        '-set','_NET_WM_PID',str(pid)],check=True,timeout=min(2, max(.01, deadline - time.monotonic())),env=env)
                        return
                    children = (process/f'task/{pid}/children').read_text().split()
                    if not children:break
                    pid = int(children[0])
        except subprocess.TimeoutExpired:
            reason = 'display did not respond'
        except FileNotFoundError as exc:
            # A namespace child may exit between reading /proc and its argv.
            if not str(exc.filename).startswith('/proc/'):
                raise
            reason = 'window owner changed'
        time.sleep(.1)
    raise RuntimeError(f'Hive Desk not ready within 15 seconds ({reason}). Check Xvfb, GTK 3 and fonts.')

def start_desk(app, root, display, env, style):
    sock = '/tmp/.X11-unix/X'+display[1:]
    args = ['bwrap','--die-with-parent','--unshare-all','--new-session','--clearenv',
            '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
            '--symlink','usr/lib64','/lib64','--proc','/proc','--dev','/dev','--tmpfs','/tmp',
            '--dir','/home/desk','--ro-bind','/etc/fonts','/etc/fonts',
            '--ro-bind',sock,sock,'--ro-bind',env['XAUTHORITY'],'/auth',
            '--ro-bind',str(style),'/app/appearance',
            '--ro-bind',str(Path(__file__).with_name('notebook.py')),'/app/notebook.py',
            '--bind',str(root),'/work','--chdir','/work','--setenv','DISPLAY',display,
            '--setenv','XAUTHORITY','/auth','--setenv','HOME','/home/desk',
            '--setenv','PATH','/usr/bin:/bin','--setenv','LANG','C.UTF-8','--setenv','GTK_IM_MODULE','simple']
    extras = app/'hive-deps'
    if extras.is_dir():
        args.extend(['--ro-bind',str(extras),'/optional','--setenv','LD_LIBRARY_PATH','/optional/lib/x86_64-linux-gnu'])
    args += ['/usr/bin/python3','-I','/app/notebook.py']
    return subprocess.Popen(args)

def launch():
    env = os.environ
    base = Path(env['HIVE_LOCAL_ROOT']).resolve()
    app = Path(env['HIVE_LAUNCH_APP']).resolve()
    source = Path(env['HIVE_LAUNCH_SOURCE'])
    display = env['DISPLAY']
    if not re.fullmatch(r':\d+', display) or display == env['HIVE_OUTER_DISPLAY'].split('.')[0]:
        raise RuntimeError('An independent Xvfb display is required')
    root = base/'workspace'/'Hive Desk'
    root.mkdir(exist_ok=True)
    if root.resolve() != root:
        raise RuntimeError('Unsafe desktop path')
    with ZipFile(source/'downloads/hivebot-sand.zip') as archive:
        for name in ('hivebot-sand/manifest.json','hivebot-motion/manifest.json','hivebot-motion/motion.mjs'):
            target = base/'.ds-bot/ui-plugins'/name
            target.parent.mkdir(exist_ok=True)
            if not target.exists():
                with target.open('xb') as f:
                    f.write(archive.read(name))
    # A read-only, per-display theme signal. Never copy user settings into the sandbox.
    style = Path(env['XAUTHORITY']).with_name('appearance')
    style.touch(mode=0o600,exist_ok=False)
    desk = start_desk(app, root, display, env, style)
    child = None
    def terminate(*_):
        if child and child.poll() is None:
            child.terminate()
        raise SystemExit(0)
    signal.signal(signal.SIGTERM,terminate)
    try:
        register_window(desk)
        outer = {k:env[k] for k in ('LANG','LC_ALL','XDG_RUNTIME_DIR','XDG_SESSION_TYPE','WAYLAND_DISPLAY',
                 'DBUS_SESSION_BUS_ADDRESS','XDG_CURRENT_DESKTOP','CHROME_DEVEL_SANDBOX') if k in env}
        outer.update(HOME=str(base), PATH='/usr/bin:/bin', TMPDIR=str(base/'tmp'),
                     DISPLAY=env['HIVE_OUTER_DISPLAY'], XAUTHORITY=env['HIVE_OUTER_AUTH'],
                     DS_BOT_HOME=str(base/'.ds-bot'), DS_BOT_WORKSPACE=str(base/'workspace'),
                     DS_BOT_SHELL_DATA=str(base/'shell'), DS_BOT_TELEMETRY_DISABLED='1',
                     DSH_TELEMETRY_DISABLED='1', HIVE_CU_DISPLAY=display, HIVE_CU_AUTH=env['XAUTHORITY'])
        if Path('/opt/google/chrome/chrome-sandbox').is_file():
            outer['CHROME_DEVEL_SANDBOX']='/opt/google/chrome/chrome-sandbox'
        child = subprocess.Popen([app/'dsbot'],cwd=base,env=outer)
        while child.poll() is None:
            if desk.poll() is not None:
                child.terminate()
                raise RuntimeError('The desktop stopped. Relaunch Hivebot Local to recover.')
            time.sleep(.4)
        return child.returncode
    finally:
        style.unlink(missing_ok=True)
        if desk.poll() is None:
            desk.terminate()
            desk.wait(timeout=4)

if __name__=='__main__':
    sys.exit(launch())
