"""Recalculate both reference deltas. Only use trusted checkouts and NODE_PATH/TypeScript."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory

revisions = ['ed5775f18219387c9f31d97cae4e241a1c96ea2e',
             '7803ac6e14e0a456a73a641cd2bb43178ba6622c',
             os.environ.get('RAKAZO_CHECK_REV','a6cd9c99000dc097a7061678d1a0812106ad5c4b')]
base = Path(__file__).resolve().parents[2]
inventory, operations, links = [], [], []
assert len(sys.argv) == 4
for tree, rev in zip(map(Path,sys.argv[1:]), revisions):
    def run(*args):
        return check_output(args,cwd=tree,text=True).strip()
    assert run('git','rev-parse','HEAD') == rev
    assert not run('git','status','--porcelain','--untracked-files=no')
    data = json.loads(run('node','scripts/feature-map/parity.mjs','--json'))
    entries = [item for area in data['areas'] for item in area['features']]
    rows = {item['id']:item for item in entries}
    assert len(rows) == len(entries)
    inventory.append(rows)
    with TemporaryDirectory() as folder:
        script = Path(folder)/'contracts.cjs'
        shutil.copy(base/'rakazo/contracts.cjs',script)
        run('node',script,'.')
        rpc = [line.split('\t')[0] for line in (Path(folder)/'rpc.tsv').read_text().splitlines()[1:]]
    assert len(set(rpc)) == len(rpc)
    operations.append(set(rpc))
    links.append(sha256((tree/'apps/exact/src/links/web-links.contract').read_bytes()).hexdigest())
    print(rev, 'ids',len(rows),'upstream drift',len(data['drift']),'rpc names',len(rpc))
original, previous, latest = inventory
assert original.keys()==previous.keys() and len(original)==88 and len(latest)==95
assert previous.keys()-latest.keys()=={'board'}
extra = latest.keys()-previous.keys()
assert extra=={'side-chat','helper-panel','collections','dashboard','mail','calendar','live-settings','send-feedback'}
print('Kept from frozen scope:',*sorted(previous.keys()-latest.keys()))
print('Union:',len(original.keys()|latest.keys()))
print('Changed since 7803ac6:',*sorted(k for k in previous.keys() & latest.keys() if previous[k]!=latest[k]))
for key in sorted(extra):
    item=latest[key]
    print(key, 'web',','.join(item['web']) or '-', 'mobile',','.join(item['mobile']) or '-', 'exact',','.join(item['exact']) or '-')
assert operations[0]<operations[1]==operations[2]
print('Additional RPC names since ed5775f:',*sorted(operations[2]-operations[0]))
assert len(set(links))==1
print('Same apps/exact/src/links/web-links.contract SHA256',links[0])
