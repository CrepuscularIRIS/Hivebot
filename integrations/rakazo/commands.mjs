// Keep desktop affordances out of web/plugin surfaces and remote profiles.
export function localCommands({ localDesk, actions, readOnly, openDesk, zh }) {
  if (typeof localDesk !== 'function' || typeof openDesk !== 'function') return []
  const rows = []
  function add(id, en, cn, icon, run, aliases = []) {
    rows.push({ key: 'cmd:hive-' + id, title: zh ? cn : en, icon, run,
      keywords: [en, cn, ...aliases] })
  }
  add('desk', 'Hive Desk', 'Hive Desk', 'monitor', openDesk,
    ['local desktop', 'computer', 'board', 'notes', '电脑', '本机', '桌面', '看板', '笔记'])
  rows[0].subtitle = zh ? '本地电脑 · 仅查看' : 'This computer · View only'
  if (!readOnly && actions.openFiles && actions.canOpenFiles?.())
    add('files', 'Open files', '打开文件', 'folder', () => actions.openFiles(), ['workspace', '工作区'])
  if (!readOnly && actions.newTerminal && actions.canOpenTerminal?.())
    add('terminal', 'New terminal', '新建终端', 'terminal', () => actions.newTerminal(), ['shell', '命令行'])
  if (!readOnly && actions.openSettings) {
    for (const [id, en, cn, icon, aliases] of [
      ['computer', 'Computer control', '电脑操控权限', 'control', ['permissions', '授权']],
      ['schedules', 'Schedules', '定时任务', 'clock', ['routines', '日程']],
      ['capabilities', 'Skills', '技能', 'layers', ['capabilities', '能力']],
      ['plugins', 'Plugins', '插件', 'plug', ['extensions', '扩展']],
    ]) add(id, en, cn, icon, () => actions.openSettings(id), aliases)
  }
  return rows
}

export function botKey(event, bots) {
  if (event.isComposing || event.repeat || event.altKey || event.shiftKey ||
      !(event.ctrlKey || event.metaKey) || !/^[1-9]$/.test(event.key)) return
  return bots[Number(event.key) - 1]
}
