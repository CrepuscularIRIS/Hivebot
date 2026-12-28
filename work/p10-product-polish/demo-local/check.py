"""Check the local screenshot walkthrough in a fresh, offline Chrome profile."""

from pathlib import Path
import sys
from playwright.sync_api import sync_playwright

site = Path(__file__).with_name("index.html").resolve()
output = Path(sys.argv[1])
output.mkdir()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome", chromium_sandbox=True)
    for width, height in [(1366, 768), (390, 844)]:
        p = browser.new_page(offline=True, viewport=dict(width=width, height=height))
        problems = []
        p.on("pageerror", lambda e: problems.append(e))
        p.on("requestfailed", lambda request: problems.append(request.url))
        p.goto(site.as_uri())
        assert p.locator("#back").is_disabled()
        assert p.locator("nav button").count() == 16
        for i in range(16):
            assert (
                p.locator("nav button").nth(i).get_attribute("aria-current") == "step"
            )
            p.locator("#shot").evaluate("(el)=>el.decode()")
            assert p.locator("#shot").evaluate(
                "el=>el.naturalWidth>=1024 && el.naturalHeight>=670"
            )
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            if i in (4, 7, 10, 11, 13, 15):
                p.screenshot(
                    path=output / f"readout-{width}-{i + 1}.png", full_page=True
                )
            p.keyboard.press("ArrowRight")
        p.locator("#next").click()
        assert p.locator("#back").is_disabled()
        p.locator("nav button").nth(8).click()
        p.keyboard.press("ArrowLeft")
        assert p.locator("h1").inner_text() == "先征求授权"
        assert not problems, problems
        print(
            "PASS",
            width,
            height,
            "16 local screenshots, keyboard and buttons, no overflow",
        )
        p.close()
    browser.close()
