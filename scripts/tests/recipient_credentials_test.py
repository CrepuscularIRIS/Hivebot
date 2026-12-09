"""Exercise credential boundaries with synthetic inputs only."""
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def test_model_replay_requires_recipient_key(tmp_path):
    # Supply enough of the pinned baseline to reach credential validation.
    app = tmp_path / 'squashfs-root/resources/app'
    app.mkdir(parents=True)
    version = (ROOT / 'scripts/dsbot-provision/verified-versions.txt').read_text().splitlines()[-1]
    (app / 'package.json').write_text('{"version": "' + version + '"}')
    repo = tmp_path / 'checkout'
    (repo / 'scripts').mkdir(parents=True)
    for name in ('dsbot-provision', 'lib'):
        (repo / 'scripts' / name).symlink_to(ROOT / 'scripts' / name, target_is_directory=True)
    (repo / 'app/ui').mkdir(parents=True)
    (repo / 'app/ui/.env').write_text('LITELLM_MASTER_KEY=synthetic-fallback-must-be-ignored')
    env = dict(os.environ, DSBOT_TRIAL=str(tmp_path), HIVEBOT_REPO=str(repo))
    for name in ('DSH_LITELLM_API_KEY', 'DSBOT_EXPECT_BASE'):
        env.pop(name, None)
    result = subprocess.run(['bash', ROOT / 'scripts/fresh-boot.sh'], env=env,
                            capture_output=True, text=True)
    assert result.returncode == 3
    assert 'DSH_LITELLM_API_KEY' in result.stderr
    assert not (tmp_path / 'home-fresh').exists()


def test_explicit_replay_keyfile_is_data(tmp_path):
    keyfile = tmp_path / 'fixture with spaces.env'
    keyfile.write_text('DSH_LITELLM_API_KEY="synthetic=value"\ntouch injected\n')
    env = dict(os.environ, DSH_LITELLM_API_KEY='outer-fixture', DSBOT_KEYFILE=str(keyfile))
    check = '. "$1"; load_replay_key && [[ $DSH_LITELLM_API_KEY == synthetic=value ]]'
    result = subprocess.run(['bash', '-c', check, 'check', ROOT / 'scripts/lib/replay-key.sh'],
                            env=env, cwd=tmp_path, capture_output=True)
    assert result.returncode == 0
    assert b'synthetic=value' not in result.stdout + result.stderr
    assert not (tmp_path / 'injected').exists()


def test_public_sync_excludes_local_credentials(tmp_path):
    src, dst = tmp_path / 'src', tmp_path / 'public'
    (src / 'scripts').mkdir(parents=True)
    (src / 'docs-public').mkdir()
    (src / 'app/ui').mkdir(parents=True)
    script = src / 'scripts/publish-hivebot.sh'
    shutil.copy(ROOT / 'scripts/publish-hivebot.sh', script)
    for name in ('install.sh', 'docs-public/README.md', 'docs-public/LICENSE',
                 'docs-public/CHANGELOG.md', 'docs-public/DEVLOG.md', 'app/ui/ordinary.txt'):
        (src / name).touch()
    private = ['.env', 'app/ui/.env', 'app/ui/.env.local', 'app/ui/.credentials.yaml',
               'app/ui/50-hivebot.conf']
    for name in private:
        (src / name).write_text('synthetic-test-value')
    subprocess.run(['bash', script, dst], check=True, capture_output=True)
    assert (dst / 'app/ui/ordinary.txt').exists()
    assert all(not (dst / name).exists() for name in private)
