"""Managed Local launcher on disposable Xvfb. Only the WSL directory check and CDP switch differ."""

import ctypes
import json
import os
from pathlib import Path
import resource
import shlex
import shutil
import signal
import subprocess
import sys
import time

from threading import Thread
from http.server import ThreadingHTTPServer
import psutil
from playwright.sync_api import expect, sync_playwright

p = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(p / "quiet-replay"))
from guard import verify

verify()
if not __debug__:
    sys.exit("Run the guarded replay with Python assertions enabled.")
sys.path.insert(0, str(p / "spaces"))
from desktop import LocalReply

os.umask(0o077)
resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
app = Path(sys.argv[1]).resolve(strict=True)
out = Path(sys.argv[2]).resolve()
out.mkdir()
home = Path.home()
root = home / ".local/share/hivebot-win"
root.mkdir(parents=True)
(root / "current").symlink_to(app)
profile = root / "preview"
shell = profile / ".config/DS Bot"
win = p.parents[1] / "integrations/windows"
kit = home / "kit/integrations/windows"
kit.mkdir(parents=True)
for f in ("navigation.py", "wake.py"):
    shutil.copy(win / f, kit)
(kit.parent / "rakazo").mkdir()
shutil.copy(win.parent / "rakazo/runtime_check.py", kit.parent / "rakazo")
subprocess.run(
    ["/usr/bin/python3", "-IB", win / "seed.py", app, profile, "preview"], check=True
)
starter = home / "run.sh"
script = (win / "run.sh").read_text()
script = script.replace(
    'app=$(cd "$(dirname "$0")/.." && pwd -P)', "app=" + shlex.quote(str(app))
)
script = script.replace(
    '"$app/launch/start.sh"',
    '"$app/launch/start.sh" --remote-debugging-port=0 --lang=en-US',
)
starter.write_text(script)
setup = kit / "setup.sh"
s = (
    (win / "setup.sh")
    .read_text()
    .replace("/mnt/wslg", "/tmp")
    .replace('"$root/current/launch/run.sh" "$mode"', '"$HOME/run.sh" "$mode"')
)
assert "sudo apt-get" in s and '"$HOME/run.sh"' in s
setup.write_text(s)
env = dict(os.environ, PATH="/usr/bin:/bin")
env.pop("INNER")
env.pop("INNER_AUTH")
children = []


def launch(mode):
    log = home / ("launcher-" + str(len(children)))
    with log.open("wb") as output:
        proc = subprocess.Popen(
            ["/bin/bash", setup, mode], env=env, cwd=home, stdout=output, stderr=output
        )
    children.append((proc, log))
    return proc, log


def wait_for(fn, sec=25):
    deadline = time.monotonic() + sec
    while time.monotonic() < deadline:
        try:
            value = fn()
            if value:
                return value
        except (FileNotFoundError, IndexError, psutil.NoSuchProcess):
            pass
        time.sleep(0.1)
    raise AssertionError(fn.__name__ + " timed out")


def identify(proc):
    assert proc.poll() is None, "launcher exited"
    pid = int(os.readlink(shell / "SingletonLock").rsplit("-", 1)[1])
    main = psutil.Process(pid)
    assert (
        main.exe() == str(app / "dsbot") and psutil.Process(proc.pid) in main.parents()
    )
    assert "--remote-debugging-port=0" in main.cmdline()
    assert main.cwd() == str(profile)
    port = int((shell / "DevToolsActivePort").read_text().splitlines()[0])
    if not any(
        c.status == psutil.CONN_LISTEN
        and c.laddr.port == port
        and c.laddr.ip == "127.0.0.1"
        for c in main.net_connections(kind="tcp")
    ):
        return None
    return main, port


def connect(pw, proc):
    main, port = wait_for(lambda: identify(proc), 45)
    browser = pw.chromium.connect_over_cdp("http://127.0.0.1:" + str(port))
    page = wait_for(
        lambda: next(
            (q for q in browser.contexts[0].pages if q.locator(".hv-tabs").count()),
            None,
        )
    )
    page.set_default_timeout(10000)
    expect(page.locator(".hv-space-trigger")).to_have_text("Hivebot")
    page.wait_for_timeout(800)
    return main, browser, page


