"""Exercise only an approved, private GTK test window on the nested Xvfb screen."""
from hashlib import sha256
from pathlib import Path
import sys
import time

mode = sys.argv.pop()
assert mode in {"click", "bring_to_front", "before-click", "before-bring_to_front"}
baseline = mode.startswith("before-")
method = mode.removeprefix("before-")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "agent-cu"))
import agent

frames = []
steps = []
complete = False


def action(name, args, target, result, image):
    global complete
    if complete:
        return None
    if name == "get_window_state":
        assert image and result == "960x600 PNG"
        frames.append(sha256((agent.h.OUT / "create-window.png").read_bytes()).digest())
        assert len(set(frames)) == 1, "The test window changed"
        if len(frames) == 5:
            assert baseline
            complete = True
            print("BASELINE four identical actions delivered, five identical frames")
            return "click", dict(target, x=872, y=46, delivery_mode="foreground")
        time.sleep(4.4 if len(frames) == 1 else 0.3)
        steps.append(method)
        return method, (dict(target, x=490, y=400, delivery_mode="foreground") if method == "click" else target)

    assert name == method
    if method == "click":
        assert (args["x"], args["y"]) == (490, 400)
    if len(frames) == 4 and not baseline:
        assert result.startswith("Error: Three identical actions left the window unchanged.")
        complete = True
        print("PASS fourth", method, "blocked after three unchanged actions, changing target")
        return "click", dict(target, x=872, y=46, delivery_mode="foreground")
    assert ("Clicked at" if method == "click" else "Brought window") in result
    time.sleep(0.4)
    steps.append("get_window_state")
    return "get_window_state", target


def timeline(p, row):
    assert complete and len(frames) == (5 if baseline else 4)
    stopped = row.locator(".bt-crun-step").filter(has_text="Three identical actions")
    agent.expect(stopped).to_have_count(0 if baseline else 1)
    if not baseline:
        agent.expect(stopped.locator(".bt-cstep-err")).to_have_text("Stopped")
        stopped.scroll_into_view_if_needed()
        agent.h.shot(p, "stopped")
        print("PASS stopped reason visible, one delivery, no repeated export")


agent.visual_test = sys.modules[__name__]
agent.main()
