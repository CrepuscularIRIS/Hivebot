"""Check the active desktop entry, not arbitrary assets left over from another build."""
import re
import sys
from pathlib import Path


def verify(app):
    dist = app/'resources/app/ui/dist'
    html = (dist/'index.html').read_text(encoding='utf-8')
    entry, = re.findall(r'<script\b[^>]*\bsrc="\.?/?(assets/index-[\w-]+\.js)"', html)
    main = (dist/entry).read_bytes()
    if not all(token in main for token in (b'data-hive-nav', b'local-3', b'data-hive-pane', b'hv-space-trigger')):
        raise ValueError('older or incompatible sidebar')
    for file, token in [('main.mjs', b'--hive-local'), ('preload.cjs', b'hive:local'),
                        ('hive-local.mjs', b'HIVE_CU_DISPLAY'), ('main.mjs', b'hive:revision'),
                        ('preload.cjs', b'hive:dismiss'), ('main.mjs', b'--hive-spaces'),
                        ('preload.cjs', b'hive:spaces'), ('spaces.mjs', b'spaceControls'),
                        ('hive_spaces.py', b'HIVE_SPACE_SESSION'), ('release-check.mjs', b'hivebot-local')]:
        if token not in (app/'resources/app/src'/file).read_bytes():
            raise ValueError('missing local desktop bridge')
    host = app/'resources/app/node_modules/ds-bot/src/host'
    if b'body.createOnly' not in (host/'secrets.js').read_bytes() or b'hiveAllowed' not in (host/'connectors/index.js').read_bytes():
        raise ValueError('missing credential or connector access controls')
    if b'hive_spaces.py' not in (app/'launch/start.sh').read_bytes():
        raise ValueError('missing local space launcher')
    return entry


if __name__ == '__main__':
    try:
        entry = verify(Path(sys.argv[1]))
    except (OSError, ValueError):
        sys.exit('Local 3 navigation not detected. Use Install-Hivebot.cmd from the updated repository or ZIP.')
    print('Hivebot Local 3 | Chats / Activity / Computer | UI bundle:', entry)