def deliver_signal(parent, child, sig):
    # pidfd binds the signal to the process whose ancestry and executable were checked.
    libc = ctypes.CDLL(None)
    fd = libc.pidfd_open(child.pid, 0)
    if fd < 0:
        raise ProcessLookupError(child.pid)
    try:
        assert (
            child.is_running()
            and child.exe() == str(app / "dsbot")
            and parent in child.parents()
        )
        if sig == signal.SIGABRT:
            assert "--type=gpu-process" in child.cmdline()
        if libc.pidfd_send_signal(fd, sig, None, 0) != 0:
            raise ProcessLookupError(child.pid)
    finally:
        os.close(fd)


def crash_graphics(main):
    seen = set()

    def gpu():
        for child in main.children(recursive=True):
            if (
                child.pid not in seen
                and child.exe() == str(app / "dsbot")
                and "--type=gpu-process" in child.cmdline()
            ):
                return child

    start = time.monotonic()
    for i in range(3):
        child = wait_for(gpu, 4)
        time.sleep(0.45)
        deliver_signal(main, child, signal.SIGABRT)
        seen.add(child.pid)
        print(
            "GPU test child",
            i + 1,
            "terminated",
            round(time.monotonic() - start, 2),
            "s",
        )
    assert time.monotonic() - start < 15
    guard = shell / "hivebot-gpu.json"
    wait_for(guard.exists, 15)
    assert guard.stat().st_mode & 0o777 == 0o600
    print(
        "PASS private graphics fallback recorded",
        json.loads(guard.read_text())["version"],
    )


def exercise(pw, port):
    base = profile
    (base / ".ds-bot/.credentials.yaml").write_text(
        "version: 1\nrefs:\n  DSH_LITELLM_API_KEY: inert-fixture\n"
    )
    # Use loopback SSE for the original composer. No external provider.
    patchdir = base / ".ds-bot/profiles/ds-bot"
    patchdir.mkdir(parents=True)
    (patchdir / "cordis.patch.yml").write_text(f"""- id: llm-pi-ai
  config:
    providers:
      litellm:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: openai-completions
        baseURL: http://127.0.0.1:{port}/v1
        displayName: Local fixture
        models:
          - id: ui-replay
            contextWindow: 1000000
            input: [text]
- id: agent-default-model
  config:
    provider: litellm
    model: ui-replay
""")

    proc, log = launch("start")
    main, browser, page = connect(pw, proc)
    entry = page.locator(".dsb-composer textarea")
    print("PASS managed preview, first paint, private space")
    page.locator(".hv-space-trigger").click()
    expect(page.locator(".hv-spaces")).to_be_visible()
    expect(page.locator(".hv-spaces [role=status]")).to_have_count(0)
    expect(page.get_by_role("button", name="新建私有空间")).to_be_enabled()
    page.keyboard.press("Escape")
    expect(page.locator(".hv-spaces")).to_have_count(0)
    page.screenshot(path=out / "opened.png")

    # Minimize the real team window on the guarded display and observe its X11 state.
    def visible():
        found = subprocess.run(
            ["xdotool", "search", "--onlyvisible", "--pid", str(main.pid)],
            stdout=subprocess.PIPE,
            text=True,
            timeout=4,
        )
        return found.stdout.splitlines()

    def area(window):
        rows = subprocess.check_output(
            ["xdotool", "getwindowgeometry", "--shell", window], text=True
        ).splitlines()
        values = dict(r.split("=", 1) for r in rows)
        return int(values["WIDTH"]) * int(values["HEIGHT"])

    window = max(visible(), key=area)
    assert area(window) > 100000
    subprocess.run(
        ["xdotool", "windowminimize", "--sync", window], check=True, timeout=7
    )
    wait_for(lambda: window not in visible(), 6)
    again, msg = launch("start")
    assert again.wait(timeout=10) == 0 and "Opened the running" in msg.read_text()
    assert identify(proc)[0] == main
    wait_for(lambda: window in visible(), 6)
    print("PASS repeat launch restored the same minimized window and Electron PID")
    for mode in ("update", "rollback", "keys"):
        other, message = launch(mode)
        assert other.wait(timeout=5) != 0 and "close the other profile" in message.read_text().lower()
    assert (root / "current").resolve() == app
    print("PASS update, rollback and key changes refused while open")
    prior_id = next(
        iter(json.loads((base / ".ds-bot/bot/state.json").read_text())["bots"])
    )
    reply = page.evaluate(
        """async id => (await fetch('/api/bot', {method:'POST',
        headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:'update-bot',
        payload:{id,model:'litellm/ui-replay',name:'Lead'}})})).json()""",
        prior_id,
    )
    assert reply["ok"]
    page.wait_for_timeout(1800)
    entry.fill("Private restart note")
    page.wait_for_timeout(1500)
    crash_graphics(main)
    if not main.is_running() or "Retrying once" in log.read_text(errors="replace"):
        old_main = main
        main, browser, page = connect(pw, proc)
        assert (
            old_main != main
            and log.read_text(errors="replace").count("Retrying once") == 1
        )
        print("PASS native GPU fatal error led to one automatic restart")
        info = browser.new_browser_cdp_session().send("SystemInfo.getInfo")["gpu"][
            "featureStatus"
        ]
        assert (
            "disabled" in info["gpu_compositing"]
            or "software" in info["gpu_compositing"]
        )
        print("PASS automatic recovery GPU compositing", info["gpu_compositing"])
    expect(page.locator(".hv-space-trigger")).to_be_visible()
    expect(page.locator(".dsb-composer textarea")).to_have_value("Private restart note")
    print("PASS draft survived three GPU faults")
    page.screenshot(path=out / "recovered.png")
    page.locator(".hv-space-trigger").click()
    expect(page.locator(".hv-spaces [role=status]")).to_contain_text("软件渲染")
    page.wait_for_timeout(420)
    page.screenshot(path=out / "graphics.png")
    expect(page.get_by_role("button", name="新建私有空间")).to_be_enabled()
    page.keyboard.press("Escape")
    print("PASS graphics recovery visible in native spaces dialog")
    deliver_signal(psutil.Process(proc.pid), main, signal.SIGTERM)
    wait_for(lambda: not (root / ".hive-spaces-preview/open.sock").exists(), 12)
    print("Relaunch requested while launcher is draining:", proc.poll() is None)
    next_proc, next_log = launch("start")
    proc.wait(timeout=18)
    second, again, page = connect(pw, next_proc)
    assert second != main
    assert "using software rendering" in next_log.read_text(errors="replace")
    info = again.new_browser_cdp_session().send("SystemInfo.getInfo")["gpu"][
        "featureStatus"
    ]
    print(
        "PASS next start used software rendering, GPU compositing",
        info["gpu_compositing"],
    )
    assert (
        "disabled" in info["gpu_compositing"] or "software" in info["gpu_compositing"]
    )
    expect(page.locator(".dsb-composer textarea")).to_have_value("Private restart note")
    assert list(json.loads((base / ".ds-bot/bot/state.json").read_text())["bots"]) == [
        prior_id
    ]
    print("PASS original Chief and draft after manual relaunch")
    page.screenshot(path=out / "reopened.png")
    deliver_signal(psutil.Process(next_proc.pid), second, signal.SIGTERM)
    next_proc.wait(timeout=18)
    assert (
        not second.is_running()
        and not (root / ".hive-spaces-preview/open.sock").exists()
    )
    print("PASS final quit stopped the managed desktop and removed the socket")


