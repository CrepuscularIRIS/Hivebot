"""Exercise the pinned Rakazo tool disclosure without a remote account."""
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
    for width in (1440,390):
        p=browser.new_page(viewport={"width":width,"height":844})
        p.route("**/*",lambda route:route.abort())
        p.set_content("<main></main>")
        p.add_script_tag(content=bundle)
        p.evaluate("renderPhase(true)")
        btn=p.get_by_role("button")
        expect(btn).to_have_attribute("aria-expanded","true")
        expect(btn).to_contain_text("8 tools")
        expect(p.get_by_test_id("tool-rows-hidden")).to_have_text("+2 earlier steps")
        expect(p.get_by_title("Open calendar")).to_have_count(0)
        btn.click()
        p.evaluate("renderPhase(true)")
        expect(btn).to_have_attribute("aria-expanded","false")
        btn.click()
        p.evaluate("renderPhase(false)")
        expect(btn).to_have_attribute("aria-expanded","false")
        expect(btn).to_contain_text("12s")
        btn.press("Enter")
        expect(p.get_by_title("Open calendar")).to_be_visible()
        expect(p.get_by_test_id("tool-step-note")).to_have_text("Anna is free all Tuesday afternoon.")
        print("PASS Rakazo React + Base UI",width,"live 8 / 6 visible, manual choice retained, closed on completion, 12s, keyboard, note")
        p.close()
    browser.close()
