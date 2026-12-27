"""Exercise the remote boundary without sharing a desktop or reading a real passcode."""
import asyncio
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from aiohttp import WSServerHandshakeError
from aiohttp.test_utils import TestClient, TestServer

from server import HOST, portal

HEADERS = {"Host": HOST, "Origin": "http://" + HOST}


class PortalTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "socket"
        self.connections = 0

        async def echo(reader, writer):
            self.connections += 1
            try:
                while chunk := await reader.read(1024):
                    writer.write(chunk)
                    await writer.drain()
            finally:
                writer.close()

        listener = await asyncio.start_unix_server(echo, path)
        self.addCleanup(listener.close)
        self.client = TestClient(TestServer(portal(path, "demo-only")))
        await self.client.start_server()
        self.addAsyncCleanup(self.client.close)

    async def test_only_frontend_files(self):
        for path in ("/", "/core/rfb.js"):
            self.assertEqual((await self.client.get(path, headers=HEADERS)).status, 200)
        for path in ("/access-code", "/server.py", "/.env"):
            self.assertEqual((await self.client.get(path, headers=HEADERS)).status, 404)

    async def test_host_and_origin(self):
        for field in HEADERS:
            with self.assertRaises(WSServerHandshakeError) as err:
                await self.client.ws_connect("/desk", headers={**HEADERS, field: "untrusted.invalid"})
            self.assertEqual(err.exception.status, 403)

    async def test_reject_before_dial(self):
        ws = await self.client.ws_connect("/desk", headers=HEADERS)
        await ws.send_str("wrong")
        self.assertEqual((await ws.receive(timeout=2)).data, 1008)
        self.assertEqual(self.connections, 0)

    async def test_binary_roundtrip_and_exclusive_control(self):
        ws = await self.client.ws_connect("/desk", headers=HEADERS)
        await ws.send_str("demo-only")
        await ws.send_bytes(b"frame")
        self.assertEqual(await ws.receive_bytes(timeout=2), b"frame")
        other = await self.client.ws_connect("/desk", headers=HEADERS)
        await other.send_str("demo-only")
        self.assertEqual((await other.receive(timeout=2)).data, 1013)
        self.assertEqual(self.connections, 1)
        await ws.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
