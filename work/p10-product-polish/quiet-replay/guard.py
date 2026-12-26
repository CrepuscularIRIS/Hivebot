"""Verify the two Xvfb processes without querying any display or login session."""
import os
from pathlib import Path
import re
import sys


def require(condition):
    if not condition:
        raise SystemExit("Refusing desktop replay outside its private Xvfb pair")


def parent(pid):
    return int(Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[1])


def verify():
    # Both xvfb-run parents must belong to this invocation. A :number or
    # a temporary-looking Xauthority path alone is insufficient.
    ancestors = set()
    pid = os.getpid()
    while pid > 1:
        pid = parent(pid)
        ancestors.add(pid)
    env = os.environ
    require(env.get("DISPLAY") != env.get("INNER"))
    require(env.get("XAUTHORITY") != env.get("INNER_AUTH"))
    for screen, cookie in (("DISPLAY", "XAUTHORITY"), ("INNER", "INNER_AUTH")):
        display, auth = env.get(screen, ""), env.get(cookie, "")
        require(re.fullmatch(r":[1-9]\d*", display))
        require(re.fullmatch(r"/tmp/xvfb-run\.\w+/Xauthority", auth))
        require(Path(auth).resolve(strict=True) == Path(auth))
        server = int(Path(f"/tmp/.X{display[1:]}-lock").read_text())
        proc = Path(f"/proc/{server}")
        require(parent(server) in ancestors and proc.stat().st_uid == os.getuid())
        require((proc / "exe").samefile("/usr/bin/Xvfb"))
        argv = (proc / "cmdline").read_bytes().decode().split("\0")
        require(argv[1] == display and "-auth" in argv and argv[argv.index("-auth") + 1] == auth)
    home = env.get("HOME", "")
    require(re.fullmatch(r"/tmp/hive-replay\.\w+", home))
    require(env.get("XDG_RUNTIME_DIR") == home + "/run")
    require(env.get("DBUS_SESSION_BUS_ADDRESS") == "unix:path=" + home + "/run/no-bus")
    require(env.get("PULSE_SERVER") == "unix:" + home + "/run/no-audio")
    require(env.get("NO_AT_BRIDGE") == "1" and env.get("GSETTINGS_BACKEND") == "memory")
    require(not {"WAYLAND_DISPLAY", "AT_SPI_BUS_ADDRESS", "SESSION_MANAGER"} & env.keys())


if __name__ == "__main__":
    verify()
    print("PASS private Xvfb pair, temporary HOME, no login bus or audio server", flush=True)
    if len(sys.argv) > 1:
        os.execvp(sys.argv[1], sys.argv[1:])
