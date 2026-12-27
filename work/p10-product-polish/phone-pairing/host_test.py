"""Stage only DS-Bot's pinned phone modules, never a user profile or running desktop."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2] / 'integrations/rakazo'))
import build
import phone_pairing


def run(source):
    with TemporaryDirectory(prefix='hive-phone-') as temp:
        root = Path(temp) / 'resources/app/node_modules/ds-bot'
        for name in ('package.json', 'link.js', 'src/client/phone-page.js', 'src/host/remote.js',
                     'src/host/phone.js', 'src/host/phone-transports.js', 'src/host/files.js',
                     'src/shared/browser-endpoints.js', 'src/shared/cloud-auth-issuer.js',
                     'src/shared/remote-endpoints.js'):
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(subprocess.check_output(
                ['git', '-C', source, 'show', build.REV + ':ds-bot/' + name]))
        phone_pairing.apply(root / 'src', build.change)
        subprocess.run(['node', '--check', root / 'src/client/phone-page.js'], check=True)
        subprocess.run(['node', '--disable-warning=ExperimentalWarning', here / 'verify.mjs',
                        temp, source], check=True, timeout=45)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve(strict=True))
