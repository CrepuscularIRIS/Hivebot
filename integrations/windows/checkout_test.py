"""Exercise the Git entry with a harmless kit and a damaged replacement."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

with tempfile.TemporaryDirectory(prefix='Hivebot & repo ') as tmp:
    root = Path(tmp)
    script = root/'integrations/windows/checkout.sh'
    script.parent.mkdir(parents=True)
    shutil.copyfile(Path(__file__).with_name('checkout.sh'), script)
    kit = root/'downloads/Hivebot-Windows-Local.zip'
    kit.parent.mkdir()
    with zipfile.ZipFile(kit, 'w') as z:
        z.writestr('integrations/windows/setup.sh', 'echo "fixture $1"')
    manifest = root/'work/p10-product-polish/windows-local/SHA256SUMS'
    manifest.parent.mkdir(parents=True)
    manifest.write_text(hashlib.sha256(kit.read_bytes()).hexdigest()+'  '+kit.name+'\n')
    def run():
        return subprocess.run(['bash',script,'doctor'],capture_output=True,text=True)
    good = run()
    assert good.returncode == 0 and good.stdout == 'fixture doctor\n', good
    with kit.open('ab') as f:
        f.write(b'changed')
    bad = run()
    assert bad.returncode and not bad.stdout and 'inconsistent' in bad.stderr, bad
    print('PASS good kit forwarded, mismatched kit rejected before execution')
