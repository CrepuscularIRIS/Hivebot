"""Adapt DS-Bot 0.4.15 sections on the disposable desktop build."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def patch(client, change):
    shutil.copy(HERE / 'sidebar-groups.mjs', client)
    change(client / 'sidebar-order.js',
           ('import { activityTime', """import { desktopPins } from './sidebar-groups.mjs'
import { activityTime"""),
           ('{ sections: roster.sections }', '{ sections: desktopPins() ? undefined : roster.sections }'))
    imports = """import { desktopPins, sidebarGroups } from './sidebar-groups.mjs'
import { orderedTeamEntries }"""
    shortcuts = client / 'shortcuts-model.js'
    src = shortcuts.read_text()
    start = src.index('  for (const entry of ordered) {', src.index('export function visibleSidebarTargets'))
    end = src.index('  return targets', start)
    change(shortcuts,
           ('import { orderedTeamEntries }', imports),
           ('  const sectionSet = new Set(sections.map(sec => sec.id))',
            '  const groups = sidebarGroups(ordered, sections, desktopPins())'),
           (src[start:end], """  const add = entries => {
    for (const {kind, item} of entries) {
      targets.push({ kind, id: item.id, name: item.name ?? 'DSH Agent' })
    }
  }
  add(groups.before)
  for (const section of sections) {
    if (!sectionCollapsed(section, sectionFolds)) add(groups.bySection.get(section.id))
  }
  add(groups.after)
"""))
    shutil.copy(HERE / 'sidebar-pointer.mjs', client)
    view = client / 'sidebar.js'
    src = view.read_text()
    start = src.index('  const ungrouped = useMemo(')
    end = src.index('  const main = roster.byId', start)
    block = src[src.index('      sections.length > 0 && wideContent\n        ?'):src.index('      sections.map(section => h(SectionBlock,')]
    # Keep the original drop zone and glide animation, including an empty target.
    drop = block.replace('ungrouped.map(', 'loose.map(').rstrip().removesuffix(',')
    drop = drop.replace('}, loose.map(', '}, looseLabel, loose.map(')
    change(view,
           ("import { memo }", "import { beginSidebarPointer } from './sidebar-pointer.mjs'\nimport { memo }"),
           ("      ref: listRef, className: 'bt-list'", """      onPointerDownCapture: globalPins && wideContent && !roster.readOnly
        ? event => beginSidebarPointer(event, { dragItemRef, dragCtx, clearDrag, updateDrop, onDragStart, onDragStartSec,
            onDragOverRow, onDropRow, onDragOverSec, onDropSec }) : undefined,
      ref: listRef, className: 'bt-list'"""),
           ('import { orderedTeamEntries }', imports),
           (src[start:end], """  const globalPins = desktopPins()
  const { before: ungrouped, after, bySection: entriesBySection } = useMemo(
    () => sidebarGroups(order, sections, globalPins), [order, sections, globalPins])
"""),
           ('(entry.item.sectionId && secSet.has(entry.item.sectionId)',
            '(!(desktopPins() && entry.item.pinned) && entry.item.sectionId && secSet.has(entry.item.sectionId)'),
           ("    const destSec = secId === '__none__'", """    if (desktopPins() && active.pinned) { updateDrop(null); return }
    const destSec = secId === '__none__'"""),
           ('    event.preventDefault()\n    const id = active.id',
            '''    if (desktopPins() && active.pinned) { clearDrag(); return }
    event.preventDefault()
    const id = active.id'''),
           (block, """      globalPins ? ungrouped.map(entry => renderSidebarEntry(entry, rowProps, markedUnread, rowDrag)) : looseRows(),
"""),
           ('  const canDragSection = wideContent', """  const loose = globalPins ? after : ungrouped
  const looseLabel = globalPins && (loose.some(e => !e.item.hidden) || (dragItem?.kind === 'entry' && !dragItem.pinned))
    ? h('div', { className: 'bt-sec-head', style: { cursor: 'default' } }, t('Unassigned')) : null
  const looseRows = () =>
""" + drop + """
  const canDragSection = wideContent"""),
           ('      wideContent ? h(Collections,', """      globalPins ? looseRows() : null,
      wideContent ? h(Collections,"""))
    change(client / 'locales/zh.js', ("  Pinned: '已置顶',", "  Pinned: '已置顶',\n  Unassigned: '未分组',"))
    host = client.parent / 'host/roster.js'
    # DS_BOT_APP is already set by the desktop host. Retain native locking,
    # authoritative stage/commit checks and rollback, including on disk failure.
    change(host,
           ('export function install(rt) {', """export function install(rt) {
  const desktopPins = process.env.DS_BOT_APP === '1'"""),
           ("    const peerOrders = allSidebarEntries()", """    if (desktopPins && Number.isFinite(entry.pinOrder)) return
    const peerOrders = allSidebarEntries()"""),
           ('&& (other.sectionId ?? null) === targetSec && typeof other.pinOrder',
            '&& (desktopPins || (other.sectionId ?? null) === targetSec) && typeof other.pinOrder'),
           ("    const pinnedIn = secId =>", """    const globalMove = desktopPins && isMove && req.sectionId === null
    const pinnedIn = secId =>"""),
           ('entry.pinned === true && (entry.sectionId ?? null) === secId)',
            'entry.pinned === true && (globalMove || (entry.sectionId ?? null) === secId))'),
           ('        targetSec = anchor.sectionId ?? null', """        if (globalMove && (mover.hidden || anchor.hidden)) return null
        targetSec = globalMove ? null : anchor.sectionId ?? null"""),
           ('        const nextIds = reorderIdList(live.map(entry => entry.id), mover.id, anchor.id, req.position)',
            """        const visible = entry => !globalMove || (!entry.hidden && (!baseIndex || baseIndex.has(entry.id)))
        if (!visible(mover) || !visible(anchor)) return null
        const nextIds = reorderIdList(live.filter(visible).map(entry => entry.id), mover.id, anchor.id, req.position)"""),
           ('        ordered = nextIds.map(id => byId.get(id)).filter(Boolean)', """        let index = 0
        ordered = globalMove
          ? live.map(entry => visible(entry) ? byId.get(nextIds[index++]) : entry)
          : nextIds.map(id => byId.get(id)).filter(Boolean)"""),
           ('moveSection: entry === plan.movingEntry', 'moveSection: !globalMove && entry === plan.movingEntry'),
           ('    if (hasManualOrder) {', '    if (hasManualOrder && !desktopPins) {'))
    with (client.parents[1] / 'test/sections.test.js').open('a') as out:
        out.write('\n' + (HERE / 'sidebar-host.check.js').read_text())

    import roster_patch
    roster_patch.apply(client, change)
