"""Run in the private Xvfb pair only. The test URL is fulfilled in memory."""
import json
import os
from pathlib import Path
import subprocess
import sys
from PIL import ImageGrab
from playwright.sync_api import sync_playwright, expect

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'quiet-replay'))
from guard import verify
verify()
out=Path(sys.argv[1]).resolve()
out.mkdir()
os.environ['PLAYWRIGHT_BROWSERS_PATH']=sys.argv[2]
extension=(root.parents[1]/'integrations/rakazo/share-browser').resolve()
if Path('/opt/google/chrome/chrome-sandbox').exists():
    os.environ['CHROME_DEVEL_SANDBOX']='/opt/google/chrome/chrome-sandbox'
with sync_playwright() as pw:
    ctx=pw.chromium.launch_persistent_context(str(Path.home()/'test-user'),headless=False,
        chromium_sandbox=True,accept_downloads=True,viewport={'width':1024,'height':670},
        args=['--disable-gpu','--disable-extensions-except='+str(extension),'--load-extension='+str(extension)])
    try:
        if not ctx.service_workers:ctx.wait_for_event('serviceworker',timeout=9000)
        page=ctx.pages[0]
        page.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<p>Release notes</p>'))
        page.goto('https://example.test/read?internal=private#fragment')
        page.wait_for_timeout(700)
        page.locator('p').select_text()
        page.locator('p').click(button='right',position={'x':10,'y':7})
        page.wait_for_timeout(550)
        ImageGrab.grab(xdisplay=os.environ['DISPLAY']).save(out/'menu.png')
        with ctx.expect_page(timeout=5000) as popup:
            subprocess.run(['xdotool','key','End','Up','Return'],check=True)
        preview=popup.value
        field=preview.get_by_role('textbox')
        expect(field).to_have_value('Release notes\n\nhttps://example.test/read')
        preview.screenshot(path=out/'extension.png')
        with preview.expect_download() as download:
            preview.locator('#save').click()
        dst=out/'Hivebot.hiveshare'
        download.value.save_as(dst)
        assert json.loads(dst.read_bytes())=={'format':'hivebot-text-1','text':'Release notes\n\nhttps://example.test/read'}
        preview.reload()
        expect(preview.get_by_role('status')).to_contain_text('expired')
        expect(preview.locator('#save')).to_be_disabled()
        print('PASS Chromium',ctx.browser.version,'context menu, selected text, sanitized URL, file download, preview single-use')
    finally:
        ctx.close()
