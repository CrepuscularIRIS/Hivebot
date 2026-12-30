"""Bootstrap an offline local seat. Used directly on Linux and inside Ubuntu on WSL2."""
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

def run():
    os.umask(0o077)
    request = json.loads(sys.stdin.buffer.readline(256000))
    if not os.getuid() or not all(re.fullmatch('[a-f0-9]{64}',request[key]) for key in ('instance','scope','member')):
        raise ValueError('user')
    if request.get('wsl') is True:
        kernel = os.uname().release.lower()
        if 'wsl2' not in kernel and 'microsoft-standard' not in kernel:
            raise ValueError('WSL2 required')
        home = Path.home()
        if home.parent != Path('/home') or home.resolve()!=home:
            raise ValueError('home')
    if request.get('probe') is True:
        with tempfile.TemporaryDirectory(dir='/tmp',prefix='hive-probe-') as test:
            return guest(request,Path(test))
    # A WSL mount or a redirected home could expose the workstation to a seat.
    home = Path.home()
    if home.resolve()!=home or home.parent!=Path('/home') and not (home.parent==Path('/tmp') and home.name.startswith('Hive Native ')):
        raise ValueError('home')
    return guest(request,home)


def guest(request,home):
    root = home/'.hivebot-desks'/request['instance']/request['scope']
    member = root/request['member']
    for path in (root.parent.parent, root.parent, root, member, member/'home', root/'files'):
        path.mkdir(mode=0o700,exist_ok=True)
        if path.resolve()!=path or path.stat().st_uid!=os.getuid() or path.stat().st_mode & 0o077:
            raise ValueError('storage')
    with (member/'seat.lock').open('a') as lock, tempfile.TemporaryDirectory(dir='/tmp') as folder:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        src=Path(folder)
        for name in ['guest.py','screen.py']:
            (src/name).write_text(request[name],encoding='utf8')
        (src/'passwd').write_text(f'desk:x:{os.getuid()}:{os.getgid()}:Desktop:/home/desk:/bin/bash\n')
        (src/'group').write_text(f'desk:x:{os.getgid()}:\n')
        # Deliberately omit /mnt, host /tmp, /sys, /run, Xauthority, interop,
        # home directories and login buses. Each seat gets a private X server.
        args=['/usr/bin/bwrap','--die-with-parent','--unshare-all','--new-session',
              '--cap-drop','ALL','--clearenv','--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/tmp/.X11-unix',
              '--tmpfs','/run','--tmpfs','/dev/shm','--dir','/var','--dir','/etc',
              '--ro-bind',folder,'/desk','--ro-bind',folder+'/passwd','/etc/passwd',
              '--ro-bind',folder+'/group','/etc/group','--ro-bind','/etc/alternatives','/etc/alternatives','--ro-bind','/etc/fonts','/etc/fonts',
              '--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--symlink','usr/bin','/bin',
              '--bind',str(member/'home'),'/home/desk','--bind',str(root/'files'),'/work','--chdir','/work']
        for part in ('/usr/bin','/usr/lib','/usr/lib64','/usr/libexec','/usr/share'):
            if Path(part).is_dir():args.extend(['--ro-bind',part,part])
        for key,value in dict(HOME='/home/desk',USER='desk',LOGNAME='desk',LANG='C.UTF-8',
                              PATH='/usr/bin:/bin',GSETTINGS_BACKEND='memory',NO_AT_BRIDGE='1',
                              GDK_BACKEND='x11',LIBGL_ALWAYS_SOFTWARE='1',__EGL_VENDOR_LIBRARY_FILENAMES='/usr/share/glvnd/egl_vendor.d/50_mesa.json').items():
            args.extend(['--setenv',key,value])
        args+=['/usr/bin/xvfb-run','-n','88','-s','-screen 0 960x600x24 -nolisten tcp -noreset -extension GLX',
               '/bin/sh','-c',"exec /usr/bin/dbus-run-session -- /bin/sh -c 'exec /usr/bin/python3 -IBu /desk/guest.py >&3 3>&-' 3>&1 >/dev/null 2>/dev/null"]
        # No inherited parent variables, even in the supervisor. Socket and
        # clipboard lifetime ends when this pipe closes.
        code=subprocess.call(args,env={'PATH':'/usr/bin:/bin'},cwd='/')
        if request.get('probe') is True:
            # A newly created test folder only. Never read a user's notes.
            with os.fdopen(os.open(root/'files/notes.txt',os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as saved:
                if saved.read(100)!=(request['member'][:6]*2).encode('ascii'):
                    return 1
        return code

if __name__=='__main__':
    sys.exit(run())
