"""Connect the Local release feed and conversation alerts to DS Bot's shell."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def apply(client, change):
    for file in ('local-updates.js', 'local-release.json'):
        shutil.copy(HERE/file, client)
    change(client/'about.js',
           ("import { showsDshRow }", """import { LocalUpdates } from './local-updates.js'
import { showsDshRow }"""),
           ("      h(Row, { label: 'DS Bot', hint:", """      h(LocalUpdates, { Row }),
      h(Row, { label: 'DS Bot', hint:"""))
    apply_notices(client, change)


def apply_notices(client, change, *, shelf=True):
    for file in ('notice-policy.mjs', 'notices.js'):
        shutil.copy(HERE/file, client)
    if not shelf:
        change(client/'notification-watcher.js',
               ('    const rows = notificationRows({ statuses, roster })',
                '    const rows = notificationRows({ statuses, roster })\n    const snoozed = () => false'))
        change(client/'notices.js',
               ('Snooze keeps requests for your input. Mute silences both.', 'Mute a chat to silence its reminders.'),
               ('稍后提醒仍会提示待确认事项。静音会关闭两类提醒。', '可在聊天右键菜单中将该会话静音。'))
    change(client/'settings.js',
           ("const BASIC_ITEMS = ['language', 'composer-enter']", "const BASIC_ITEMS = ['language', 'composer-enter', 'notifications']"),
           ("      basicDsh.includes('language') ? dshItem(dsh, 'language') : null,", """      basicDsh.includes('language') ? dshItem(dsh, 'language') : null,
      basicDsh.includes('notifications') ? dshItem(dsh, 'notifications') : null,"""))
    change(client/'settings-palette.js',
           ("id: 'notifications', label: 'Notifications', group: 'General', section: 'Advanced'",
            "id: 'notifications', label: 'Notifications', group: 'General', section: 'Basics'"),
           ("settingId: 'notifications', expandAdvanced: true, requiresDshItem:", "settingId: 'notifications', requiresDshItem:"))
    change(client/'notifications.js',
           ("import { Switch }", """import { NoticeTest } from './notices.js'
import { Switch }"""),
           ("  return h('div', { className: 'bt-set-row' },", """  return h('div', null, h('div', { className: 'bt-set-row' },"""),
           ('    })))', '    }))), h(NoticeTest, { enabled: prefs.enabled }))'))
    change(client/'notification-watcher.js',
           ("const shellNotify = notice => Promise.resolve(bridge()?.notify?.(notice)).catch(() => {})",
            """import { useNotices } from './notices.js'
import { suppressed } from './notice-policy.mjs'"""),
           ('  actionsRef.current = actions', '''  actionsRef.current = actions
  const notices = useNotices(actionsRef)
  const prefs = useNotifyPrefs()'''),
           ('    const prefs = current\n    const open =', '    const open ='),
           ('    const next = new Map()', '''    notices.reconcile(rows, prefs, snoozed, viewing, open)
    const next = new Map()'''),
           ('muted: prefs.muted[id] === true,', 'muted: suppressed(row, prefs, snoozed(row)),'),
           ('if (kind === undefined) continue', "if (kind === undefined || (kind === 'reply' && row.pending)) continue"),
           ('void shellNotify({ sessionId: id, ...noticeText({ title: name, kind }) })',
            'void notices.show({ sessionId: id, kind, ...noticeText({ title: name, kind }) }, open)'),
           (('  }, [statuses, viewing, roster, shelf])', '  }, [statuses, viewing, roster, shelf, prefs])') if shelf else
            ('  }, [statuses, viewing, roster])', '  }, [statuses, viewing, roster, prefs])')),
           ('  return null\n}', '  return notices.view\n}'))


def install(src, change):
    shutil.copy(HERE/'release-check.mjs', src)
    change(src/'main.mjs',
           ('import { badgeCount, createNotifications }', """import { releaseChecker } from './release-check.mjs'
import { badgeCount, createNotifications }"""),
           ('  ipcMain.handle(IPC.notifyStatus,', """  const checkLocalRelease = releaseChecker()
  ipcMain.handle('hive:revision', event => {
    assertWindow(event)
    return checkLocalRelease()
  })
  ipcMain.handle(IPC.notifyStatus,"""))
    change(src/'preload.cjs',
           ('    notifyStatus: () =>', """    hiveRevision: () => ipcRenderer.invoke('hive:revision'),
    notifyStatus: () =>"""))
    install_notices(src, change)


def install_notices(src, change):
    change(src/'main.mjs',
           ('  ipcMain.handle(IPC.notifyStatus,', """  ipcMain.on('hive:dismiss', (event, id) => {
    if (fromWindow(event) && typeof id === 'string') notifications.dismiss(id)
  })
  ipcMain.handle(IPC.notifyStatus,"""),
           ('return notifications.show({ title:', 'return notifications.request({ sessionId, title:'))
    change(src/'preload.cjs',
           ('    notifyStatus: () =>', """    dismissHiveNotice: id => ipcRenderer.send('hive:dismiss', id),
    notifyStatus: () =>"""))
    change(src/'notifications.mjs',
           ('  const live = new Map()', '''  const live = new Map()
  const ids = new Map()
  function dismiss(id) {
    const banner = ids.get(id)
    if (!banner) return
    drop(banner)
    try { banner.close?.() } catch {}
  }'''),
           ('    live.delete(notification)\n  }', '''    live.delete(notification)
    for (const [id, banner] of ids) if (banner === notification) ids.delete(id)
  }'''),
           ('    live.set(notification, timer)', '''    if (notice.sessionId) {
      dismiss(notice.sessionId)
      ids.set(notice.sessionId, notification)
    }
    live.set(notification, timer)'''),
           ('      if (settled) return', '      if (settled || !live.has(notification)) return'),
           ("  function show(notice, { open, focused } = {}) {", """  // Electron may report failure after show() returns, especially without a
  // notification service under WSLg. A timeout only acknowledges submission.
  function request(notice, hooks = {}) {
    return new Promise(resolve => {
      const timer = setTimeout(() => resolve(true), 1500)
      const finish = ok => { clearTimeout(timer); resolve(ok) }
      if (!show(notice, { ...hooks, finish })) finish(false)
    })
  }
  function show(notice, { open, focused, finish } = {}) {"""),
           ("    notification.on('failed', done)", """    notification.on('show', () => finish?.(true))
    notification.on('failed', () => { done(); finish?.(false) })"""),
           ('    notification.show()', '    try { notification.show() } catch { done(); return false }'),
           ('      live.delete(notification)\n      try', '      drop(notification)\n      try'),
           ('return { status, show, clear, supported }', 'return { status, show, request, clear, dismiss, supported }'))
