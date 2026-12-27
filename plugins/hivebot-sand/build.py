"""Bundle a data-only DS Bot theme and a separately approved motion plugin."""
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
TARGET = HERE.parents[1] / 'downloads' / 'hivebot-sand.zip'


def build(path=TARGET):
    theme = json.loads((HERE / 'theme.json').read_text(encoding='utf-8'))
    css = (HERE / 'theme.css').read_text(encoding='utf-8')
    if len(css.encode()) > 64 * 1024:
        raise ValueError("DS Bot theme CSS limit exceeded")
    manifest = dict(id=theme['id'], name=theme['label'], version='1.0.0', theme=dict(theme, css=css))
    path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(path, 'w') as bundle:
        files = {'hivebot-sand/manifest.json': json.dumps(manifest, indent=2) + '\n'}
        for file in ('manifest.json', 'motion.mjs'):
            name = 'hivebot-motion/' + file
            files[name] = (HERE.parent / name).read_text(encoding='utf-8')
        for name, data in files.items():
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data, compress_type=ZIP_DEFLATED)


if __name__ == '__main__':
    build()
    print(TARGET)
