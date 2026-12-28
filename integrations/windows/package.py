"""Bundle tracked integration sources only. Run from the repository root."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import subprocess
import sys

win = 'integrations/windows/'
kit = Path('downloads/Hivebot-Windows-Local.zip')
actions = {'Install-Hivebot':'install','Start-Hivebot':'start','Preview':'preview','Open-Link':'link',
           'Change-Keys':'keys','Doctor':'doctor','Update':'update','Rollback':'rollback'}

def inputs():
    tracked = subprocess.check_output(['git','ls-files','-z','--','integrations/rakazo',
        win+'wish', win+'setup.sh',win+'wake.py',win+'run.sh',win+'build.sh', win+'keys.py',win+'seed.py',win+'team.mjs',win+'navigation.py',
        win+'window.ps1','Window-Hivebot.cmd',win+'START-HERE.txt','LICENSE','downloads/hivebot-sand.zip']).decode().split('\0')
    files = {}
    for path in sorted(filter(None,tracked)):
        if '/demo/' in path or path.endswith(('.test.mjs','_test.py')):
            continue
        p = Path(path)
        if p.is_symlink() or (path not in (win+'window.ps1','Window-Hivebot.cmd') and p.suffix not in ('','.txt','.py','.sh','.yml','.mjs','.js','.jsx','.html','.css','.json','.zip')):
            raise ValueError(path)
        name = p.name if p.name=='START-HERE.txt' else path
        raw = p.read_bytes()
        files[name] = raw if path.endswith('.zip') else raw.replace(b'\r\n',b'\n')
        if name == 'Window-Hivebot.cmd':
            files[name] = files[name].replace(b'\n', b'\r\n')
    template = Path(win+'launcher.cmd.in').read_text()
    for name,action in actions.items():
        files[name+'.cmd'] = template.replace('@ACTION@',action).replace('\n','\r\n').encode('ascii')
    # A change detector for builds with the same navigation and runtime versions.
    # Hash normalized kit inputs rather than the checkout's CRLFs or commit ID.
    digest = sha256()
    for name, data in sorted(files.items()):
        if name == 'START-HERE.txt':
            continue
        digest.update(name.encode('utf-8') + b'\0' + sha256(data).digest())
    files[win+'SOURCE.sha256'] = (digest.hexdigest()+'\n').encode('ascii')
    return files

if __name__=='__main__':
    files = inputs()
    if '--check' not in sys.argv:
        with ZipFile(kit,'w') as z:
            for name,raw in files.items():
                z.writestr(ZipInfo(name),raw,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(kit) as z:
        if sorted(z.namelist())!=sorted(files) or any(z.read(k)!=v for k,v in files.items()):
            raise SystemExit('Run python integrations/windows/package.py after staging the sources.')
    print('PASS',len(files),'kit entries match tracked inputs')
