"""Private pipe for a single nested X11 display. No listening ports or shell commands."""

import base64
import io
import json
import os
import re
import subprocess
import sys
import time
from PIL import ImageGrab, ImageDraw


def point(obj):
    x, y = obj["x"], obj["y"]
    if type(x) != int or type(y) != int or not 0 <= x < 960 or not 0 <= y < 600:
        raise ValueError("point")
    return ["mousemove", str(x), str(y)]


def input_args(req):
    op = req["op"]
    if op == "click":
        return point(req) + [
            "click",
            "--repeat",
            "2" if req.get("double") else "1",
            "3" if req.get("right") else "1",
        ]
    if op == "scroll":
        return point(req) + ["click", "--repeat", "2", "5" if req["down"] else "4"]
    if op == "drag":
        return point(req) + ["mousedown", "1"] + point(req["end"]) + ["mouseup", "1"]
    if op == "text":
        text = req["text"]
        if not isinstance(text, str) or not 0 < len(text) <= 512 or any(ord(c) < 32 for c in text):
            raise ValueError("text")
        return ["type", "--clearmodifiers", "--delay", "3", "--", text]
    if op == "key":
        key = req["key"]
        if not re.fullmatch(
            r"(?:ctrl\+|shift\+)?(?:Tab|Return|BackSpace|Escape|Delete|Home|End|Left|Right|Up|Down|[a-z])",
            key,
        ):
            raise ValueError("key")
        return ["key", "--clearmodifiers", key]
    raise ValueError("operation")


def paste(text):
    # Avoid transient X keymap remaps for CJK. The clipboard is on the nested Xvfb only.
    import tkinter

    root = tkinter.Tk()
    root.withdraw()
    try:
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        title = subprocess.check_output(["/usr/bin/xdotool", "getwindowfocus", "getwindowname"], timeout=1)
        chord = "ctrl+shift+v" if title.strip() == b"Hive Desk Terminal" else "ctrl+v"
        subprocess.run(["/usr/bin/xdotool", "key", "--clearmodifiers", chord], check=True, timeout=1)
        root.after(300, root.quit)
        root.mainloop()
    finally:
        root.destroy()


def set_appearance(flags):
    if type(flags) is not int or flags not in range(8):
        return
    # One byte in the launcher's temporary directory, shared read-only with the guest.
    path = os.path.join(os.path.dirname(os.environ["XAUTHORITY"]), "appearance")
    fd = os.open(path, os.O_WRONLY | os.O_NOFOLLOW)
    try:
        os.write(fd, bytes([flags]))
    finally:
        os.close(fd)


def capture(mark=None):
    image = ImageGrab.grab(xdisplay=os.environ["DISPLAY"])
    if image.size != (960, 600):
        raise ValueError("display")
    if mark is not None:
        point(mark)
        x, y = mark["x"], mark["y"]
        pen = ImageDraw.Draw(image)
        for radius, color in [(18, "white"), (16, "#da3340")]:
            pen.ellipse((x - radius, y - radius, x + radius, y + radius), outline=color, width=3)
    stream = io.BytesIO()
    image.save(stream, format="PNG", compress_level=2)
    return base64.b64encode(stream.getvalue()).decode("ascii")


if __name__ == "__main__":
    appearance = None
    for line in sys.stdin:
        try:
            req = json.loads(line)
            if req["op"] == "frame":
                if req.get("appearance") is not None and req["appearance"] != appearance:
                    set_appearance(req.get("appearance"))
                    appearance = req["appearance"]
                    time.sleep(0.14)
                if req.get("hover") is not None:
                    subprocess.run(
                        ["/usr/bin/xdotool", *point(req["hover"])],
                        timeout=1,
                        check=True,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                result = {"png": capture(req.get("mark"))}
            else:
                args = input_args(req)
                if req["op"] == "text" and not req["text"].isascii():
                    paste(req["text"])
                else:
                    subprocess.run(
                        ["/usr/bin/xdotool", *args],
                        timeout=4,
                        check=True,
                        stdin=subprocess.DEVNULL,
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
                result = {"ok": True}
        except Exception:
            result = {"error": "display"}
        print(json.dumps(result), flush=True)
