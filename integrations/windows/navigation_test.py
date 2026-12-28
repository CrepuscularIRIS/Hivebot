import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from navigation import verify


class Navigation(unittest.TestCase):
    def test_active_entry_and_bridge(self):
        with TemporaryDirectory() as root:
            install = Path(root)
            app = install/'resources/app'
            dist = app/'ui/dist'
            assets = dist/'assets'
            src = app/'src'
            assets.mkdir(parents=True)
            src.mkdir()
            (src/'main.mjs').write_text('--hive-local hive:link hive:revision --hive-spaces hive:team-questions ./team-session.mjs')
            (src/'preload.cjs').write_text('hive:local onLocalLink hive:dismiss hive:spaces hive:team-questions')
            (src/'spaces.mjs').write_text('spaceControls ./desktop-links.mjs')
            (src/'hive_spaces.py').write_text('HIVE_SPACE_SESSION --open-link')
            (src/'desktop-links.mjs').write_text('inboxForLinks')
            (src/'desktop-recovery.mjs').write_text('link.sock')
            (install/'launch').mkdir()
            (install/'launch/start.sh').write_text('hive_spaces.py')
            (src/'release-check.mjs').write_text('hivebot-local')
            (src/'hive-local.mjs').write_text('HIVE_CU_DISPLAY')
            (assets/'index-new.js').write_text('data-hive-nav local-3 data-hive-pane')
            (assets/'index-old.js').write_text('data-hive-nav local-2 data-hive-pane')
            html = dist/'index.html'
            html.write_text('<script type="module" src="./assets/index-old.js"></script>')
            with self.assertRaises(ValueError):
                verify(install)
            html.write_text('<script type="module" src="./assets/index-new.js"></script>')
            with self.assertRaises(ValueError):
                verify(install)  # Older Local 3 has navigation but no spaces or usage filters.
            (assets/'index-new.js').write_text('data-hive-nav local-4 data-hive-pane hv-space-trigger hv-usage-controls')
            with self.assertRaises(ValueError):
                verify(install)  # Current sidebar but no lazy settings entry.
            (assets/'index-new.js').write_text(
                'data-hive-nav local-4 data-hive-pane hv-space-trigger hv-local-link hv-side-link hv-usage-controls hv-dictation-hint '
                'import("./computer-abc_1-23.js"); import("./settings-pages-lazy-12345678.js"); import(`./settings-abc_1-23.js`)')
            settings='hv-org-tabs hv-org-usage teamQuestions hv-vault-item hv-audit-event hv-template-library hv-team-entry hv-account-panel hv-sharing hv-referral hv-team-feedback hv-team-mail'
            (assets/'settings-obsolete.js').write_text(settings)
            active=assets/'settings-abc_1-23.js'
            active.write_text('hv-org-tabs hv-org-usage teamQuestions')
            with self.assertRaisesRegex(ValueError,'organization settings'):
                verify(install)
            active.write_text(settings)
            (assets/'computer-obsolete.js').write_text('hive-point-shortcut')
            desk = assets/'computer-abc_1-23.js'
            desk.write_text('outdated')
            with self.assertRaisesRegex(ValueError, 'shortcut settings'):
                verify(install)
            desk.write_text('hive-point-shortcut')
            (assets/'settings-pages-lazy-12345678.js').write_text('import("./services-settings-a1234567.js")')
            (assets/'services-settings-obsolete.js').write_text('Hold to dictate')
            voice=assets/'services-settings-a1234567.js'
            voice.write_text('legacy')
            with self.assertRaisesRegex(ValueError,'dictation controls'):
                verify(install)
            voice.write_text('Hold to dictate')
            (src/'team-session.mjs').write_text('./team-organization.mjs ./team-templates.mjs /api/auth/request-password-reset ./team-account.mjs ./team-consent.mjs ./team-referral.mjs ./team-feedback.mjs ./team-mail.mjs')
            (src/'team-referral.mjs').write_text('billing/claimReferral')
            (src/'team-mail.mjs').write_text('/rpc/mail/')
            (src/'mail-addresses.mjs').write_text('recipientList')
            (src/'team-feedback.mjs').write_text('feedback/submit')
            (src/'team-consent.mjs').write_text('AiConsentStatusSchema')
            bridge=src/'team-organization.mjs'
            bridge.write_text('api.setPolicy')
            with self.assertRaisesRegex(ValueError,'desktop bridge'):
                verify(install)
            bridge.write_text('api.setPolicy missingTokens ./team-vault.mjs ./team-audit.mjs')
            with self.assertRaises(FileNotFoundError):
                verify(install)
            (src/'team-vault.mjs').write_text('expectedBotIds api.revokeSession')
            with self.assertRaises(FileNotFoundError):
                verify(install)
            (src/'team-audit.mjs').write_text('/rpc/audit/events')
            with self.assertRaises(FileNotFoundError):
                verify(install)
            (src/'team-templates.mjs').write_text('bots/shareTemplate')
            with self.assertRaises(FileNotFoundError):
                verify(install)
            (src/'team-account.mjs').write_text('export/accountToken')
            with self.assertRaisesRegex(ValueError,"archive reader"):
                verify(install)
            reader=app/"node_modules/yauzl/index.js"
            reader.parent.mkdir(parents=True)
            reader.write_text("fixture")
            host = app/'node_modules/ds-bot/src/host'
            (host/'connectors').mkdir(parents=True)
            (host/'secrets.js').write_text('body.createOnly')
            (host/'connectors/index.js').write_text('legacy')
            with self.assertRaises(ValueError):
                verify(install)
            (host/'connectors/index.js').write_text('hiveAllowed')
            (host/'side.js').write_text('startAtMessage')
            with self.assertRaises(FileNotFoundError):
                verify(install)
            (host/'side-origin.mjs').write_text('hiveOrigin')
            (host/'computer').mkdir()
            (host/'computer/index.js').write_text('checkVisualLoop(call')
            with self.assertRaises(FileNotFoundError):
                verify(install)
            guard=host/'computer/visual-loop.mjs'
            guard.write_text('old')
            with self.assertRaisesRegex(ValueError,'repeated action'):
                verify(install)
            guard.write_text('bring_to_front')
            self.assertEqual(verify(install),'assets/index-new.js')
            entry = assets/'index-new.js'
            current = entry.read_text()
            (assets/'index-unused.js').write_text(current)
            entry.write_text(current.replace('local-4','local-3'))
            with self.assertRaisesRegex(ValueError,'older or incompatible sidebar'):
                verify(install)
            entry.write_text(current)
            active.unlink()
            with self.assertRaises(FileNotFoundError):
                verify(install)
            active.write_text(settings)
            (src/'preload.cjs').write_text('no local bridge')
            with self.assertRaises(ValueError):
                verify(install)


if __name__ == '__main__':
    unittest.main()