wm = shutil.which("fluxbox") or app / "hive-deps/bin/fluxbox"
config = home / ".fluxbox"
config.mkdir()
(config / "init").write_text("session.screen0.toolbar.visible: false\n")
wm_proc = subprocess.Popen(
    [wm, "-rc", config / "init"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    env=dict(env, LD_LIBRARY_PATH=str(app / "hive-deps/lib/x86_64-linux-gnu")),
)
try:
    time.sleep(0.5)
    assert wm_proc.poll() is None
    with (
        sync_playwright() as pw,
        ThreadingHTTPServer(("127.0.0.1", 0), LocalReply) as server,
    ):
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            exercise(pw, server.server_port)
        finally:
            server.shutdown()
except Exception:
    for proc, log in children:
        print(
            "Launcher:",
            proc.poll(),
            log.read_text(errors="replace")[-3500:].replace(str(home), "[HOME]"),
        )
    raise
finally:
    wm_proc.terminate()
    wm_proc.wait(timeout=6)
    for proc, _ in children:
        if proc.poll() is None:
            for child in psutil.Process(proc.pid).children(recursive=True):
                try:
                    if (
                        child.exe() == str(app / "dsbot")
                        and "--remote-debugging-port=0" in child.cmdline()
                    ):
                        deliver_signal(psutil.Process(proc.pid), child, signal.SIGTERM)
                except (psutil.NoSuchProcess, ProcessLookupError):
                    pass
            proc.wait(timeout=18)
