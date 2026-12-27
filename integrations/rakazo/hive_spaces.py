"""Private Local spaces. One foreground DS Bot, isolated profiles and a fresh X server per switch."""
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import stat
import time
import subprocess
import sys
import tempfile
import unicodedata
from zipfile import ZipFile

APP = Path(__file__).resolve().parents[3]
DEFAULT = 'main'


class Refused(Exception):
    pass


def real_dir(path):
    if not path.is_dir() or path.resolve() != path or path.stat().st_uid != os.getuid():
        raise Refused('unsafe')
    return path


def private_file(path):
    if path.is_symlink() or not path.is_file() or path.resolve() != path or path.stat().st_uid != os.getuid():
        raise Refused('unsafe')
    return path


def title(value):
    if not isinstance(value, str):
        raise Refused('name')
    value = unicodedata.normalize('NFC',value.strip())
    if not 1 <= len(value) <= 42 or any(unicodedata.category(c) in ('Cc','Cf','Cs') for c in value):
        raise Refused('name')
    return value


@contextmanager
def lock(path, *, exclusive=False):
    with os.fdopen(os.open(path,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600),'r+') as handle:
        try:
            fcntl.flock(handle,fcntl.LOCK_EX | (fcntl.LOCK_NB if exclusive else 0))
        except BlockingIOError:
            raise Refused('running') from None
        yield


