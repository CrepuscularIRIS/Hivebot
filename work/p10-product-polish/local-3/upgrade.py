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
    (kit.parent/'rakazo').mkdir()
    shutil.copy(win.parent/'rakazo/runtime_check.py',kit.parent/'rakazo')
    identity=kit/'SOURCE.sha256'
    identity.write_text('a'*64+'\n')
    script = (win/'setup.sh').read_text()
    mock_apt = """
sudo(){
  if [[ "$*" == "apt-get install -y fluxbox" ]]; then
    touch "$HOME/fixture-wm"
    chmod 700 "$HOME/fixture-wm"
  fi
  return 0
}
"""
    script = script.replace('/mnt/wslg','/tmp').replace('export PATH=',mock_apt+'export PATH=')
    script = script.replace('/bin/bash "$root/current/launch/run.sh" "$mode"', 'echo "WOULD-LAUNCH $mode"')
    assert mock_apt in script and 'WOULD-LAUNCH' in script
    # Isolate the package check from the developer's installed window manager.
    script = script.replace('-x /usr/bin/fluxbox || -x current/hive-deps/bin/fluxbox','-x "$HOME/fixture-wm"')
    (kit/'setup.sh').write_text(script)
    def run(mode,ok=True,stdin=""):
        env = dict(PATH='/usr/bin:/bin', HOME=folder, XAUTHORITY=os.environ['XAUTHORITY'], DISPLAY=os.environ['DISPLAY'])
        result = subprocess.run(['/bin/bash',kit/'setup.sh',mode],env=env,cwd=home,
                                input=stdin,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if (result.returncode==0)!=ok:
            raise RuntimeError(result.stdout[-400:])
        for profile in ['team','preview']:
            assert (root/profile/'marker').read_text()==profile
        return result.stdout
    for mode in ("doctor","start","preview","keys"):
        result=run(mode,False)
        assert "Required DS-Bot 0.4.15 + DSH 0.3.0-rc.5" in result and "WOULD-LAUNCH" not in result
    print("PASS incompatible version rejected before start, preview and key entry")
    build = kit/'build.sh'
    build.write_text('mkdir -p "$1/app/launch"; touch "$1/app/launch/run.sh"; chmod 700 "$1/app/launch/run.sh"\n')
    assert "Required DS-Bot" in run("update",False)
    assert (root/'current').resolve()==old and not (root/'previous').exists()
    print("PASS invalid candidate rejected before activation")
    build.write_text('exit 8\n')
    assert 'Build failed' in run('install',False)
    assert (root/'current').resolve()==old
    assert not (root/'previous').exists()
    print('PASS failed build preserves active release, team and preview')
    # A valid manifest must not activate a release with a missing sandbox runtime.
    candidate = home/'candidate'
    candidate.mkdir()
    for item in app.iterdir():
        if item.name != 'resources':
            (candidate/item.name).symlink_to(item)
    (candidate/'resources').mkdir()
    for item in (app/'resources').iterdir():
        if item.name != 'primary-runtime':
            (candidate/'resources'/item.name).symlink_to(item)
    build.write_text('ln -s "$HOME/candidate" "$1/app"\n')
    assert 'Pstack Node missing' in run('install',False)
    assert (root/'current').resolve()==old and not (root/'previous').exists()
    print('PASS missing Pstack Node rejected before activation')
    (home/'staged').symlink_to(app)
    build.write_text('ln -s "$HOME/staged" "$1/app"\n')
    assert 'Updating the desktop' in run('install')
    assert (root/'current').resolve()==app
    assert 'without Fluxbox' in run('doctor',False)
    assert 'Repairing Hive Desk' in run('install')
    assert (root/'current').resolve()==app
    assert (root/'previous').resolve()==old
    report=run('doctor')
    assert 'Pstack sandbox: Node v24.24.0' in report
    print('PASS Doctor ran Node v24.24.0 in the isolated namespace')
    assert 'Hivebot Local 4' in report and 'Fluxbox found' in report
    for profile,mode in [('team','start'),('preview','preview')]:
        assert 'WOULD-LAUNCH '+mode in run('link',stdin=f'hivebot://{profile}/app?space=main&settings=models\n')
    assert 'Invalid local Hivebot link' in run('link',False,'https://example.invalid/\n')
    print('PASS local link launch chooses requested profile, rejects web URL (simulated WSL)')
    print('PASS missing Fluxbox diagnosed and install repairs the dependency without replacing the application (mock apt)')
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

    first=os.readlink(root/'current')
    identity.write_text('b'*64+'\n')
    assert 'Build failed' in run('install',False)
    assert os.readlink(root/'current')==first
    print('PASS same UI, changed source, failed automatic update kept previous build')
    build.write_text('ln -s "$HOME/staged" "$1/app"\n')
    assert 'Updating the desktop' in run('install')
    second=os.readlink(root/'current')
    assert second!=first and os.readlink(root/'previous')==first
    assert 'bbbbbbbbbbbb' in run('doctor')
    run('rollback')
    assert 'Source differs' in run('doctor')
    assert 'WOULD-LAUNCH' in run('start') and os.readlink(root/'current')==first
    run('rollback')
    build.write_text('exit 10\n')
    assert 'WOULD-LAUNCH' in run('install') and os.readlink(root/'current')==second
    identity.write_text('bad\n')
    assert 'Invalid' in run('install',False)
    assert os.readlink(root/'current')==second
    print('PASS changed source rebuilt once, same source reused, rollback starts old build, invalid marker rejected')
