"""Check the active desktop entry, not arbitrary assets left over from another build."""
import re
import sys
from pathlib import Path


def verify(app):
    dist = app/'resources/app/ui/dist'
    html = (dist/'index.html').read_text(encoding='utf-8')
    entry, = re.findall(r'<script\b[^>]*\bsrc="\.?/?(assets/index-[\w-]+\.js)"', html)
    main = (dist/entry).read_bytes()
    if not all(token in main for token in (b'data-hive-nav', b'local-4', b'data-hive-pane', b'hv-space-trigger', b'hv-local-link', b'hv-side-link')):
        raise ValueError('older or incompatible sidebar')
    # The settings screen is a lazy chunk. Stale chunks can remain after an
    # interrupted upgrade. Only follow the import used by the active entry.
    # Pinned build uses an eight-character Vite hash. Exclude settings-pages-lazy.
    settings, = set(re.findall(rb'''import\([`'"]\./(settings-[\w-]{8}\.js)[`'"]\)''', main))
    page = (dist/'assets'/settings.decode('ascii')).read_bytes()
    if not all(token in page for token in (b'hv-org-tabs', b'hv-org-usage', b'teamQuestions', b'hv-vault-item', b'hv-audit-event', b'hv-template-library', b'hv-team-entry', b'hv-account-panel', b'hv-sharing', b'hv-referral', b'hv-team-feedback', b'hv-team-mail')):
        raise ValueError('incomplete organization settings')
    computer, = set(re.findall(rb'''import\([`'"]\./(computer-[\w-]{8}\.js)[`'"]\)''', main))
    if b'hive-point-shortcut' not in (dist/'assets'/computer.decode('ascii')).read_bytes():
        raise ValueError('incomplete Hive Desk shortcut settings')
    # Follow both imports instead of accepting a stale speech settings chunk.
    lazy, = set(re.findall(rb'''import\([`'"]\./(settings-pages-lazy-[\w-]{8}\.js)[`'"]\)''',main))
    index=(dist/'assets'/lazy.decode('ascii')).read_bytes()
    speech, = set(re.findall(rb'''import\([`'"]\./(services-settings-[\w-]{8}\.js)[`'"]\)''',index))
    if b'hv-dictation-hint' not in main or b'Hold to dictate' not in (dist/'assets'/speech.decode('ascii')).read_bytes():
        raise ValueError('incomplete dictation controls')
    for file, token in [('main.mjs', b'hive:team-questions'), ('preload.cjs', b'hive:team-questions'),
                        ('main.mjs', b'./team-session.mjs'), ('team-session.mjs', b'./team-organization.mjs'),
                        ('team-organization.mjs', b'api.setPolicy'), ('team-organization.mjs', b'missingTokens'),
                        ('team-organization.mjs', b'./team-vault.mjs'), ('team-vault.mjs', b'expectedBotIds'),
                        ('team-organization.mjs', b'./team-audit.mjs'), ('team-audit.mjs', b'/rpc/audit/events'),
                        ('team-session.mjs', b'./team-templates.mjs'), ('team-templates.mjs', b'bots/shareTemplate'),
                        ('team-session.mjs', b'/api/auth/request-password-reset'),
                        ('team-session.mjs', b'./team-referral.mjs'), ('team-referral.mjs', b'billing/claimReferral'),
                        ('team-session.mjs', b'./team-mail.mjs'), ('team-mail.mjs', b'/rpc/mail/'), ('mail-addresses.mjs', b'recipientList'),
                        ('team-session.mjs', b'./team-feedback.mjs'), ('team-feedback.mjs', b'feedback/submit'),
                        ('team-session.mjs', b'./team-consent.mjs'), ('team-consent.mjs', b'AiConsentStatusSchema'),
                        ('team-session.mjs', b'./team-account.mjs'), ('team-account.mjs', b'export/accountToken'),
                        ('team-vault.mjs', b'api.revokeSession'), ('main.mjs', b'--hive-local'), ('preload.cjs', b'hive:local'),
                        ('hive-local.mjs', b'HIVE_CU_DISPLAY'), ('main.mjs', b'hive:revision'),
                        ('preload.cjs', b'hive:dismiss'), ('main.mjs', b'--hive-spaces'),
                        ('preload.cjs', b'hive:spaces'), ('spaces.mjs', b'spaceControls'),
                        ('preload.cjs', b'onLocalLink'), ('main.mjs', b'hive:link'), ('desktop-links.mjs', b'inboxForLinks'),
                        ('spaces.mjs', b'./desktop-links.mjs'), ('desktop-recovery.mjs', b'link.sock'), ('hive_spaces.py', b'--open-link'),
                        ('hive_spaces.py', b'HIVE_SPACE_SESSION'), ('release-check.mjs', b'hivebot-local')]:
        if token not in (app/'resources/app/src'/file).read_bytes():
            raise ValueError('missing local desktop bridge')
    if not (app/"resources/app/node_modules/yauzl/index.js").is_file():
        raise ValueError("missing account archive reader")
    host = app/'resources/app/node_modules/ds-bot/src/host'
    if b'body.createOnly' not in (host/'secrets.js').read_bytes() or b'hiveAllowed' not in (host/'connectors/index.js').read_bytes():
        raise ValueError('missing credential or connector access controls')
    if b'startAtMessage' not in (host/'side.js').read_bytes() or b'hiveOrigin' not in (host/'side-origin.mjs').read_bytes():
        raise ValueError('missing private side chat receipts')
    computer = host/'computer'
    if b'checkVisualLoop(call' not in (computer/'index.js').read_bytes() or b'bring_to_front' not in (computer/'visual-loop.mjs').read_bytes():
        raise ValueError('missing repeated action guard')
    if b'hive_spaces.py' not in (app/'launch/start.sh').read_bytes():
        raise ValueError('missing local space launcher')
    return entry


if __name__ == '__main__':
    try:
        entry = verify(Path(sys.argv[1]))
    except (OSError, ValueError):
        sys.exit('Local 4 navigation not detected. Use Install-Hivebot.cmd from the updated repository or ZIP.')
    print('Hivebot Local 4 | Chats / Activity / Computer | UI bundle:', entry)