class Spaces:
    def __init__(self, main):
        self.main = real_dir(main)
        if main.name not in ('preview','team'):
            raise Refused('unsafe')
        private_file(main/'.hive-ready')
        self.root = main.parent/('.hive-spaces-'+main.name)
        self.root.mkdir(mode=0o700,exist_ok=True)
        real_dir(self.root)
        self.index = self.root/'spaces.json'

    def load(self):
        if not self.index.exists() and not self.index.is_symlink():
            return {'active':DEFAULT,'rows':[{'id':DEFAULT,'name':'Hivebot','archived':False}]}
        state = json.loads(private_file(self.index).read_text())
        ids = set()
        for row in state['rows']:
            key = row['id']
            if key in ids or not re.fullmatch(r'main|[0-9a-f]{16}',key):
                raise Refused('unsafe')
            if type(row['archived']) is not bool or title(row['name']) != row['name']:
                raise Refused('unsafe')
            if row['archived'] and key in (DEFAULT,state['active']):
                raise Refused('unsafe')
            ids.add(key)
        if DEFAULT not in ids or state['active'] not in ids:
            raise Refused('unsafe')
        return state

    def save(self,state):
        temp = self.root/('.state-'+secrets.token_hex(8))
        try:
            with temp.open('x') as f:
                json.dump(state,f,ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(temp,self.index)
        finally:
            temp.unlink(missing_ok=True)

    def home(self,key):
        if not re.fullmatch(r'main|[0-9a-f]{16}',key):
            raise Refused('missing')
        home = real_dir(self.main if key == DEFAULT else self.root/key)
        private_file(home/'.hive-ready')
        real_dir(home/'.ds-bot')
        private_file(home/'.config/DS Bot/locations.json')
        return home

    def create(self,key):
        home = self.root/key
        home.mkdir(mode=0o700)
        try:
            self.populate(home)
        except Exception:
            shutil.rmtree(home)
            raise

    def populate(self,home):
        data = home/'.ds-bot'
        folder = home/'DS Bot'
        shell = home/'.config/DS Bot'
        folder.mkdir()
        shell.mkdir(parents=True)
        data.mkdir()
        (shell/'locations.json').write_text(json.dumps({'workspace':str(folder),'dataDir':str(data)}))
        # Only the shipped UI assets. No access tokens, bot grants, project joins, or account state.
        with ZipFile(APP/'hivebot/downloads/hivebot-sand.zip') as archive:
            for entry in ('hivebot-sand/manifest.json','hivebot-motion/manifest.json','hivebot-motion/motion.mjs'):
                dest = data/'ui-plugins'/entry
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(archive.read(entry))
        (home/'.hive-ready').touch(mode=0o600)

    def command(self,req,*,internal=False,caller=None):
        with lock(self.root/'.registry'):
            state = self.load()
            op = req.get('op')
            rows = state['rows']
            key = req.get('id')
            row = next((r for r in rows if r['id']==key), None)
            if op == 'list':
                return state
            if caller is not None and state['active'] != caller:
                raise Refused('unavailable')
            if op != 'create' and not row:
                raise Refused('missing')
            if op in ('activate','check'):
                if row['archived']:
                    raise Refused('missing')
                self.home(key)
                if op == 'check':
                    return state
                if not internal:
                    raise Refused('unknown')
                state['active'] = key
            elif op in ('create','rename'):
                name = title(req.get('name'))
                if any(x['name'].casefold()==name.casefold() and (op=='create' or x!=row) for x in rows):
                    raise Refused('duplicate')
                if op == 'create':
                    key = secrets.token_hex(8)
                    self.create(key)
                    rows.append({'id':key,'name':name,'archived':False})
                else:
                    row['name'] = name
            elif op in ('archive','restore'):
                if key in (DEFAULT,state['active']) or row['name'] != req.get('name'):
                    raise Refused('protected')
                row['archived'] = op=='archive'
            else:
                raise Refused('unknown')
            self.save(state)
            return state


def deliver(registry,link):
    directory=registry.root
    if directory.stat().st_mode & 0o077:
        raise Refused('private directory required')
    address=directory/'link.sock'
    until=time.monotonic()+12
    while True:
        try:
            meta=address.lstat()
            if not stat.S_ISSOCK(meta.st_mode) or meta.st_uid!=os.getuid():
                raise Refused('unsafe link endpoint')
            with socket.socket(socket.AF_UNIX) as client:
                client.settimeout(2)
                client.connect(str(address))
                client.sendall(link.encode('ascii'))
                client.shutdown(socket.SHUT_WR)
                if client.recv(5,socket.MSG_WAITALL)!=b'shown':
                    raise Refused('finish the pending link first')
                return 0
        except (FileNotFoundError,ConnectionRefusedError):
            if time.monotonic()>=until:
                raise Refused('window not ready') from None
            time.sleep(.12)
        except OSError:
            raise Refused('link delivery unconfirmed') from None


def run(registry,args,link=None):
    with lock(registry.root/'.desktop',exclusive=True):
        previous = key = registry.command({'op':'list'})['active']
        while True:
            try:
                home = registry.home(key)
            except Refused:
                if key == DEFAULT:
                    raise
                print('Space unavailable. Returning to the original profile.',file=sys.stderr)
                home = registry.home(DEFAULT)
                key = DEFAULT
            with tempfile.TemporaryDirectory(prefix='hive-switch-') as scratch:
                if link:
                    with (Path(scratch)/'incoming').open('x') as incoming:
                        incoming.write(link)
                    link=None
                env = dict(os.environ,HOME=str(home),DS_BOT_SHELL_DATA=str(home/'.config/DS Bot'),
                           HIVE_SPACE_BASE=str(registry.main),HIVE_SPACE_ID=key,HIVE_SPACE_SESSION=scratch)
                command = ['/usr/bin/xvfb-run','-a','-s','-screen 0 960x600x24 -nolisten tcp -noreset',
                           '/usr/bin/python3','-I','-B',APP/'launch/live.py',*args]
                with subprocess.Popen(command,cwd=home,env=env) as child:
                    ready = Path(scratch)/'ready'
                    while child.poll() is None and not ready.is_file():
                        try:
                            child.wait(timeout=.25)
                        except subprocess.TimeoutExpired:
                            pass
                    if ready.is_file() and key!=previous:
                        registry.command({'op':'activate','id':key},internal=True)
                        previous = key
                    result = child.wait()
                target = Path(scratch)/'next'
                if result or not ready.is_file() or not target.is_file():
                    return result
                key = private_file(target).read_text()
                registry.command({'op':'check','id':key})
                pending=Path(scratch)/'continue-link'
                if pending.exists():
                    link=private_file(pending).read_text()


if __name__=='__main__':
    os.umask(0o077)
    if sys.argv[1:]==['keys']:
        if Spaces(Path.home()).command({'op':'list'})['active'] != DEFAULT:
            sys.exit('Change-Keys only updates the original team. Switch back to it and close Hivebot first.')
        sys.exit(0)
    if sys.argv[1:2]==['run']:
        try:
            registry=Spaces(Path.home())
            args=sys.argv[2:]
            link=None
            if args[:1]==['--open-link'] or args[:2]==['--remote-debugging-port=0','--open-link']:
                if len(args)!=(3 if args[0]=='--remote-debugging-port=0' else 2) or not re.fullmatch(r'hivebot://(team|preview)/[!-~]{1,360}',args[-1]):
                    raise Refused('invalid local link')
                link=args[-1]
                args=args[:-2]
            try:
                sys.exit(run(registry,args,link))
            except Refused as error:
                if link and str(error)=='running':
                    sys.exit(deliver(registry,link))
                raise
        except Refused as error:
            sys.exit('Cannot start local space: '+str(error))
    try:
        registry = Spaces(Path(os.environ['HIVE_SPACE_BASE']))
        if registry.home(os.environ['HIVE_SPACE_ID'])!=Path.home():
            raise Refused('unsafe')
        print(json.dumps(registry.command(json.load(sys.stdin),caller=os.environ['HIVE_SPACE_ID'])))
    except Refused as error:
        print(json.dumps({'error':str(error)}))
    except (ValueError,TypeError,OSError,KeyError):
        print(json.dumps({'error':'storage'}))
