from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import hive_spaces as hs


class Registry(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.app = Path(temp.name).resolve()
        self.main = self.app/'team'
        self.main.mkdir()
        (self.main/'.hive-ready').touch()
        self.reg = hs.Spaces(self.main)
        self.call = self.reg.command
        p = patch.object(hs,'APP',self.app)
        p.start()
        self.addCleanup(p.stop)
        self.zip = self.app/'hivebot/downloads/hivebot-sand.zip'
        self.zip.parent.mkdir(parents=True)
        with ZipFile(self.zip,'w') as z:
            for entry in ('hivebot-sand/manifest.json','hivebot-motion/manifest.json','hivebot-motion/motion.mjs','../outside'):
                z.writestr(entry,'test')
        self.key = self.call(dict(op='create',name='Résumé'))['rows'][1]['id']

    def test_names(self):
        for name in ('  RÉSUMÉ ','','zero\u200b','x'*43):
            with self.assertRaises(hs.Refused):
                self.call(dict(op='create',name=name))
        self.assertEqual(len(self.call(dict(op='list'))['rows']),2)
        self.assertFalse(list(self.reg.root.rglob('outside')))

    def test_protection(self):
        req = dict(op='archive',id=self.key,name='Résumé')
        for bad in (dict(req,id='main',name='Hivebot'),dict(req,name='old'),dict(op='activate',id=self.key)):
            with self.assertRaises(hs.Refused):
                self.call(bad)
        self.call(req)
        with self.assertRaises(hs.Refused):
            self.call(dict(op='check',id=self.key))
        self.call(dict(req,op='restore'))
        self.call(dict(op='activate',id=self.key),internal=True)
        with self.assertRaises(hs.Refused):
            self.call(req)
        result = subprocess.run([sys.executable,'-IB',hs.__file__,'keys'],env=dict(HOME=str(self.main)),
                                capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('original team',result.stderr)

    def test_revealed_before_activation(self):
        with self.assertRaisesRegex(hs.Refused,'unavailable'):
            self.call(dict(op='archive',id=self.key,name='Résumé'),caller=self.key)
        self.assertFalse(self.call(dict(op='list'))['rows'][1]['archived'])

    def test_bad_paths(self):
        link = self.reg.home(self.key)/'.ds-bot'
        link.rename(link.with_name('other'))
        link.symlink_to(self.main)
        for key in (self.key,'../team'):
            with self.assertRaises(hs.Refused):
                self.reg.home(key)
        self.reg.index.unlink()
        self.reg.index.symlink_to(self.main/'unknown')
        with self.assertRaises(hs.Refused):
            self.call(dict(op='list'))

    def test_retry_and_lock(self):
        before = set(self.reg.root.iterdir())
        self.zip.unlink()
        with self.assertRaises(FileNotFoundError):
            self.call(dict(op='create',name='Incomplete'))
        self.assertEqual(set(self.reg.root.iterdir()),before)
        with hs.lock(self.reg.root/'.desktop',exclusive=True):
            with self.assertRaises(hs.Refused):
                hs.run(self.reg,[])


if __name__=='__main__':
    unittest.main()
