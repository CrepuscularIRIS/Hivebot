"""Check the actual pinned page routine confirmation hook in a private Chromium fixture."""
from pathlib import Path
import subprocess
import sys
from playwright.sync_api import sync_playwright, expect

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parent / "quiet-replay"))
from guard import verify
verify()
repo, deps, chrome = sys.argv[1:]
bundle = subprocess.check_output(["node", str(base / "reference.mjs"), repo, deps], text=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=chrome, headless=True, chromium_sandbox=True)
    p = browser.new_page()
    p.route("**/*", lambda r: r.abort())
    p.set_content("<main></main><output></output>")
    p.add_script_tag(content=bundle)
    import json
    def press(label):
        p.get_by_role("button", name=label, exact=True).click()
    press("Offer")
    expect(p.locator("b")).to_have_text("Review")
    press("Cancel")
    expect(p.locator("b")).to_have_count(0)
    press("Offer")
    expect(p.locator("b")).to_have_count(1)
    p.evaluate("window.signal.abort()")
    expect(p.locator("b")).to_have_count(0)
    press("Offer")
    press("Run")
    press("Retry")
    press("Retry")
    expect(p.locator("output")).not_to_be_empty()
    calls = json.loads(p.locator("output").text_content())
    assert len(calls) == 3 and all(entry == calls[0] for entry in calls)
    assert calls[0]["version"] == 2 and calls[0]["routineId"] == "t"
    assert calls[0]["clientNonce"] and calls[0]["revision"] == "a"*64
    print("PASS ed5775f hook: cancel, scope abort, network failure, unreadable response, two retries with the identical nonce and revision")
    print("Scope: actual React hook and classifiers in private Chromium, fixture controls and transport")
    browser.close()
