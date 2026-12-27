"""Only the OpenAI responder is scripted. The DS host, CU, prompts and files are real."""

import base64
import json
import os
from pathlib import Path
import re
import struct
import sys
from threading import Event
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rakazo"))
from replay_native import api, harness as h, expect

sys.path.insert(0, str(h.APP / "resources/app/src"))
import workspace

PREFIX = "cua_driver_native__"
PROMPTS = {
    "level": "Check the keyboard permission on Hive Desk.",
    "deny": "Request access to the Hive Desk window.",
    "create": "Add Ship demo to Hive Desk and export Markdown.",
    "pause": "Wait for handoff before exporting again.",
    "resume": "Read the current Hive Desk window after handoff.",
    "restart": "Confirm that the app still needs permission after restart.",
}
RESULTS = {}
PENDING = {}
waiting = Event()
proceed = Event()
errors = []
visual_test = None


def decide(body):
    tools = {x["function"]["name"] for x in body.get("tools", [])}
    if not tools:
        return None
    msg = body["messages"]
    last = msg[-1]
    prev = last
    image = False
    if last["role"] == "user":
        content = last["content"]
        text = (
            content
            if isinstance(content, str)
            else " ".join(x.get("text", "") for x in content)
        )
        case = next((k for k, v in PROMPTS.items() if v in text), None)
        if case:
            assert PREFIX + "list_windows" in tools
            return case, "list_windows", {}
        if "Attached image(s) from tool result:" not in text:
            return None
        image = True
        prev = msg[-2]
    if prev["role"] != "tool" or prev.get("tool_call_id") not in PENDING:
        return None
    case, name, args = PENDING.pop(prev["tool_call_id"])
    result = str(prev["content"])
    if image:
        url = next(x["image_url"]["url"] for x in content if x["type"] == "image_url")
        assert url.startswith("data:image/png;base64,")
        data = base64.b64decode(url.split(",", 1)[1], validate=True)
        assert data[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(
            ">II", data[16:24]
        ) == (960, 600)
        (h.OUT / (case + "-window.png")).write_bytes(data)
        result = "960x600 PNG"
    RESULTS.setdefault(case, []).append((name, result))
    print(case, name, re.sub(r"\d{5,}", "#", result[:175].replace("\n", " ")))
    if name == "list_windows":
        match = re.fullmatch(
            r'Found 1 windows:\s+\[xid=(\d+)\] pid=Some\((\d+)\) "Hive Desk" 960x600\+0\+0\s*',
            result,
        )
        assert match, "Unexpected X target"
        target = dict(window_id=int(match[1]), pid=int(match[2]))
        if case == "level":
            return (
                case,
                "type_text",
                dict(target, text="Refuse", delivery_mode="foreground"),
            )
        if case == "pause":
            waiting.set()
            assert proceed.wait(18)
            return (
                case,
                "hotkey",
                dict(target, keys=["ctrl", "s"], delivery_mode="foreground"),
            )
        return case, "get_window_state", target
    if case == "create":
        target = {k: args[k] for k in ("window_id", "pid")}
        if visual_test:
            step = visual_test.action(name, args, target, result, image)
            if step:
                return case, *step
        steps = {
            "get_window_state": ("click", dict(x=872, y=46)),
            "click": ("type_text", dict(text="Ship demo")),
            "type_text": ("press_key", dict(key="Return")),
            "press_key": ("hotkey", dict(keys=["ctrl", "s"])),
        }
        if name in steps:
            assert image or "delivery_mode=foreground" in result
            # Respect DS-Bot's three-second idle guard after the approval click.
            time.sleep(4.4 if image else 0.35)
            method, extra = steps[name]
            return case, method, dict(target, delivery_mode="foreground", **extra)
    return None


class Model(h.Replay):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        try:
            step = decide(body)
        except Exception as exc:
            errors.append(exc)
            raise
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        delta = {"role": "assistant"}
        if step:
            case, name, args = step
            key = "call_" + str(time.time_ns())
            PENDING[key] = step
            delta["tool_calls"] = [
                dict(
                    index=0,
                    id=key,
                    type="function",
                    function={"name": PREFIX + name, "arguments": json.dumps(args)},
                )
            ]
        else:
            delta["content"] = "Replay complete."
        for data, reason in [(delta, None), ({}, "tool_calls" if step else "stop")]:
            chunk = {
                "id": "chatcmpl-test",
                "model": "ui-replay",
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "choices": [{"index": 0, "delta": data, "finish_reason": reason}],
            }
            self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
        self.wfile.write(b"data: [DONE]\n\n")


def exercise(p, root):
    p.on("pageerror", lambda e: errors.append(e))

    def state():
        return api(p, "state", since=0)

    lead = state()["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    p.wait_for_timeout(1200)
    api(
        p,
        "create-bot",
        name="Scout",
        role="Research",
        instructions="Keep replies concise.",
        model=h.MODEL,
    )
    p.wait_for_timeout(1200)
    scout = next(b["id"] for b in state()["bots"] if b["name"] == "Scout")
    h.choose(p)
    btn = p.locator(".hv-computer")
    expect(btn).to_contain_text("Off")
    btn.click()
    p.get_by_label("Let Bots use the computer", exact=True).first.click()
    expect(btn).to_contain_text("Ready", timeout=12000)
    assert state()["computer"]["provider"]["name"] == "cua-driver-native"
    p.locator(".bt-set-row").filter(has_text="Scout").locator(".bt-level-pick").click()
    p.get_by_text("Foreground", exact=True).last.click()
    h.shot(p, "permissions")
    h.close(p)

    def check_roles():
        bots = state()["computer"]["bots"]
        assert bots[lead] == {"level": "background", "apps": {}}
        assert bots[scout] == {"level": "foreground", "apps": {}}

    def send(case):
        entry = p.locator(".dsb-composer textarea")
        entry.fill(PROMPTS[case])
        entry.press("Enter")

    def wait(condition):
        for _ in range(550 if visual_test else 185):
            if errors:
                raise errors[0]
            if condition():
                return
            p.wait_for_timeout(100)
        raise AssertionError((list(RESULTS), list(PENDING)))

    def done(case, marker):
        wait(lambda: len(RESULTS.get(case, [])) >= 2 and marker in RESULTS[case][-1][1])
        p.locator(".bt-typing").first.wait_for(state="hidden", timeout=12000)
        p.wait_for_timeout(500)

    def view(capture=None):
        row = p.locator(".bt-crun").last
        if row.get_attribute("open") is None:
            row.locator("summary").click()
        if capture:
            row.scroll_into_view_if_needed()
            if visual_test and capture == "timeline":
                visual_test.timeline(p, row)
            h.shot(p, capture)
        row.get_by_role("button", name="View live desktop").click()
        p.locator(".hv-screen").wait_for()
        expect(p.locator(".hv-lamp")).to_have_text("View only")

    def tasks():
        return json.loads((root / "board.json").read_text())["tasks"]

    def exports():
        return list(root.glob("Hive-*.md"))

    check_roles()
    expect(p.locator(".dsb-composer textarea")).to_have_attribute(
        "placeholder", "Message Lead"
    )
    send("level")
    done("level", "(foreground)")
    send("deny")
    p.get_by_text("Allow Lead to use Hive Desk?", exact=True).first.wait_for()
    h.shot(p, "denial")
    p.get_by_text("Deny", exact=True).first.click()
    done("deny", "did not allow")
    assert not tasks() and not exports() and not (h.OUT / "deny-window.png").exists()
    check_roles()
    print("PASS background refused foreground, app denial returned no image")

    p.locator(".bt-row").filter(has_text="Scout").first.click()
    send("create")
    p.get_by_text("Allow Scout to use Hive Desk?", exact=True).first.wait_for()
    view("timeline-pending")
    assert not (h.OUT / "create-window.png").exists()
    p.locator(".hv-x").click()
    expect(p.get_by_text("This time", exact=True).first).to_be_visible()
    h.shot(p, "approval")
    print("PASS pending request stays open after view-only preview")
    p.get_by_text("This time", exact=True).first.click()
    done("create", "ctrl+s")
    assert [k for k, _ in RESULTS["create"]] == [
        "list_windows",
        "get_window_state",
        *(visual_test.steps if visual_test else []),
        "click",
        "type_text",
        "press_key",
        "hotkey",
    ]
    assert (
        tasks() == [dict(title="Ship demo", date="", state=0)] and len(exports()) == 1
    )
    assert exports()[0].read_text().count("- [ ] Ship demo") == 1
    (h.OUT / "result.md").write_bytes(exports()[0].read_bytes())
    check_roles()
    print(
        "PASS approved Scout created one real task and one export without persistent app grants"
    )
    view("timeline")
    h.shot(p, "desktop")
    p.locator(".hv-x").click()
    send("pause")
    wait(waiting.is_set)
    view()
    p.locator(".hv-live .hv-primary").click()
    expect(p.locator(".hv-lamp")).to_have_text("You control")
    expect(btn).to_contain_text("Off")
    assert not state()["computer"]["enabled"]
    h.shot(p, "takeover")
    proceed.set()
    done("pause", "Computer use is off")
    assert RESULTS["pause"][-1][0] == "hotkey"
    print("PASS in-flight export refused while user controls the desk")
    assert len(exports()) == 1
    p.locator(".hv-live .hv-primary").click()
    expect(btn).to_contain_text("Ready", timeout=12000)
    p.locator(".hv-x").click()
    p.wait_for_timeout(900)
    send("resume")
    for _ in range(140):
        approve = p.get_by_text("This time", exact=True).first
        if approve.is_visible():
            print("Renewing this-session approval")
            approve.click()
        if len(RESULTS.get("resume", [])) >= 2:
            break
        p.wait_for_timeout(100)
    done("resume", "960x600 PNG")
    check_roles()
    assert len(exports()) == 1 and len(tasks()) == 1
    assert not errors and not PENDING
    h.shot(p, "resumed")
    print("PASS fresh window read after explicit release")


def restart(p, root):
    p.on("pageerror", lambda e: errors.append(e))
    expect(p.locator(".hv-computer")).to_contain_text("Ready", timeout=15000)
    state = api(p, "state", since=0)
    levels = {b["name"]: state["computer"]["bots"][b["id"]] for b in state["bots"]}
    assert levels == {
        "Lead": {"level": "background", "apps": {}},
        "Scout": {"level": "foreground", "apps": {}},
    }
    p.locator(".bt-row").filter(has_text="Scout").first.click()
    entry = p.locator(".dsb-composer textarea")
    entry.fill(PROMPTS["restart"])
    entry.press("Enter")
    p.get_by_text("Allow Scout to use Hive Desk?", exact=True).first.wait_for(
        timeout=15000
    )
    h.shot(p, "restart")
    p.get_by_text("Deny", exact=True).first.click()
    for _ in range(100):
        if len(RESULTS.get("restart", [])) == 2:
            break
        p.wait_for_timeout(100)
    assert "did not allow" in RESULTS["restart"][-1][1]
    assert not errors and not PENDING
    assert not (h.OUT / "restart-window.png").exists()
    assert len(list(root.glob("Hive-*.md"))) == 1
    assert json.loads((root / "board.json").read_text())["tasks"] == [
        dict(title="Ship demo", date="", state=0)
    ]
    print(
        "PASS desktop restart kept assigned levels and task, required fresh consent, denial prevented capture"
    )


def main(*, start_desk=True):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "quiet-replay"))
    from guard import verify

    verify()
    nested = os.environ["INNER"], os.environ["INNER_AUTH"]
    assert (
        re.fullmatch(r":\d+", nested[0])
        and nested[0] != os.environ["DISPLAY"]
        and all(
            s.startswith("/tmp/xvfb-run.")
            for s in (nested[1], os.environ["XAUTHORITY"])
        )
    )
    assert not any(h.OUT.glob("*.png")), "Use a clean evidence directory"
    app = h.APP / "resources/app"
    stamp = json.loads((app / "hive-engine.json").read_text())
    assert (
        stamp["dsh"] == "0.3.0-rc.5"
        and json.loads((app / "package.json").read_text())["version"] == "0.4.15"
    )
    print(
        "DS Bot 0.4.15, DSH",
        stamp["dsh"],
        "Node",
        stamp["node"],
        "Pstack",
        stamp["pstack"],
    )
    with (
        h.TemporaryDirectory(prefix="hive-agent-") as folder,
        h.sync_playwright() as pw,
        h.ThreadingHTTPServer(("127.0.0.1", 0), Model) as server,
    ):
        home = Path(folder)
        for d in ("run", "tmp"):
            (home / d).mkdir(mode=0o700)
        h.Thread(target=server.serve_forever, daemon=True).start()
        bot = home / ".ds-bot"
        profile = bot / "profiles/ds-bot"
        profile.mkdir(parents=True)
        (profile / "cordis.patch.yml").write_text(f"""- id: llm-pi-ai
  config:
    providers:
      litellm:
        apiKeyEnv: DSH_LITELLM_API_KEY
        api: openai-completions
        baseURL: http://{server.server_address[0]}:{server.server_port}/v1
        displayName: Local replay
        models:
          - id: ui-replay
            contextWindow: 1000000
            input: [text, image]
- id: agent-default-model
  config:
    provider: litellm
    model: ui-replay
""")
        with h.ZipFile(h.APP / "hivebot/downloads/hivebot-sand.zip") as archive:
            archive.extractall(bot / "ui-plugins")
        root = home / "workspace" / "Hive Desk"
        root.mkdir(parents=True, exist_ok=True)
        # A chat error card needs the Electron window, not a second application
        # inside Hive Desk. Keep both guarded X servers and omit the CU target.
        if not start_desk:
            print("Chat window only, no Hive Desk or CU target")
            try:
                h.desktop(pw, home, lambda p: exercise(p, root))
                h.desktop(pw, home, lambda p: restart(p, root))
            finally:
                server.shutdown()
            return
        style = Path(nested[1]).with_name("appearance")
        style.touch(mode=0o600, exist_ok=False)
        env = dict(
            HOME=str(home),
            DISPLAY=nested[0],
            XAUTHORITY=nested[1],
            PATH="/usr/bin:/bin",
        )
        desk = workspace.start_desk(h.APP, root, nested[0], env, style)
        try:
            workspace.register_window(desk, env)
            print("Desk registered")
            h.desktop(pw, home, lambda p: exercise(p, root), nested=nested)
            h.desktop(pw, home, lambda p: restart(p, root), nested=nested)
        finally:
            desk.terminate()
            desk.wait(timeout=5)
            style.unlink()
            server.shutdown()


if __name__ == "__main__":
    main()
