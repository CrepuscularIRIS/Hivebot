"""Exercise the upstream collection calendar with isolated Chromium and local fixtures."""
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
    days = p.locator("div.grid.divide-x > div")
    expect(days).to_have_count(42)
    items = days.get_by_role("button")
    expect(items).to_have_text(["Review 0", "Review 1", "Review 2"])
    expect(days.get_by_text("+2", exact=True)).to_be_visible()
    items.last.click()
    expect(p.locator("output")).to_have_text("Review 2")
    for _ in range(2):
        p.get_by_role("button", name="Next month").click()
    expect(items).to_have_count(0)
    p.get_by_role("button", name="Today").click()
    expect(items).to_have_count(3)
    print("PASS ed5775f CollectionCalendarView in isolated Chromium, 42 days, 3 visible and +2, record click, next months and Today")
    print("Fixture: React component, local records, substitute shell controls, icons and labels. No CSS or service comparison.")
    browser.close()
