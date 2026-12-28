"""Synthetic cold-start and failure checks without touching a real display."""
import subprocess
import unittest
from unittest.mock import Mock, patch
import workspace


class Registration(unittest.TestCase):
    def setUp(self):
        self.desk=Mock(pid=711)
        self.desk.poll.return_value=None
        self.now=0
        self.run=self.enterContext(patch.object(workspace.subprocess,'run'))
        self.run.return_value=subprocess.CompletedProcess([],1,stdout='')
        self.enterContext(patch.object(workspace.time,'monotonic',side_effect=lambda:self.now))
        self.enterContext(patch.object(workspace.time,'sleep',side_effect=self.advance))

    def advance(self,delay):
        self.now+=delay

    def test_slow_verified_window(self):
        def query(args,**kw):
            return subprocess.CompletedProcess(args,0,stdout='103' if self.now>=8 else '')
        self.run.side_effect=query
        with patch.object(workspace.Path,'read_bytes',return_value=b'python3\0/app/notebook.py\0'), \
                patch.object(workspace.Path,'resolve',return_value='/usr/bin/python3'):
            workspace.register_window(self.desk)
        self.assertEqual(self.run.call_args.args[0][-2:],['_NET_WM_PID','711'])
        self.assertGreaterEqual(self.now,8)

    def test_deadline(self):
        with self.assertRaisesRegex(RuntimeError,'window did not appear'):
            workspace.register_window(self.desk)
        self.assertLess(self.now,15.2)

    def test_early_exit(self):
        self.desk.poll.return_value=7
        with self.assertRaisesRegex(RuntimeError,'code 7'):
            workspace.register_window(self.desk)
        self.run.assert_not_called()

    def test_wrong_owner(self):
        self.run.return_value=subprocess.CompletedProcess([],0,stdout='123')
        with patch.object(workspace.Path,'read_bytes',return_value=b'other\0'), \
                patch.object(workspace.Path,'read_text',return_value=''), \
                self.assertRaisesRegex(RuntimeError,'could not be verified'):
            workspace.register_window(self.desk)
        self.assertTrue(all(c.args[0][0]=='xdotool' for c in self.run.call_args_list))

    def test_timeout(self):
        self.run.side_effect=subprocess.TimeoutExpired('xdotool',2)
        with self.assertRaisesRegex(RuntimeError,'display did not respond'):
            workspace.register_window(self.desk)

if __name__=='__main__':
    unittest.main()
