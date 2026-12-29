"""Verify the in-app CU repair advice. No model traffic, inputs or grants."""
import os
from pathlib import Path
import sys

from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parent))
from team_smoke import Team, api, execute


class Availability(Team):
    def __init__(self, state):
        self.state = state

    def reply(self, req):
        return None

    def exercise(self, p, cdp, output):
        control = p.locator('.hv-computer')
        expect(control).to_contain_text('Off')
        control.click()
        toggle = p.get_by_label('Let Bots use the computer', exact=True).first
        toggle.click()
        for _ in range(80):
            p.wait_for_timeout(250)
            provider = api(p, 'state', since=0)['computer']['provider']
            if provider['state'] == self.state:
                break
        assert provider['state'] == self.state, provider['state']
        p.keyboard.press('Escape')
        p.wait_for_timeout(500)
        p.locator('.hv-tabs[data-placement=sidebar] [data-hive-pane=local]').click()
        p.locator('[data-hive-open=computer]').click()
        panel = p.locator('[data-hive-panel]')
        expect(panel).to_be_visible()
        if self.state == 'missing':
            expect(panel.locator('.hv-provider[role=status]')).to_contain_text('Hivebot-Native.cmd → I')
            expect(panel.locator('[data-ready=true]')).to_have_count(0)
        else:
            assert provider['name'] == 'cua-driver-native'
            expect(panel.locator('[data-ready=true]')).to_contain_text('Ready')
            expect(panel).not_to_contain_text('Driver missing')
        p.wait_for_timeout(800)
        p.screenshot(path=output/('cu-' + self.state + '.png'))
        panel.get_by_text('Permissions', exact=True).click()
        toggle.click()
        expect(control).to_contain_text('Off')
        print('PASS native member CU', self.state, 'and revoked', flush=True)


def hosted():
    if os.getenv('GITHUB_ACTIONS') != 'true' or os.getenv('HIVE_TEST_ENVIRONMENT') != 'github-hosted':
        raise RuntimeError('Only run in a disposable hosted job')
    from native import read, release, check_cu
    root = Path(os.environ['LOCALAPPDATA'])/'HivebotNative'
    app = release(root, read(root/'builds.json')['current'])
    module = '@deepseek-ai/dsh-experimental-computer-use-cua-driver-native'
    package = app/'node_modules'/module
    held = app/'fixture-held-cu'
    if held.exists() or package.resolve() != package.absolute():
        raise RuntimeError('Unexpected CI layout')
    package.rename(held)
    try:
        try:
            check_cu(app)
        except ValueError as error:
            assert module + '@0.2.2-rc.5' in str(error)
            print('PASS offline check identified the missing DSH experimental plugin', flush=True)
        else:
            raise AssertionError('Missing provider passed doctor')
        execute(Availability('missing'))
    finally:
        held.rename(package)
    check_cu(app)
    execute(Availability('ready'))


if __name__ == '__main__':
    if sys.platform == 'win32':
        hosted()
    else:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'work/p10-product-polish/quiet-replay'))
        from guard import verify
        verify()
        assert sys.argv[3] in ('missing', 'ready')
        execute(Availability(sys.argv[3]))
