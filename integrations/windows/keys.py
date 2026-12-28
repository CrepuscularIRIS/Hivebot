"""Interactive, recipient-owned DSH references. No shell evaluation or env fallback."""
from getpass import getpass
from pathlib import Path
from tempfile import NamedTemporaryFile
import os
import sys
import yaml

SLOTS = {'DS': ('OpenCode Go (DS + HY)', 2), 'KIMI': ('Kimi Coding', 2),
         'GLM': ('Zhipu GLM', 3), 'M4': ('MiniMax M4', 1)}

def collect(data, prompt=getpass):
    file = data/'.credentials.yaml'
    if file.is_symlink() or (data/'bot/state.lock').exists():
        raise SystemExit('Close Hivebot before changing credentials.')
    doc = {'version': 1}
    if file.exists():
        try:
            doc = yaml.safe_load(file.read_text())
            if doc['version'] != 1:
                raise ValueError('Unexpected schema')
        except Exception:
            raise SystemExit('Cannot read existing credentials safely.') from None
    refs = doc.setdefault('refs', {})
    previous_ds = refs.get('TEAM_DS_API_KEY')
    if refs.get('TEAM_DS_API_KEY_2') == previous_ds:
        refs.pop('TEAM_DS_API_KEY_2', None)
    print('Enter your own keys (hidden). Enter keeps a saved key. Ctrl+C cancels.')
    owners = {}
    for name, (label, count) in SLOTS.items():
        for slot in range(1,count+1):
            key = f'TEAM_{name}_API_KEY' + (f'_{slot}' if slot > 1 else '')
            optional = ' optional, - to clear' if slot > 1 else ''
            val = prompt(f'{label} #{slot}{optional}: ').strip()
            if slot > 1 and val == '-':
                refs.pop(key,None)
            elif val:
                if not val.isascii() or not val.isprintable() or ' ' in val or val=='-':
                    raise SystemExit('Invalid key format. Nothing saved.')
                refs[key] = val
            elif slot == 1 and not refs.get(key):
                raise SystemExit('Missing '+label+'. Nothing saved.')
            saved = refs.get(key)
            if saved:
                # Validate retained and optional slots too, including during rotation.
                if not isinstance(saved, str):
                    raise SystemExit('Invalid saved key for '+label+'. Nothing saved.')
                previous = owners.setdefault(saved, label)
                if previous != label:
                    raise SystemExit(f'{previous} and {label} cannot share a key. Nothing saved.')
    if not refs.get('TEAM_DS_API_KEY_2'):
        refs['TEAM_DS_API_KEY_2'] = refs['TEAM_DS_API_KEY']
    with NamedTemporaryFile(dir=data,mode='w',delete=False) as out:
        yaml.safe_dump(doc,out,sort_keys=False,allow_unicode=True)
    os.replace(out.name,file)

if __name__=='__main__':
    if not sys.stdin.isatty():
        raise SystemExit('Use an interactive terminal.')
    collect(Path.home()/'.ds-bot')
