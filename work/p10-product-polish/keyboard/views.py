"""Assertions for the fixed 1320x860 English light test display only."""
from pathlib import Path
import subprocess
import sys

from PIL import Image

root = Path(sys.argv[1])
# The three focus rings in the centered 960x600 guest, in title / date / Save order.
boxes = ((432, 342, 890, 402), (432, 432, 890, 490), (770, 522, 900, 581))
for name, active in [('draft', 0), ('tab', 1), ('reverse', 0), ('warning', 0),
                     ('new', 0), ('due', 1), ('save', 2)]:
    with Image.open(root / (name + '.png')) as im:
        assert im.size == (1320, 860)
        pixels = [sum(b-r > 110 and b-g > 45 for r,g,b in im.crop(box).convert('RGB').getdata())
                  for box in boxes]
        assert [i for i,n in enumerate(pixels) if n > 250] == [active], (name, pixels)
        print('PASS focus', name, pixels)


def words(name):
    return subprocess.check_output(['tesseract', str(root / (name + '.png')), 'stdout', '--psm', '11'],
                                   stderr=subprocess.DEVNULL, text=True).lower()


assert 'unsaved changes' in words('warning')
assert 'hive desk' in words('cancel') and 'task name' not in words('cancel')
for name in ('saved', 'released', 'locked'):
    text = words(name)
    assert '2027-01-05' in text and 'check' in text, name
    if name != 'saved':
        assert 'view only' in text and 'task name' not in text, name
assert 'dedicated linux desktop' not in words('closed')
print('PASS unsaved warning, inner dismissal, dated task, release and locked click')
