"""No real credentials or existing DS Bot directory are accessed."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
import io
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import native
from window_fixture import Practice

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

    def test_project_key_ownership(self):
        values=iter(['go','plan','build','expert'])
        refs=native.collect_keys(lambda _:next(values))['refs']
        self.assertEqual(refs['TEAM_DS_API_KEY'],refs['TEAM_DS_API_KEY_2'])
        self.assertEqual(refs['TEAM_M4_API_KEY'],'expert')
        with self.assertRaises(ValueError):
            native.collect_keys(lambda _:'same')

    def test_project_reselect_and_failure(self):
        app=self.root/'app'
        (app/'hive').mkdir(parents=True)
        (app/'hive/project.mjs').touch()
        native.save(self.root/'team.json',self.profile)
        with patch.object(native.sys.stdin,'isatty',return_value=True), \
             patch.object(native,'collect_keys',return_value={}), \
             patch.object(native.pstack,'provision',side_effect=ValueError('fixture')):
            with self.assertRaisesRegex(ValueError,'fixture'):
                native.project(self.root,app)
        self.assertFalse(list(self.root.glob('lab-*')))
        self.assertEqual(native.read(self.root/'team.json'),self.profile)
        home=self.root/'lab-123/profile'
        (home/'data/bot').mkdir(parents=True)
        (home/'workspace').mkdir()
        (home/'data/profiles/ds-bot').mkdir(parents=True)
        (home/'data/bot/state.json').touch()
        native.save(self.root/'pstack.json',dict(folder='lab-123'))
        native.project(self.root,app)
        self.assertEqual(native.read(self.root/'team.json')['dataDir'],str(home/'data'))

    def test_cu_packages_and_host(self):
        app=self.root/'app'
        for name,version in native.CU.items():
            native.save(app/'node_modules'/name/'package.json',dict(name=name,version=version))
        with patch.dict(os.environ,dict(DSH_HOME='wrong',NODE_OPTIONS='wrong',TEAM_DS_API_KEY='wrong')), \
             patch.object(native.subprocess,'run') as proc:
            proc.return_value.stdout=b'CU_OK\r\n'
            proc.return_value.returncode=0
            native.check_cu(app)
            self.assertEqual(proc.call_args.args[0][0],app/native.EXE)
            env=proc.call_args.kwargs['env']
            self.assertFalse({'DSH_HOME','NODE_OPTIONS','TEAM_DS_API_KEY'}.intersection(env))
            self.assertEqual(env['ELECTRON_RUN_AS_NODE'],'1')
            proc.return_value.stdout=b'CU_FAIL native-binding\n'
            with self.assertRaisesRegex(ValueError, 'native-binding'):
                native.check_cu(app)
            proc.side_effect=native.subprocess.TimeoutExpired('fixture',1)
            with self.assertRaisesRegex(ValueError,'timed out'):
                native.check_cu(app)
            proc.reset_mock()
            (app/'node_modules/@trycua/cua-driver-win32-x64-msvc/package.json').unlink()
            with self.assertRaisesRegex(ValueError, 'cua-driver-win32-x64-msvc'):
                native.check_cu(app)
            proc.assert_not_called()

    def test_window_requires_opt_in_and_receiver(self):
        with patch.object(native,'check_cu'), patch('builtins.input',side_effect=['','TEST','TEST']), \
             patch.object(native.subprocess,'run') as proc:
            native.test_window(self.root)
            proc.assert_not_called()
            proc.return_value.stdout=b'PASS native CUA capture of the test window'
            proc.return_value.returncode=0
            with self.assertRaisesRegex(ValueError,'did not confirm'):
                native.test_window(self.root)
            proc.return_value.stdout=b'PASS native CUA background click confirmed by the target window'
            native.test_window(self.root)
            self.assertEqual(proc.call_args.kwargs['env']['HIVE_TEST_ENVIRONMENT'],'interactive-fixture')
            self.assertEqual(proc.call_args.args[0][0],self.root/"build/runtime/primary-runtime/dependencies/node/bin/node.exe")
            self.assertEqual(proc.call_args.kwargs['env']['HIVE_TEST_PYTHON'],sys.executable)
            self.assertEqual(Path(proc.call_args.kwargs['env']['HIVE_TEST_CHILD']),native.HERE/'window_fixture.py')
            self.assertNotIn("ELECTRON_RUN_AS_NODE",proc.call_args.kwargs["env"])

    def test_practice_window_needs_one_click_and_a_separate_reply(self):
        trial=Practice(782)
        with patch('window_fixture.secrets.randbelow',return_value=17) as random:
            self.assertEqual(trial.title,'Hivebot Check 782')
            random.assert_not_called()
            self.assertEqual(trial.click(),'HIVE-000017')
            self.assertEqual(trial.click(),'REPEATED')
            random.assert_called_once_with(1_000_000)
        with patch.dict(os.environ,dict(DSH_HOME='wrong',TEAM_DS_API_KEY='wrong',PYTHONPATH='wrong')):
            command,env=native.practice_command()
        self.assertEqual(command,[sys.executable,'-IB',native.HERE/'window_fixture.py','--practice'])
        self.assertFalse({'DSH_HOME','TEAM_DS_API_KEY','ELECTRON_RUN_AS_NODE','PYTHONPATH'}.intersection(env))
        with patch.object(native,'check_cu'), patch.object(native.subprocess,'Popen') as proc:
            child=proc.return_value.__enter__.return_value
            child.pid=782
            child.wait.return_value=0
            child.poll.return_value=0
            ready='FIXTURE_READY 782 222\n'
            event='FIXTURE_CLICKED HIVE-000017\n'
            for lines,expected in [(ready,'Closed without'),(ready+event,'One click received')]:
                child.stdout=io.StringIO(lines)
                with patch('sys.stdout',new_callable=io.StringIO) as out:
                    native.practice(self.root)
                self.assertIn(expected,out.getvalue())
                self.assertIn(native.practice_prompt(782,222),out.getvalue())
                self.assertNotIn('PASS',out.getvalue())
            for lines in ('FIXTURE_READY 123 222\n',ready+event+event,ready+'FIXTURE_CLICKED HIVE-x\n'):
                child.stdout=io.StringIO(lines)
                with self.assertRaises(ValueError):
                    native.practice(self.root)

    def test_guest_does_not_require_or_inherit_model_secrets(self):
        with self.assertRaisesRegex(ValueError,'Use I first'):
            native.verify_desks(self.root)
        probe=self.root/'node_modules/ds-bot/src/host/desk-probe.mjs'
        probe.parent.mkdir(parents=True)
        probe.touch()
        with patch.dict(os.environ,dict(TEAM_DS_API_KEY='wrong',WSLENV='wrong',HIVEBOT_DESK_DISTRO='Offline Guest')), \
             patch.object(native.subprocess,'run') as proc:
            proc.return_value.returncode=0
            proc.return_value.stdout=b'Not a valid receipt'
            with self.assertRaisesRegex(ValueError,'Optional desktops unavailable'):
                native.verify_desks(self.root)
            proc.return_value.stdout=b'PASS two offline desktops\r\n'
            native.verify_desks(self.root)
            self.assertEqual(proc.call_args.kwargs['env']['HIVEBOT_DESK_DISTRO'],'Offline Guest')
            self.assertFalse({'TEAM_DS_API_KEY','WSLENV','ELECTRON_RUN_AS_NODE'}.intersection(proc.call_args.kwargs['env']))

    def test_candidate_requires_all_features_across_split_chunks(self):
        assets=self.root/'ui/dist/assets'
        assets.mkdir(parents=True)
        (assets/'app.js').write_text('hv-market hv-work-summary')
        (assets/'app.css').write_text('hv-post-link hv-cite-panel')
        with self.assertRaisesRegex(ValueError,'hv-cite-panel'):
            native.verify_new_ui(self.root)
        (assets/'markdown.js').write_text('hv-post-link hv-cite-panel')
        with self.assertRaisesRegex(ValueError,'hv-model-members'):
            native.verify_new_ui(self.root)
        (assets/'views.js').write_text('hv-revision hv-job-live data-hive-writing hv-model-members')
        native.verify_new_ui(self.root)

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
