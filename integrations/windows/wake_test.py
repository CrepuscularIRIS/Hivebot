"""Exercise Linux launcher coordination without the login display, WSL or a GPU."""

from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
import fcntl
import io
import os
import signal
import socket
import sys
import time
import unittest

import wake

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rakazo/wish"))
import live


class Launch(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / ".lock"
        self.path.write_text("desktop preview\n")
        self.owner = self.path.open("r+")
        self.waiter = self.path.open("r+")
        self.addCleanup(self.owner.close)
        self.addCleanup(self.waiter.close)
        fcntl.flock(self.owner, fcntl.LOCK_EX)

    def retry(self, mode="start", timeout=0):
        return wake.acquire(self.waiter.fileno(), self.root, mode, timeout)

    def test_busy_install_cross_profile_and_mutations_never_focus(self):
        with patch.object(wake, "show") as show:
            for op in ("update", "rollback", "doctor", "keys", "install"):
                self.assertEqual(self.retry(op), wake.BUSY)
            (self.root / "team").mkdir()
            (self.root / "team/.hive-ready").touch()
            self.assertEqual(self.retry(), wake.BUSY)
            self.path.write_text("busy\n")
            self.assertEqual(self.retry("preview"), wake.BUSY)
            show.assert_not_called()

    def test_open_is_one_way_and_never_releases_the_primary(self):
        directory = self.root / ".hive-spaces-preview"
        directory.mkdir(mode=0o700)
        with socket.socket(socket.AF_UNIX) as listener:
            listener.bind(str(directory / "open.sock"))
            listener.listen(1)
            listener.settimeout(2)

            def answer():
                with listener.accept()[0] as peer:
                    peer.sendall(b"shown")

            responder = Thread(target=answer)
            responder.start()
            self.assertEqual(self.retry(), wake.SHOWN)
            responder.join(3)
            self.assertFalse(responder.is_alive())
            with self.assertRaises(BlockingIOError):
                fcntl.flock(self.waiter, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_late_link_socket_and_busy_response_are_not_replayed(self):
        directory=self.root / ".hive-spaces-preview"
        directory.mkdir(mode=0o700)
        uri="hivebot://preview/app?space=main&settings=models"
        seen=[]
        with socket.socket(socket.AF_UNIX) as server:
            def answer():
                time.sleep(.08)
                server.bind(str(directory / "link.sock"))
                server.listen(1)
                server.settimeout(2)
                with server.accept()[0] as peer:
                    seen.append(peer.recv(500))
                    peer.sendall(b"busy")
            responder=Thread(target=answer)
            responder.start()
            self.assertEqual(wake.acquire(self.waiter.fileno(),self.root,"preview",2,uri),wake.BUSY)
            responder.join(3)
            self.assertEqual(seen,[uri.encode()])
            server.setblocking(False)
            with self.assertRaises(BlockingIOError):
                server.accept()

    def test_shutdown_handoff_exclusively_acquires_the_same_lock(self):
        def close():
            time.sleep(0.15)
            self.owner.close()

        closer = Thread(target=close)
        closer.start()
        self.assertEqual(self.retry(timeout=2), 0)
        closer.join(3)
        with self.path.open("r+") as other, self.assertRaises(BlockingIOError):
            fcntl.flock(other, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_public_or_linked_directory_never_connects(self):
        private = self.root / "private"
        private.mkdir(mode=0o700)
        link = self.root / "other"
        link.symlink_to(private)
        with patch.object(wake.socket, "socket") as sock:
            self.assertFalse(wake.show(link))
            private.chmod(0o755)
            self.assertFalse(wake.show(private))
            sock.assert_not_called()


class Exit(unittest.TestCase):
    def test_fatal_requires_native_pid_diagnostic_and_crash_signal(self):
        diagnostic = b"[9123:date:FATAL:content/browser/gpu/gpu_data_manager_impl_private.cc:417] GPU process isn't usable. Goodbye.\n"
        for data, code, retry in [
            (diagnostic, -signal.SIGTRAP, True),
            (diagnostic, -signal.SIGABRT, True),
            (diagnostic, 0, False),
            (diagnostic, -signal.SIGTERM, False),
            (diagnostic.replace(b"9123", b"91234"), -signal.SIGTRAP, False),
            (b"GPU process exited unexpectedly\n", -signal.SIGTRAP, False),
        ]:
            rd, wr = os.pipe()
            os.write(wr, data)
            os.close(wr)

            class Process:
                pid = 9123
                stderr = os.fdopen(rd, "rb")

                def poll(self):
                    return code

                def wait(self):
                    return code

            with patch.object(live.sys, "stderr") as err:
                err.buffer = io.BytesIO()
                self.assertEqual(live.monitor(Process()), (code, retry))
                self.assertEqual(err.buffer.getvalue(), data)


if __name__ == "__main__":
    unittest.main()
