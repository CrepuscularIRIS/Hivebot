"""Replay only the Pstack memory changes in a throwaway DS Bot 0.4.15 source tree."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]/'integrations/windows-native'))
from pstack import stage
from renderer import change

def verify(root):
    src = root/'ds-bot'
    if not (src/'test/memory.test.js').is_file() or not (root/'app/node_modules').is_dir():
        raise ValueError('Expected DS Bot 0.4.15 sources with app dependencies')
    with tempfile.TemporaryDirectory() as folder:
        app = Path(folder)/'app'
        project = app/'node_modules/ds-bot'
        shutil.copytree(src, project, ignore=shutil.ignore_patterns('node_modules'))
        (project/'node_modules').symlink_to(root/'app/node_modules', target_is_directory=True)
        stage(app, shutil.which('node'), change)
        # Exclude unrelated integrations from this host-level check.
        for f in (src/'src/host').iterdir():
            if f.is_file() and f.name not in ('memory.js','memory-review.js','groups.js'):
                shutil.copyfile(f,project/'src/host'/f.name)
        test = project/'test/memory.test.js'
        with test.open('a',encoding='utf-8') as output:
            output.write('\n'+(HERE/'review-cases.mjs').read_text('utf-8'))
        env = dict(PATH=os.environ['PATH'], HOME=folder, TMPDIR=folder,
                   DSH_TELEMETRY_DISABLED='1', DS_BOT_TELEMETRY_DISABLED='1')
        pattern = 'Pstack review|a group review writes only|the members of a group read|in a group, bot_remember'
        subprocess.run(['node','--test','--test-name-pattern='+pattern,test],env=env,cwd=project,check=True)

if __name__=='__main__':
    verify(Path(sys.argv[1]).resolve())
