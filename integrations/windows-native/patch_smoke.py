"""Real pnpm + DSH update/restore, against inert bundles on an ephemeral localhost registry."""
import base64
import hashlib
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import tarfile
from threading import Thread

from playwright.sync_api import expect
sys.path.insert(0, str(Path(__file__).resolve().parent))
from team_smoke import Team, api, execute

PKG = 'hive-patch-fixture'
PLUGIN = 'dsh:' + PKG


def bundle(version, origin):
    # No JavaScript, dependencies, lifecycle scripts or privileges. For the failed
    # update DSH must detect that the tarball lacks the advertised bundle.
    metadata = dict(name=PKG, version=version, description='Local test bundle',
                    dsh=dict(bundle=dict(patch='./cordis.patch.yml')))
    manifest = metadata.copy()
    if version == '1.0.1':
        del manifest['dsh']
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode='w:gz') as archive:
        for name, raw in [('package.json', json.dumps(manifest).encode()), ('cordis.patch.yml', b'[]\n')]:
            info = tarfile.TarInfo('package/' + name)
            info.size = len(raw)
            archive.addfile(info, io.BytesIO(raw))
    data = stream.getvalue()
    integrity = 'sha512-' + base64.b64encode(hashlib.sha512(data).digest()).decode('ascii')
    metadata['dist'] = dict(integrity=integrity, tarball=f'{origin}/{PKG}/-/{version}.tgz')
    return metadata, data


