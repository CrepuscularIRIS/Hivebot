"""Offline contract tests. Run with python integrations/rakazo/engine03_test.py."""
from pathlib import Path
import json
import re
import tempfile
import unittest
from unittest.mock import patch

import engine03


class EngineMigration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root/'clone'
        self.desktop = self.root/'user'
        self.original = self.desktop/'resources/app/node_modules/ds-bot/src/host'
        self.host = self.source/'ds-bot/src/host'
        for folder in (self.original, self.host):
            folder.mkdir(parents=True)
            for name in ('goals.js', 'tasks.js'):
                (folder/name).write_text('upstream')

    def test_clean_desktop_has_no_flow_or_personal_configuration(self):
        (self.original/'project-builds.mjs').write_text('private grant')
        engine03.preserve_flow(self.source, self.desktop)
        self.assertEqual(sorted(p.name for p in self.host.iterdir()), ['goals.js', 'tasks.js'])

    def test_missing_or_unrecognized_flow_stops_before_overwriting(self):
        (self.original/'tasks.js').write_text("import './pstack-flow.mjs'")
        for missing in (True, False):
            if not missing:
                (self.original/'pstack-flow.mjs').write_text('other version')
            with self.assertRaisesRegex(ValueError, 'Pstack'):
                engine03.preserve_flow(self.source, self.desktop)
            self.assertEqual((self.host/'tasks.js').read_text(), 'upstream')

    def test_only_pinned_flow_files_survive(self):
        for name in engine03.PSTACK:
            (self.original/name).write_text('flow ' + name)
        (self.original/'team.json').write_text('private team')
        (self.original/'tools.js').write_text('unrelated customization')
        pins = {name: engine03.digest(self.original/name) for name in engine03.PSTACK}
        with patch.object(engine03, 'PSTACK', pins):
            engine03.preserve_flow(self.source, self.desktop)
        self.assertEqual({p.name: engine03.digest(p) for p in self.host.iterdir()}, pins)

    def test_linux_production_detects_drift_outside_the_entry_point(self):
        scope = self.root/'@deepseek-ai'
        lock = self.root/'lock'
        lock.write_text(json.dumps({'packages': {
            'node_modules/@deepseek-ai/dsh': {},
            'node_modules/@deepseek-ai/dsh-tool-web': {},
            'node_modules/@deepseek-ai/dsh-cua-macos': {'optional': True, 'os': ['darwin']},
            'node_modules/@deepseek-ai/dsh-agent-loop-testkit': {'dev': True},
        }}))
        for name in ('dsh', 'dsh-tool-web'):
            (scope/name).mkdir(parents=True)
            (scope/name/'package.json').write_text(json.dumps({
                'version': engine03.VERSION, 'name': '@deepseek-ai/' + name}))
        engine03.verify_runtime(self.root, lock)
        (scope/'dsh-extra').mkdir()
        with self.assertRaisesRegex(ValueError, 'package set'):
            engine03.verify_runtime(self.root, lock)
        (scope/'dsh-extra').rmdir()
        (scope/'dsh-tool-web'/'package.json').write_text('{"version":"old"}')
        with self.assertRaisesRegex(ValueError, 'dsh-tool-web'):
            engine03.verify_runtime(self.root, lock)

    def test_lock_contains_one_engine_and_pinned_registry_artifacts(self):
        pkgs = json.loads((engine03.HERE/'engine03/package-lock.json').read_text(encoding='utf8'))['packages']
        dsh = {k: p['version'] for k, p in pkgs.items()
               if re.search(r'/@deepseek-ai/dsh[^/]*$', k)}
        self.assertEqual(set(dsh.values()), {engine03.VERSION})
        for expected in ('dsh', 'dsh-tool-document', 'dsh-host-authentication-token',
                         'dsh-tool-registry-native', 'dsh-tool-registry-ptc'):
            self.assertIn('node_modules/@deepseek-ai/' + expected, dsh)
        for key, package in pkgs.items():
            # npm's local ds-bot peer metadata can remain stale even after all
            # registry tarballs change. Check the edges as well as the nodes.
            for field in ('dependencies', 'devDependencies', 'optionalDependencies', 'peerDependencies'):
                for name, version in package.get(field, {}).items():
                    if name.startswith('@deepseek-ai/dsh'):
                        self.assertEqual(version, engine03.VERSION, (key, field, name))
            if key in dsh:
                name = key.split('/')[-1]
                url = f'https://registry.npmjs.org/@deepseek-ai/{name}/-/{name}-{engine03.VERSION}.tgz'
                self.assertEqual(package['resolved'], url, key)
            if key not in ('', 'engine', 'node_modules/ds-bot', 'node_modules/dsbot-engine'):
                self.assertTrue(package['resolved'].startswith('https://registry.npmjs.org/'), key)
                self.assertTrue(package['integrity'], key)


if __name__ == '__main__':
    unittest.main()
