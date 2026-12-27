"""Handle a second launch in the WSL user session. The optional local URI travels on a separate socket."""
import fcntl
import os
from pathlib import Path
import socket
import stat
import sys
import time

SHOWN = 20
BUSY = 21


def show(directory, link=None):
    try:
        meta = directory.lstat()
        if (not stat.S_ISDIR(meta.st_mode) or meta.st_uid != os.getuid()
                or meta.st_mode & 0o077 or directory.resolve() != directory):
            return False
        path = directory / ('link.sock' if link else 'open.sock')
        sock = path.lstat()
        if not stat.S_ISSOCK(sock.st_mode) or sock.st_uid != os.getuid():
            return False
        with socket.socket(socket.AF_UNIX) as client:
            client.settimeout(.5)
            client.connect(str(path))
            if link:
                client.sendall(link.encode('ascii'))
                client.shutdown(socket.SHUT_WR)
            return client.recv(5, socket.MSG_WAITALL) == b'shown'
    except OSError:
        return False


def acquire(fd, root, mode, timeout=15, link=None):
    """A successful flock on an inherited open file description stays with setup.sh."""
    if mode not in ('start', 'preview'):
        return BUSY
    profile = 'team' if mode == 'start' and (root / 'team/.hive-ready').is_file() else 'preview'
    until = time.monotonic() + timeout
    while True:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return 0
        except BlockingIOError:
            pass
        state = os.pread(fd, 40, 0).strip()
        if state == ('desktop ' + profile).encode():
            if link:
                directory = root / ('.hive-spaces-' + profile)
                # A startup race can be retried only before any bytes are sent.
                if (directory / 'link.sock').exists():
                    return SHOWN if show(directory, link) else BUSY
            elif show(root / ('.hive-spaces-' + profile)):
                return SHOWN
        elif state not in (b'', b'starting'):
            return BUSY
        if time.monotonic() >= until:
            return BUSY
        time.sleep(.1)


if __name__ == '__main__':
    sys.exit(acquire(9, Path.cwd(), sys.argv[1], link=os.environ.get('HIVE_OPEN_LINK')))
