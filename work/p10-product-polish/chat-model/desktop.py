"""Isolated CuaDriver + Electron, loopback model. See ../inbox/replay.sh."""
from pathlib import Path
import sys
from threading import local

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skip-image"))
from images_check import api, checked, click, cu, expect, h, row, send, record

original = h.desktop
previous = Path(sys.argv[4]).resolve(strict=True) if sys.argv[3] == "rollback" else None
alternate = "litellm/ui-alternate"
requests = []
initialized = False


auth = local()


class FixtureServer(cu.Model):
    def do_POST(self):
        # Only the two synthetic credentials of this temporary profile are expected.
        value = self.headers.get("Authorization")
        auth.matched = {"Bearer offline-fixture": "litellm",
                        "Bearer local-fixture-only": "keyless"}.get(value)
        super().do_POST()


def decide(body):
    if body.get("tools"):
        expected = "keyless" if body["model"] == "ui-locked" else "litellm"
        assert auth.matched == expected, "wrong fixture identity"
        requests.append((body.get("model"), body.get("reasoning_effort")))
    return record(body)


def request(p, prompt, model, effort=None):
    before = len(requests)
    send(p, prompt)
    result = requests[before:]
    print("Loopback received", prompt, result)
    assert result == [(model.split("/", 1)[1], effort)], result


def trigger(p):
    return p.locator(".hv-chat-model button.bt-model-trigger")


def choose(p, ref):
    click(p, trigger(p))
    p.locator(".bt-model-search-input").fill(ref.split("/", 1)[1])
    option = p.locator(f'.bt-model-menu [aria-description="{ref}"]')
    expect(option).to_be_visible()
    click(p, option)


def toggle(p, was):
    h.prefs(p, "General")
    switch = p.get_by_role("switch", name="Model in message box", exact=True)
    expect(switch).to_have_attribute("aria-checked", str(was).lower())
    p.wait_for_timeout(750)
    click(p, switch)
    expect(switch).to_have_attribute("aria-checked", str(not was).lower())
    if not was:
        h.shot(p, "settings")
    h.close(p)


def selected(p, model, effort=None):
    expect(trigger(p)).to_contain_text(model.split("/", 1)[1], timeout=12000)
    bots = {b["name"]: b for b in api(p, "state", since=0)["bots"]}
    assert bots["Lead"]["model"] == h.MODEL
    assert bots["Nova"]["model"] == model and bots["Nova"].get("effort") == effort


def keyless(p, configured):
    info = next(e for e in api(p, "providers")["providers"] if e["id"] == "keyless")
    assert info["key"]["configured"] is configured
    assert any(m["ref"] == "keyless/ui-locked" for m in info["models"]) is configured


def edit_key(p, remove=False):
    click(p, p.locator(".bt-pv-row-name").filter(has_text="Keyless replay"))
    field = p.locator('input[aria-label="API key"]')
    expect(field).to_be_visible()
    if remove:
        click(p, p.locator("button.bt-pv-link").filter(has_text="Remove").first)
    else:
        field.fill("local-fixture-only")
    click(p, p.locator(".bt-pv-savebar").get_by_role("button", name="Save", exact=True))
    p.wait_for_timeout(900)
    keyless(p, not remove)
    if not remove:
        click(p, p.locator(".bt-pv-sec-actions").get_by_role("button", name="Test", exact=True))
        expect(p.locator(".bt-pv-conn-status")).to_have_attribute("data-state", "ok", timeout=10000)
        h.shot(p, "connected")
        print("PASS native provider editor, saved local fixture and Test OK")
    h.close(p)
    if p.locator(".bt-settings-nav").is_visible():
        h.close(p)


