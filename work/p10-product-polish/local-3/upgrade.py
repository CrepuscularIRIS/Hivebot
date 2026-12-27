"""Linux-only installer state-machine exercise. No sudo, WSLg, download or real profile."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

win = Path(__file__).resolve().parents[3]/'integrations/windows'
app = Path(sys.argv[1]).resolve(strict=True)
with tempfile.TemporaryDirectory() as folder:
    home = Path(folder)
    kit = home/'kit/integrations/windows'
    kit.mkdir(parents=True)
    root = home/'.local/share/hivebot-win'
    old = root/'releases/old'
    (old/'launch').mkdir(parents=True)
    (old/'launch/run.sh').touch(mode=0o700)
    (root/'current').symlink_to('releases/old')
    for profile in ['team','preview']:
        (root/profile).mkdir()
        (root/profile/'.hive-ready').touch()
        (root/profile/'marker').write_text(profile)
    shutil.copy(win/'navigation.py',kit)
    script = (win/'setup.sh').read_text()
    script = script.replace('/mnt/wslg','/tmp').replace('export PATH=', 'sudo(){ return 0; }\nexport PATH=')
    script = script.replace('/bin/bash "$root/current/launch/run.sh" "$mode"', 'echo "WOULD-LAUNCH $mode"')
    assert 'sudo(){ return 0; }' in script and 'WOULD-LAUNCH' in script
    (kit/'setup.sh').write_text(script)
    def run(mode,ok=True):
        env = dict(PATH='/usr/bin:/bin', HOME=folder, XAUTHORITY=os.environ['XAUTHORITY'], DISPLAY=os.environ['DISPLAY'])
        result = subprocess.run(['/bin/bash',kit/'setup.sh',mode],env=env,cwd=home,
                                stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if (result.returncode==0)!=ok:
            raise RuntimeError(result.stdout[-400:])
        for profile in ['team','preview']:
            assert (root/profile/'marker').read_text()==profile
        return result.stdout
    build = kit/'build.sh'
    build.write_text('exit 8\n')
    assert 'Build failed' in run('install',False)
    assert (root/'current').resolve()==old
    assert not (root/'previous').exists()
    print('PASS failed build preserves active release, team and preview')
    (home/'staged').symlink_to(app)
    build.write_text('ln -s "$HOME/staged" "$1/app"\n')
    assert 'Updating the desktop' in run('install')
    assert (root/'current').resolve()==app
    assert 'Hivebot Local 3' in run('doctor')
    build.write_text('exit 9\n')
    assert 'WOULD-LAUNCH' in run('install')
    assert 'Build failed' in run('update',False)
    assert (root/'current').resolve()==app
    assert (root/'previous').resolve()==old
    print('PASS retry, active bundle verification, reuse and failed update preserve rollback')
    run('rollback')
    assert (root/'current').resolve()==old
    run('rollback')
    assert (root/'current').resolve()==app
    print('PASS rollback and restore preserve both data markers (simulated WSL)')
