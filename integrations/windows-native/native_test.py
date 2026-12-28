"""No real credentials or existing DS Bot directory are accessed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import native

class Native(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.data = self.root/'原团队 & test'
        self.work = self.root/'team workspace'
        self.work.mkdir()
        (self.data/'profiles/ds-bot').mkdir(parents=True)
        (self.data/'bot').mkdir()
        (self.data/'bot/state.json').write_text('{}')
        self.profile = native.team_paths(str(self.data),str(self.work))

    def test_refuse_lock_missing_and_overlap(self):
        for path in (self.root, self.root/'missing', self.data):
            with self.assertRaises(ValueError):
                native.team_paths(str(self.data),str(path))
        (self.data/'bot/state.lock').touch()
        with self.assertRaises(ValueError):
            native.team_paths(str(self.data),str(self.work))

    def test_preview_separate_team_in_place(self):
        native.save(self.root/'team.json',self.profile)
        with patch.object(native.subprocess,'CREATE_NO_WINDOW',0,create=True), \
             patch.dict(os.environ,{'TEAM_DS_API_KEY':'dummy','DSH_HOME':'other'}), \
             patch.object(native.subprocess,'Popen') as proc:
            native.launch(self.root,self.root/'app')
            env = proc.call_args.kwargs['env']
            self.assertEqual(env['DS_BOT_HOME'],str(self.data))
            self.assertEqual(env['DS_BOT_WORKSPACE'],str(self.work))
            self.assertNotIn('TEAM_DS_API_KEY',env)
            self.assertNotIn('DSH_HOME',env)
            native.launch(self.root,self.root/'app',True)
            preview = proc.call_args.kwargs['env']
            self.assertNotEqual(env['DS_BOT_SHELL_DATA'],preview['DS_BOT_SHELL_DATA'])
            self.assertEqual(preview['DS_BOT_HOME'],str(self.root/'preview/data'))
        self.assertEqual((self.data/'bot/state.json').read_text(),'{}')

    def test_failed_install_keeps_current(self):
        native.save(self.root/'builds.json',dict(current='build-old'))
        with patch.object(native.shutil,'which',side_effect=lambda name:name), \
             patch.object(native.subprocess,'check_output',return_value='x64:24'), \
             patch.object(native.subprocess,'run',side_effect=OSError('fixture')):
            with self.assertRaises(OSError):
                native.install(self.root)
        self.assertEqual(native.read(self.root/'builds.json')['current'],'build-old')
        self.assertFalse(list(self.root.glob('build-*')))

if __name__=='__main__':
    main()