def first(p, root):
    global initialized
    lead = api(p, "state", since=0)["bots"][0]["id"]
    api(p, "update-bot", id=lead, model=h.MODEL, name="Lead")
    api(p, "create-bot", name="Nova", role="Research", instructions="Reply briefly.", model=h.MODEL)
    bots = api(p, "state", since=0)["bots"]
    api(p, "create-room", name="Launch", members=[b["id"] for b in bots], admin=lead,
        greet=False, workDir=str(root))
    p.wait_for_timeout(1550)
    h.choose(p, mode="Light")
    click(p, row(p, "Nova"))
    expect(trigger(p)).to_have_count(0)
    request(p, "Baseline", h.MODEL)
    toggle(p, False)
    selected(p, h.MODEL)
    keyless(p, False)
    click(p, trigger(p))
    search = p.locator(".bt-model-search-input")
    search.fill("ui-locked")
    expect(p.locator(".bt-model-menu [role=menuitemradio]")).to_have_count(0)
    expect(p.locator(".bt-model-menu")).to_contain_text("No matching models")
    click(p, p.locator(".bt-model-menu").get_by_role("menuitem", name="Models and providers…"))
    expect(p.locator(".bt-settings-nav")).to_be_visible()
    p.wait_for_timeout(550)
    h.shot(p, "missing")
    edit_key(p)
    selected(p, h.MODEL)
    click(p, trigger(p))
    search.fill("ui-locked")
    locked = p.locator('.bt-model-menu [aria-description="keyless/ui-locked"]')
    expect(locked).to_be_visible()
    click(p, locked)
    selected(p, "keyless/ui-locked")
    request(p, "Local credential", "keyless/ui-locked")
    print("PASS missing route hidden, manage providers, simulated key, search, dispatch")
    choose(p, alternate)
    selected(p, alternate)
    if not p.locator(".bt-model-menu:visible").count():
        click(p, trigger(p))
    slider = p.locator(".bt-model-menu [role=slider]")
    expect(slider).to_be_visible()
    slider.press("End")
    expect(trigger(p)).to_contain_text("High")
    p.wait_for_timeout(500)
    h.shot(p, "thinking")
    h.close(p)
    selected(p, alternate, "high")
    request(p, "Use high", alternate, "high")
    click(p, row(p, "Launch"))
    expect(trigger(p)).to_have_count(0)
    click(p, p.locator(".bt-side").get_by_text("Lead", exact=True))
    expect(trigger(p)).to_contain_text("ui-replay")
    request(p, "Other bot", h.MODEL)
    click(p, row(p, "Nova"))
    selected(p, alternate, "high")
    h.choose(p, mode="Dark")
    initialized = True
    print("PASS off by default, native switch, DM selection, effort, room exclusion, other Bot")
    assert not cu.errors, cu.errors


def old(p, root):
    click(p, row(p, "Nova"))
    expect(trigger(p)).to_have_count(0)
    request(p, "Same home on previous build", alternate, "high")
    h.shot(p, "previous")
    print("PASS #127 uses saved Bot and effort without the composer picker")


def again(p, root):
    click(p, row(p, "Nova"))
    selected(p, alternate, "high")
    request(p, "Restored", alternate, "high")
    h.shot(p, "restored")
    choose(p, h.MODEL)
    selected(p, h.MODEL)
    keyless(p, True)
    h.prefs(p, "Models")
    edit_key(p, remove=True)
    click(p, trigger(p))
    p.locator(".bt-model-search-input").fill("ui-locked")
    expect(p.locator(".bt-model-menu")).to_contain_text("No matching models")
    h.shot(p, "cleared")
    h.close(p)
    selected(p, h.MODEL)
    print("PASS temporary key state survived restart, clear removes route, current Bot unchanged")
    toggle(p, True)
    expect(trigger(p)).to_have_count(0)
    request(p, "Reset", h.MODEL)
    assert not cu.errors, cu.errors
    print("PASS cold restart, change model clears level, off retains DM, no renderer errors")
    print("PASS each tool-capable request used the expected synthetic credential")


def switch(pw, home, run, **kwargs):
    assert home.name.startswith("hive-agent-")
    if not initialized:
        patch = home / ".ds-bot/profiles/ds-bot/cordis.patch.yml"
        data = patch.read_text()
        anchor = "            input: [text, image]\n"
        assert data.count(anchor) == 1
        server = data.split("baseURL: ", 1)[1].splitlines()[0]
        assert server.startswith("http://127.0.0.1:")
        patch.write_text(data.replace(anchor, anchor + """          - id: ui-alternate
            contextWindow: 1000000
            input: [text, image]
            reasoningEfforts: {low: low, medium: medium, high: high}
      keyless:
        apiKeyEnv: KEYLESS_API_KEY
        api: openai-completions
        baseURL: """ + server + """
        displayName: Keyless replay
        models:
          - id: ui-locked
            contextWindow: 1000000
            input: [text]
"""))
    elif previous:
        current = h.APP
        assert current != previous
        h.APP = previous
        try:
            original(pw, home, lambda p: checked(old)(p, home / "workspace/Hive Desk"), **kwargs)
        finally:
            h.APP = current
    original(pw, home, run, **kwargs)


if __name__ == "__main__":
    h.desktop = switch
    cu.Model = FixtureServer
    cu.decide = decide
    cu.exercise = checked(first)
    cu.restart = checked(again)
    cu.main()