class Registry(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        published = self.server.published
        if self.path == '/' + PKG:
            versions = {v: item[0] for v, item in published.items()}
            data = json.dumps({'name': PKG, 'dist-tags': {'latest': '1.1.0'}, 'versions': versions}).encode()
            mime = 'application/json'
        else:
            version = next((v for v in published if self.path == f'/{PKG}/-/{v}.tgz'), None)
            if version is None:
                return self.send_error(404)
            self.server.downloads.append(version)
            data = published[version][1]
            mime = 'application/octet-stream'
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(data)


def settings(p):
    skip = p.locator('.bt-tour-layer .bt-tour-skip')
    p.add_locator_handler(skip, lambda: skip.click(), times=1)
    p.locator('.bt-account').first.click()
    p.locator('.bt-menu').get_by_text('Settings', exact=True).click()
    p.locator('.bt-settings-nav').get_by_text('Plugins', exact=True).click()


def details(p):
    p.locator('.bt-plg-summary').first.click()
    p.get_by_text(PKG, exact=True).first.click()
    switch = p.get_by_role('switch', name='Automatic patch updates')
    expect(switch).to_have_attribute('aria-checked', 'false')
    return switch


def endpoint(name):
    def match(response):
        request = response.request
        return (request.url.endswith('/api/bot') and request.method == 'POST' and
                request.post_data_json.get('endpoint') == name)
    return match


class Update(Team):
    def prepare(self, home, env):
        super().prepare(home, env)
        self.profile = home/'data/profiles/ds-bot'
        self.store = home/'data/bot/state.json'
        self.module = self.profile/'node_modules'/PKG/'package.json'
        with (self.profile/'cordis.patch.yml').open('a', encoding='utf8') as patch:
            patch.write(f'- id: plugin-manager\n  config:\n    registry: {self.origin}\n    fallbackRegistries: []\n')
        (self.profile/'.npmrc').write_text('registry='+self.origin+'/\nfetch-retries=0\n', encoding='utf8')

    def verify(self, p, version):
        rows = api(p, 'plugins-list')['plugins']
        row = next((item for item in rows if item['id'] == PLUGIN), None)
        if version is None:
            assert not self.module.exists() and not (row and row['installed'])
        else:
            assert row and row['installed'] and row['version'] == version and row['updatable']
            assert not any(row.get(field) for field in ('enabled','desired','active','error','restartReason'))
            manifest = json.loads(self.module.read_text('utf8'))
            assert manifest['version'] == version and manifest['name'] == PKG and 'dsh' in manifest
        state = json.loads(self.store.read_text('utf8'))
        assert PLUGIN not in state.get('plugins', {}).get('consent', {})
        assert not any(PKG in json.dumps(bot) for bot in api(p,'state',since=0)['bots'])
        assert '1.1.0' not in self.registry.downloads

    def exercise(self, p, cdp, output):
        settings(p)
        p.get_by_role('button', name='Add plugin', exact=True).first.click()
        field = p.get_by_label('Package or repository')
        toggle = p.get_by_role('switch', name='Enable after installation')
        expect(toggle).to_be_disabled()
        field.fill(PKG+'@1.0.1')
        toggle.click()
        expect(toggle).to_have_attribute('aria-checked','true')
        field.fill(PKG+'@1.0.0')
        expect(toggle).to_have_attribute('aria-checked','false')
        toggle.click()
        form = p.locator('.bt-plg-form')
        form.get_by_role('button', name='Browser slot', exact=True).click()
        expect(toggle).to_have_attribute('aria-checked','false')
        form.get_by_role('button', name='General plugin', exact=True).click()
        expect(toggle).to_have_attribute('aria-checked','false')
        print('PASS changing a package or browser slot resets install activation', flush=True)
        toggle.scroll_into_view_if_needed()
        p.screenshot(path=output/'patch-install.png')
        with p.expect_response(endpoint('plugins-install'), timeout=120000) as response:
            p.locator('.bt-plg-form').get_by_role('button', name='Install', exact=True).click()
        assert response.value.json()['ok'], 'installation failed'
        expect(p.get_by_label('Package or repository')).to_have_value('')
        p.locator('.bt-plg-sub-head').get_by_role('button', name='Back').click()
        self.verify(p, '1.0.0')
        switch = details(p)
        status = p.locator('[data-hive-patch] [role=status]')
        manual = p.get_by_role('button', name='Update', exact=True)
        expect(manual).to_be_enabled()
        print('PASS real DSH disabled install, registry update and optional switch visible', flush=True)

        def patch():
            with p.expect_response(endpoint('plugins-update'), timeout=120000) as response:
                switch.click()
                expect(manual).to_be_disabled(timeout=10000)
            result = response.value.json()
            expect(manual).to_be_enabled(timeout=20000)
            return result

        failed = patch()
        assert not failed['ok'] and 'Previous version verified' in failed['error']['message']
        assert '1.0.1' in self.registry.downloads
        self.verify(p, '1.0.0')
        expect(switch).to_have_attribute('aria-checked','false')
        expect(status).to_contain_text('v1.0.0 is still installed and disabled')
        p.screenshot(path=output/'patch-recovered.png')
        print('PASS malformed 1.0.1 downloaded and rejected, UI and disk retained 1.0.0, no consent', flush=True)

        self.registry.published = {**self.registry.published, '1.0.2': bundle('1.0.2',self.origin)}
        success = patch()
        assert success['ok'], 'retry did not succeed'
        print('PASS update application', success['value']['result']['result']['application'], flush=True)
        self.verify(p, '1.0.2')
        assert '1.0.2' in self.registry.downloads
        expect(switch).to_have_attribute('aria-checked','false')
        expect(status).to_contain_text('Updated v1.0.0 → v1.0.2')
        expect(p.locator('.bt-plg-detail-meta')).to_contain_text('1.0.2')
        p.screenshot(path=output/'patch-applied.png')
        print('PASS retry installed 1.0.2 disabled, skipped newer 1.1.0 and granted nothing', flush=True)
        assert patch()['value']['unchanged']
        expect(status).to_contain_text('No compatible patch')
        expect(switch).to_have_attribute('aria-checked','true')
        switch.click()
        expect(switch).to_have_attribute('aria-checked','false')
        print('PASS no compatible version retained hourly mode until manually switched off', flush=True)

    def after_restart(self, p, cdp, output):
        self.verify(p,'1.0.2')
        settings(p)
        details(p)
        expect(p.locator('.bt-plg-detail-meta')).to_contain_text('1.0.2')
        p.get_by_role('button', name='Remove',exact=True).click()
        with p.expect_response(endpoint('plugins-remove'), timeout=90000) as response:
            p.get_by_role('button', name='Confirm remove',exact=True).click()
        assert response.value.json()['ok']
        self.verify(p, None)
        print('PASS restart retained 1.0.2 disabled and automatic updates off, removal verified', flush=True)


if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1',0),Registry) as registry:
        test = Update()
        test.origin = f'http://127.0.0.1:{registry.server_port}'
        test.registry = registry
        registry.downloads = []
        registry.published = {v: bundle(v,test.origin) for v in ('1.0.0','1.0.1','1.1.0')}
        Thread(target=registry.serve_forever, daemon=True).start()
        try:
            execute(test)
        finally:
            registry.shutdown()
