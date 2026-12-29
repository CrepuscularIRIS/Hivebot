"""Optional Linux replay for the pinned public Rakazo text skill.

bash work/p10-product-polish/quiet-replay/run.sh python -IB \
  work/p10-product-polish/windows-native/parallel/public_market.py OUT /path/to/desktop/dsbot --public
"""
from hashlib import sha256
from http.server import BaseHTTPRequestHandler
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PIN = 'ed5775f18219387c9f31d97cae4e241a1c96ea2e'
SOURCE = 'https://github.com/elie222/rakazo@' + PIN + '#examples/plugins/hello-world'
SKILL = 'say-hello'
# Recomputed from Native's offline plugin.json and SKILL.md plus the empty
# README.md listing that Rakazo's GitHub loader includes in the directory digest.
DIGEST = 'sha256:1f2f16f3a623861a565724e7f7b5a3b628ad13a018c2a4081792f4a587ed0ed0'
BODY = '618dd60f45d63898e0f7cda1e77e0cb5d448b06171dc19b1f878c1b4eb3de30e'


class NoModel(BaseHTTPRequestHandler):
    def do_POST(self):
        self.server.scenario.model_attempt = True
        self.send_error(403)


def main():
    if '--public' not in sys.argv[1:]:
        print('SKIP public GitHub replay requires --public')
        return
    if (len(sys.argv) != 4 or sys.argv[3] != '--public' or sys.platform != 'linux'
            or sys.flags.optimize or not sys.flags.isolated):
        raise SystemExit('Use quiet-replay/run.sh python -IB public_market.py OUT EXE --public')
    sys.path.insert(0, str(HERE.parents[1]/'quiet-replay'))
    from guard import verify
    verify()
    sys.path.insert(0, str(HERE.parents[3]/'integrations/windows-native'))
    from team_smoke import Team, api, execute
    from playwright.sync_api import expect

    class PublicMarket(Team):
        model_attempt = False

        def prepare(self, home, env):
            super().prepare(home, env)
            # Use Native's seeding guard to hold the automatic Chief greeting.
            # The only configured provider is a loopback listener that refuses POST.
            env['HIVE_PROVISION'] = '1'

        def stopped(self):
            assert not self.model_attempt
            print('PASS no model requests during this replay', flush=True)

        def exercise(self, p, cdp, output):
            def check(installed, assigned=None):
                state = api(p, 'state', since=0)
                assert not self.model_attempt
                items = [c for c in state['capabilities'] if c.get('hivePackage') or c['name'] == SKILL]
                if installed:
                    item, = items
                    assert item['name'] == SKILL and item['kind'] == 'skill'
                    assert item['hivePackage']['sha'] == PIN and item['hivePackage']['digest'] == DIGEST
                    assert sha256(item['content'].strip().encode()).hexdigest() == BODY
                else:
                    assert not items
                assert {b['name'] for b in state['bots'] if SKILL in
                        b.get('capabilities', []) + b.get('packs', [])} == ({assigned} if assigned else set())

            def market():
                p.locator('.bt-account').first.click()
                p.locator('.bt-menu').get_by_text('Settings', exact=True).click()
                p.locator('.bt-settings-nav').get_by_text('Plugins', exact=True).click()
                p.get_by_text('Plugin marketplace', exact=True).first.click()
                expect(box.locator('.bt-plg-tile')).to_have_count(4, timeout=15000)

            def preview(response):
                req = response.request
                if req.method != 'POST' or not req.url.endswith('/api/bot'):
                    return False
                data = req.post_data_json
                return (data.get('endpoint') == 'hive-market' and data.get('payload') ==
                        dict(op='preview', source=SOURCE, online=True))

            skip = p.locator('.bt-tour-layer .bt-tour-skip')
            p.add_locator_handler(skip, lambda: skip.click(), times=1)
            box = p.locator('.hv-market')
            api(p, 'create-bot', name='Tester', role='No messages', model='litellm/ui-replay', greet=False)
            market()
            check(False)
            box.get_by_label('Repository URL', exact=True).fill(SOURCE)
            with p.expect_response(preview, timeout=60000) as request:
                box.locator('form').get_by_role('button', name='Preview', exact=True).click()
            data = request.value.json()['value']
            assert data['ok'], data.get('reason')
            result = data['preview']
            assert result['sha'] == PIN and result['fetchSource'] == SOURCE
            assert result['digest'] == DIGEST and not result['skipped']
            part, = result['components']
            assert part['name'] == SKILL and part['part'] == 'skills' and part['files'] == []
            expect(box.locator('.hv-market-source')).to_contain_text(PIN)
            expect(box.locator('.hv-market-item')).to_contain_text(SKILL)
            expect(box.get_by_label('Skills', exact=True)).to_be_checked()
            expect(box.get_by_label('MCP connector', exact=True)).to_have_count(0)
            check(False)
            p.screenshot(path=output/'public-preview.png')
            print('PASS GitHub preview only', SOURCE, DIGEST, 'one text skill, no files or connector', flush=True)

            box.get_by_role('button', name='Install', exact=True).click()
            expect(box).to_contain_text('Saved to Shared capabilities')
            check(True)
            p.screenshot(path=output/'public-installed.png')
            print('PASS say-hello text matches offline sample, unassigned after import', flush=True)
            box.get_by_label('Choose a Bot').click()
            p.get_by_role('option', name='Tester', exact=True).click()
            box.get_by_role('button', name='Review access').click()
            row = p.locator('.bt-bs-row').filter(has=p.get_by_text(SKILL, exact=True))
            expect(row).to_be_visible()
            check(True)
            for label, member in [('In catalog', 'Tester'), ('Off', None)]:
                toggle = row.get_by_role('button', name=label, exact=True)
                toggle.click()
                expect(toggle).to_have_attribute('aria-pressed', 'true')
                check(True, member)
                row.scroll_into_view_if_needed()
                p.screenshot(path=output/('public-granted.png' if member else 'public-revoked.png'))
                print('PASS Tester', label, 'verified in host state', flush=True)
            p.locator('.bt-settings-close').click()
            market()
            box.get_by_role('button', name='Installed · 1', exact=True).click()
            box.get_by_role('button', name='Remove', exact=True).click()
            check(True)
            box.get_by_role('button', name='Confirm removal', exact=True).click()
            expect(box).to_contain_text('Removed from Shared capabilities')
            check(False)
            p.screenshot(path=output/'public-removed.png')
            print('PASS confirmation removed skill and references', flush=True)

    execute(PublicMarket(), NoModel)


if __name__ == '__main__':
    main()
