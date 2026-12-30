"""Re-score preserved November traces in a temporary copy. Requires Node 24, no network."""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2] / 'p6-orchestration/evidence/D3-orch'


def calls(path):
    result = []
    for i, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        frame = json.loads(line).get('event', {})
        if frame.get('type') == 'tool/call':
            result.append((i, frame['data']['name']))
    return result


def score(folder, *args):
    return subprocess.run(['node', *args], cwd=folder, capture_output=True,
                          encoding='utf-8', check=True).stdout.splitlines()


def verify():
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / 'D3-orch'
        shutil.copytree(SOURCE, copy, ignore=shutil.ignore_patterns('vfy-*','archive-*'), symlinks=True)
        first = score(copy, 'score.mjs')
        line = next(s for s in first if s.startswith('去向正确'))
        assert '19/48' in line
        print('P6-20', line)
        print('packing original', calls(copy / 'raw/single1-packing-1.jsonl'))
        for r, n in [('r1',3), ('r2',28)]:
            root = copy / 'rounds' / r
            for batch in ['dev', 'heldout']:
                lines = score(root, 'score-round.mjs', batch)
                rows = json.loads((root / batch / 'scores.json').read_text(encoding='utf-8'))
                assert len({row['id'] for row in rows}) == len(rows)
                assert not any(row.get('missing') for row in rows)
                if batch == 'dev':
                    print(r, 'dev', sum(bool(row['routeOk']) for row in rows), '/', len(rows))
                else:
                    assert len(rows) == 36
                    assert any(s.startswith(f'subset={n}/30; sentinel-misdispatch=0/6;') for s in lines)
                    print(r, *lines[:10], sep='\n')
            for name in ['dev/raw/dev-attach-recipe-allergy-1', 'heldout/raw/single1-packing-1']:
                print(r, name, calls(root / (name+'.jsonl')))


if __name__ == '__main__':
    verify()
