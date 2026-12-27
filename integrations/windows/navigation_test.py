import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from navigation import verify


class Navigation(unittest.TestCase):
    def test_active_entry_and_bridge(self):
        with TemporaryDirectory() as root:
            install = Path(root)
            app = install/'resources/app'
            dist = app/'ui/dist'
            assets = dist/'assets'
            src = app/'src'
            assets.mkdir(parents=True)
            src.mkdir()
            (src/'main.mjs').write_text('--hive-local hive:revision')
            (src/'preload.cjs').write_text('hive:local hive:dismiss')
            (src/'release-check.mjs').write_text('hivebot-local')
            (src/'hive-local.mjs').write_text('HIVE_CU_DISPLAY')
            (assets/'index-new.js').write_text('data-hive-nav local-3 data-hive-pane')
            (assets/'index-old.js').write_text('data-hive-nav local-2 data-hive-pane')
            html = dist/'index.html'
            html.write_text('<script type="module" src="./assets/index-old.js"></script>')
            with self.assertRaises(ValueError):
                verify(install)
            html.write_text('<script type="module" src="./assets/index-new.js"></script>')
            self.assertEqual(verify(install),'assets/index-new.js')
            (src/'preload.cjs').write_text('no local bridge')
            with self.assertRaises(ValueError):
                verify(install)


if __name__ == '__main__':
    unittest.main()
