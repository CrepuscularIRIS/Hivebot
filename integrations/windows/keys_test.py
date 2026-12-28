"""Run in a disposable HOME. No vendor, wallet, or application access."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml
from keys import collect

class Keys(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = Path(tmp.name)
        self.file = self.data/'.credentials.yaml'

    def fill(self, *values):
        it = iter(values)
        collect(self.data, lambda _: next(it))

    def test_shared_and_rotated(self):
        self.fill('fake-a','','fake-b','','fake-c','','','fake-d')
        self.assertEqual(self.file.stat().st_mode & 0o777, 0o600)
        self.fill('fake-new','','','','','','','')
        refs = yaml.safe_load(self.file.read_text())['refs']
        self.assertEqual(refs['TEAM_DS_API_KEY_2'], 'fake-new')
        self.assertEqual(refs['TEAM_M4_API_KEY'], 'fake-d')
        self.assertEqual(len(refs),5)

    def test_cross_provider_copy_rejected_before_write(self):
        with self.assertRaisesRegex(SystemExit,'OpenCode Go.*MiniMax') as error:
            self.fill('fake-secret','','k','','g','','','fake-secret')
        self.assertNotIn('fake-secret', str(error.exception))
        self.assertFalse(self.file.exists())
        self.fill('d','d','k','','g','','spare','m')
        original = self.file.read_bytes()
        with self.assertRaisesRegex(SystemExit,'Kimi.*GLM'):
            self.fill('','','','spare','','','')
        self.assertEqual(self.file.read_bytes(), original)
        self.fill('','','','new','','','','')
        self.assertEqual(yaml.safe_load(self.file.read_text())['refs']['TEAM_KIMI_API_KEY_2'],'new')

    def test_existing_profile(self):
        self.file.write_text('version: 1\nrecords: {test: {id: fixture}}\nrefs: {OTHER: safe}\n')
        self.fill('d','d2','k','k2','g','g2','g3','m')
        self.fill('changed','','','-','','','','')
        doc = yaml.safe_load(self.file.read_text())
        self.assertEqual(doc['records']['test']['id'],'fixture')
        self.assertEqual(doc['refs']['OTHER'],'safe')
        self.assertEqual(doc['refs']['TEAM_DS_API_KEY_2'],'d2')
        self.assertNotIn('TEAM_KIMI_API_KEY_2', doc['refs'])

    def test_cancel_and_lock(self):
        self.assertRaises(SystemExit, self.fill, '')
        self.assertFalse(self.file.exists())
        self.fill('d','','k','','g','','','m')
        original = self.file.read_bytes()
        self.assertRaises(SystemExit, self.fill, 'not valid')
        (self.data/'bot').mkdir()
        (self.data/'bot/state.lock').touch()
        self.assertRaises(SystemExit, self.fill)
        self.assertEqual(original,self.file.read_bytes())

if __name__=='__main__':
    unittest.main()
