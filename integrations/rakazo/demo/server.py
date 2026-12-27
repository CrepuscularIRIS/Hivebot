"""One private, SSH-forwarded display. Never serve the HOME directory."""
import asyncio
import os
from pathlib import Path
import secrets
import signal
import sys
import tempfile

from aiohttp import WSMsgType, web

HERE = Path(__file__).resolve().parent
HOST = "127.0.0.1:16080"


def portal(path, token):
    @web.middleware
    async def local(request, handler):
        if request.host != HOST or request.method != "GET":
            raise web.HTTPForbidden()
        response = await handler(request)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        return response

    async def index(request):
        return web.FileResponse(HERE / "index.html")

    lock = asyncio.Lock()

    async def connect(request):
        if request.headers.get("Origin") != "http://" + HOST:
            raise web.HTTPForbidden()
        ws = web.WebSocketResponse(heartbeat=30, compress=False)
        await ws.prepare(request)
        try:
            msg = await ws.receive(timeout=10)
        except asyncio.TimeoutError:
            await ws.close(code=1008)
            return ws
        if msg.type != WSMsgType.TEXT or not secrets.compare_digest(msg.data.encode(), token.encode()):
            await ws.close(code=1008)
            return ws
        if lock.locked():
            await ws.close(code=1013)
            return ws
        async with lock:
            reader, writer = await asyncio.open_unix_connection(path)

            async def incoming():
                async for frame in ws:
                    if frame.type != WSMsgType.BINARY:
                        break
                    writer.write(frame.data)
                    await writer.drain()

            async def outgoing():
                while data := await reader.read(65536):
                    await ws.send_bytes(data)

            tasks = [asyncio.create_task(c()) for c in (incoming, outgoing)]
            try:
                await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            finally:
                for task in tasks:
                    task.cancel()
                writer.close()
                await asyncio.gather(*tasks, return_exceptions=True)
                await ws.close()
        return ws

    app = web.Application(middlewares=[local])
    app.router.add_get("/", index)
    app.router.add_get("/desk", connect)
    for sub in ("core", "vendor"):
        app.router.add_static("/" + sub, HERE / "node_modules/@novnc/novnc" / sub)
    return app


async def serve(install, runtime):
    os.environ["XDG_RUNTIME_DIR"] = str(runtime)
    # Only the outer Xvfb created by start.sh is eligible for sharing.
    if not os.environ.get("XAUTHORITY", "").startswith("/tmp/xvfb-run."):
        raise RuntimeError("Use start.sh with a dedicated display")
    path = runtime / "desktop.sock"
    token = secrets.token_hex(16)
    secret = Path.home() / "access-code"
    secret.unlink(missing_ok=True)
    pid = Path.home() / "server.pid"
    pid.unlink(missing_ok=True)
    flux = install / "hive-deps"
    wm = flux / "bin/fluxbox"
    menu = runtime / "menu"
    menu.write_text("[begin] (Hivebot)\n[end]\n")
    config = runtime / "init"
    config.write_text(f"session.menuFile: {menu}\nsession.screen0.toolbar.visible: false\n")
    commands = [
        [str(wm) if wm.exists() else "fluxbox", "-rc", str(config)],
        ["bash", install / "hivebot/integrations/rakazo/local-start.sh", install],
        ["bwrap", "--unshare-net", "--die-with-parent", "--ro-bind", "/usr", "/usr",
         "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
         "--dev", "/dev", "--proc", "/proc", "--ro-bind", "/tmp/.X11-unix", "/tmp/.X11-unix",
         "--ro-bind", os.environ["XAUTHORITY"], "/auth", "--setenv", "XAUTHORITY", "/auth",
         "--bind", runtime, runtime, "--chdir", runtime, "/usr/bin/x11vnc", "-norc", "-display", os.environ["DISPLAY"], "-unixsock", path,
         "-rfbport", "0", "-rfbportv6", "0", "-no6", "-noipv6", "-noipv4", "-nopw", "-forever", "-nosel", "-nolookup", "-quiet"],
    ]
    children = []
    runner = web.AppRunner(portal(path, token), access_log=None)
    try:
        for cmd in commands:
            env = os.environ.copy()
            if cmd[0] == str(wm):
                env["LD_LIBRARY_PATH"] = str(flux / "lib/x86_64-linux-gnu")
            children.append(await asyncio.create_subprocess_exec(*cmd, env=env))
        for _ in range(100):
            if path.is_socket():
                break
            await asyncio.sleep(.1)
        else:
            raise RuntimeError("Private display socket missing")
        await runner.setup()
        await web.TCPSite(runner, "127.0.0.1", 16080).start()
        with pid.open("x") as handle:
            handle.write(str(os.getpid()))
        print("Open http://127.0.0.1:16080/ through SSH. Code in", secret, flush=True)
        with secret.open("x") as handle:
            handle.write(token + "\n")
        await asyncio.wait([asyncio.create_task(p.wait()) for p in children],
                           return_when=asyncio.FIRST_COMPLETED)
        raise RuntimeError("A desktop process exited")
    finally:
        secret.unlink(missing_ok=True)
        pid.unlink(missing_ok=True)
        for proc in children:
            if proc.returncode is None:
                proc.terminate()
        await asyncio.gather(*(proc.wait() for proc in children))
        await runner.cleanup()


if __name__ == "__main__":
    os.umask(0o077)
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    with tempfile.TemporaryDirectory(prefix="hb-demo-") as tmp:
        try:
            asyncio.run(serve(Path(sys.argv[1]), Path(tmp)))
        except KeyboardInterrupt:
            pass
