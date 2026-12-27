"""Validate real application outputs from an initially empty HOME."""
from pathlib import Path
from PIL import Image
import json
import sys

desk=Path(sys.argv[1])
board=json.loads((desk/'board.json').read_text())
assert [(i['title'], i['state']) for i in board['tasks']]==[
    ('After restart',0),('Prepare slides',0),('Release check',2)], board
assert board['note']=='Verified via CU',board
md,=desk.glob('Hive-*.md')
png,=desk.glob('Screen-*.png')
assert Image.open(png).size==(960,600)
for text in ['- [x] Release check','- [ ] Prepare slides',board['note']]:
    assert text in md.read_text(),md.read_text()
for item in (md,png,desk/'board.json'):
    assert item.stat().st_mode & 0o077==0
print('PASS · CU → export + screenshot → restart → direct CU → persisted state & private permissions')
