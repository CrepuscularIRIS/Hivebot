"""Bind a separate, opt-in Rakazo session only to the DS-Bot main window."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    shutil.copy(HERE / 'team-asks.js', client)
    shutil.copy(HERE / 'team-feedback.js', client)
    shutil.copy(HERE / 'team-mail.js', client)
    shutil.copy(HERE / 'mail-addresses.mjs', client)
    shutil.copy(HERE / 'team-referral.js', client)
    shutil.copy(HERE / 'team-consent.js', client)
    shutil.copy(HERE / 'team-account.js', client)
    shutil.copy(HERE / 'team-members.js', client)
    shutil.copy(HERE / 'team-organization.js', client)
    shutil.copy(HERE / 'team-vault.js', client)
    shutil.copy(HERE / 'team-audit.js', client)
    shutil.copy(HERE / 'team-templates.js', client)
    with (client.parents[2] / 'app/ui/src/app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'team-asks.css').read_text())
    change(client / 'questions.js',
           ("function QuestionView({", "export function QuestionView({"),
           ("      { key: 'skip', label: t('Skip'), variant: 'secondary', disabled: busy, onClick: onDismiss },",
            "      ...(onDismiss ? [{ key: 'skip', label: t('Skip'), variant: 'secondary', disabled: busy, onClick: onDismiss }] : []),"))
    change(client / 'settings.js',
           ("import { ChatLinkSettings }", """import { TeamQuestionsSetting } from './team-asks.js'
import { ChatLinkSettings }"""),
           ("      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings,", """      globalThis.dsBotApp?.teamQuestions ? h(TeamQuestionsSetting, { readOnly }) : null,
      globalThis.dsBotApp?.localDesk ? h(ChatLinkSettings,"""))


def install(src, change):
    for name in ('team-session.mjs', 'team-organization.mjs', 'team-vault.mjs', 'team-audit.mjs', 'team-templates.mjs', 'team-account.mjs', 'team-consent.mjs', 'team-referral.mjs', 'team-feedback.mjs', 'team-mail.mjs', 'mail-addresses.mjs'):
        target = src / name
        if target.exists() or target.is_symlink():
            raise ValueError('Unexpected team session module')
        shutil.copy(HERE / name, target)
    change(src / 'main.mjs',
           ("  ipcMain.handle('hive:local',", """  ipcMain.handle('hive:team-questions', async (event,req) => {
    assertWindow(event)
    if (!displayEnv(process.env)) return { error:'disabled' }
    const { dispatchTeam } = await import('./team-session.mjs')
    assertWindow(event)
    return dispatchTeam(event.sender, req, session, kind => askPicker(mainWindow, {
      mode: 'save', title: tx('dialog.saveAs'), start: knownFolder('downloads'),
      name: kind==='account' ? 'rakazo-account-' + new Date().toISOString().slice(0,10) + '.zip' : 'rakazo-audit-log-' + new Date().toISOString().slice(0,10) + '.jsonl',
    }))
  })
  ipcMain.handle('hive:local',"""))
    change(src / 'preload.cjs',
           ("? { localDesk: request =>", """? { teamQuestions: req => ipcRenderer.invoke('hive:team-questions',req),
          localDesk: request =>"""))
