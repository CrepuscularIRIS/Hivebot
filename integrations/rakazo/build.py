"""Apply Hivebot to a clean, pinned DS source tree and a NEW copy of the user's app."""
from pathlib import Path
import argparse
import json
import shutil
from tempfile import TemporaryDirectory
import subprocess

HERE = Path(__file__).resolve().parent
REV = 'e818174f1d48b06150989ee21239c2ed5bf05e66'


def change(path, *edits):
    if path.is_symlink():
        raise ValueError(f'Unexpected link at {path.name}')
    text = path.read_text()
    for before, after in edits:
        if text.count(before) != 1:
            raise ValueError(f'{path.name}: incompatible source at {before!r}')
        text = text.replace(before, after)
    path.write_text(text)


def patch_recovery(src):
    """Keep DS-Bot's native boot, retry and watchdog flow on the 0.3 build."""
    with (src / 'host-recovery.mjs').open('xb') as module:
        module.write((HERE / 'host-recovery.mjs').read_bytes())
    change(src / 'host-process.mjs',
           ('settle(new Error(withLogTail(hostStoppedMessage(code, signal), this.#stderr)))',
            '''const error = new Error(withLogTail(hostStoppedMessage(code, signal), this.#stderr))
      if (signal || (typeof code === 'number' && code !== 0)) error.hiveHostExit = true
      settle(error)'''))
    change(src / 'main.mjs',
           ('async function fail(error) {',
            '''import { hostRecovery } from './host-recovery.mjs'
const recoverHost = hostRecovery()
async function fail(error) {'''),
           ('''  failed = true
  forgetHost()
  const mine = attempt
  startWindow.fail(error, startKind())''',
            '''  const recover = recoverHost(error, {
    revealed: startWindow.revealed, hostReady, mainReady,
    busy: restarting || picking || copying !== undefined || answering !== undefined,
    quitting: relaunching || shell.isQuitting() || shell.isSessionEnding(),
  })
  failed = true
  forgetHost()
  const mine = attempt
  if (startWindow.fail(error, startKind(), recover)) return'''))
    change(src / 'start-window.mjs',
           ("fail(error, kind = 'later') {", "fail(error, kind = 'later', recover = false) {"),
           ('    let done\n    if (engineRan) {',
            '''    if (recover && showing) {
      this.#retry()
      return true
    }
    let done
    if (engineRan) {'''))



def patch_delivery(catalog):
    # Native Cua Driver uses delivery_mode on X11. Keep the legacy flag and
    # route explicit or unknown delivery modes through DS-Bot's foreground gate.
    change(catalog, ("args?.foreground === true || !DRIVER_BACKGROUND.has(method)",
                     """args?.foreground === true ||
        (args?.delivery_mode !== undefined && args.delivery_mode !== 'background') ||
        !DRIVER_BACKGROUND.has(method)"""))


def patch_host(host):
    patch_delivery(host / 'computer/catalog.js')
    patch_visual(host / 'computer')
    patch_channels(host)


def patch_visual(computer):
    with (computer / 'visual-loop.mjs').open('xb') as module:
        module.write((HERE / 'visual-loop.mjs').read_bytes())
    change(computer / 'index.js',
           ('export function install(rt) {', """import { visualLoop } from './visual-loop.mjs'

export function install(rt) {
  const checkVisualLoop = visualLoop()"""),
           ('      let result = await (getApp ?', """      const visual = checkVisualLoop(call, exec.arguments, [
        botId, sessionId, botStopEpochOf(botId), botTakeoverEpochOf(botId),
        botOffEpochOf(botId), globalOffEpoch, revokeEpochSeq,
      ])
      if (visual?.blocked) {
        noteStep(botId, { time: started, callId: exec.callId, app: app?.name, action: call.method, kind: call.kind, ok: false, error: visual.blocked })
        return { isError: true, content: [{ type: 'text', text: 'Error: ' + visual.blocked }], error: { message: visual.blocked } }
      }
      let result = await (getApp ?"""),
           ('      if (shot !== undefined) {', """      if (visual) {
        const observed = shot ?? result?.content?.find?.(part => part?.type === 'image' && part.attachment)?.attachment
        visual.finish(payload !== null && !exec.signal?.aborted, observed)
      }
      if (shot !== undefined) {"""))


def patch_channels(host):
    change(host / 'channel.js',
           ('name: body.name, avatar: body.avatar, section: body.section, sectionId: body.sectionId, ...(typeof body.admin',
            'name: body.name, avatar: body.avatar, workDir: body.workDir, section: body.section, sectionId: body.sectionId, ...(typeof body.admin'))
    # Mirror updateRoom. Run the deferred privacy check immediately before publishing.
    change(host / 'roster.js',
           ('name: roomName, avatar, notice, mode, admin, createdBy, section, sectionId }',
            'name: roomName, avatar, notice, mode, admin, createdBy, section, sectionId, workDir: requestedDir }'),
           ('const photo = cleanRoomAvatar(avatar)', '''const photo = cleanRoomAvatar(avatar)
    const workDir = requestedDir ? await rt.cleanWorkDir(requestedDir) : undefined'''),
           ('buildRoom({ members, custom, avatar: photo,', 'buildRoom({ workDir, members, custom, avatar: photo,'),
           ('function buildRoom({ members, custom,', 'function buildRoom({ workDir, members, custom,'),
           ('// A member deleted while the Session was made', '''const checkFolders = workDir ? await rt.prepareRoomFolderCheck([workDir]) : undefined
      checkFolders?.()
      // A member deleted while the Session was made'''),
           ('members: live,\n        admin: lead,', 'members: live,\n        ...(workDir ? { workDir } : {}),\n        admin: lead,'))


def patch_inbox(client):
    for file in ('inbox-store.mjs', 'hive-inbox.js'):
        shutil.copy(HERE / file, client)
    change(client / 'sidebar.js',
           ("import { LocalDesk, useShelf } from './local.js'", """import { LocalDesk } from './local.js'
import { Collections, SnoozePicker, WakeTag, useShelf } from './hive-inbox.js'"""),
           ("'bt-row-title' }, bot.name), bot.engine", """'bt-row-title' }, bot.name),
      h(WakeTag, { roster, kind: 'bot', id }), bot.engine"""),
           ("'bt-row-title' }, room.name), pinned", """'bt-row-title' }, room.name),
      h(WakeTag, { roster, kind: 'room', id }), pinned"""),
           ("""        onKeyDownSec,
      }))),""", """        onKeyDownSec,
      })),
      wideContent ? h(Collections, { shelf, actions, roster }) : null),"""),
           ('    hideTitleToggle ? null : h(TitleToggle,', '''    h(SnoozePicker, { shelf, roster }),
    hideTitleToggle ? null : h(TitleToggle,'''))
    change(client / 'context-menu.js',
           ('import { isMuted, toggleMuted }', """import { shelfMenu } from './hive-inbox.js'
import { isMuted, toggleMuted }"""),
           ("      moveEntry,\n      [t('Mark as Unread')", """      moveEntry,
      ...(isMainBot || isTile ? [] : shelfMenu(entry, room, roster)),
      [t('Mark as Unread')"""))
    change(client / 'team-core/actions.js',
           ("import { chatOfSession }", """import { opened } from '../inbox-store.mjs'
import { chatOfSession }"""),
           ('      return host.openTeamSession?.({ id, target, fromInbox, message, actions })',
            '''      const result = host.openTeamSession?.({ id, target, fromInbox, message, actions })
      opened(roster.getSnapshot(), chatOfSession(roster.getSnapshot(), id)?.id ?? id)
      return result'''))
    change(client / 'shortcuts-model.js',
           ('import { orderedTeamEntries }', """import { listable } from './inbox-store.mjs'
import { orderedTeamEntries }"""),
           ('.filter(entry => isVisible(entry.item, entry.kind))',
            '.filter(entry => listable(roster, entry) && isVisible(entry.item, entry.kind))'))
    change(client / 'notification-watcher.js',
           ("import { useEffect, useRef, useState } from 'react'", """import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { subscribe, snapshot, stateOf } from './inbox-store.mjs'"""),
           ('  const roster = useRoster(value => value)', '''  const roster = useRoster(value => value)
  const shelf = useSyncExternalStore(subscribe, snapshot, snapshot)'''),
           ('    const rows = notificationRows({ statuses, roster })', """    const rows = notificationRows({ statuses, roster })
    const snoozed = row => stateOf(roster, row.group ? 'room' : 'bot', row.id, shelf) === 'snoozed'"""),
           ('    const badge = badgeOf(rows)', '    const badge = badgeOf(rows.filter(row => row.pending || !snoozed(row)))'),
           ('  }, [statuses, viewing, roster])', '  }, [statuses, viewing, roster, shelf])'))
    change(client / 'local.js',
           ("l('Pending requests stay visible.','有待办请求时仍会显示。')",
            "l('Snoozed chats stay in Chats under Snoozed.','可在聊天列表的“稍后提醒”中找回会话。')"),
           ("action(l('Archive','归档'),'archive')", "action(l('Archive locally','本机归档'),'archive')"))


def patch_group(client):
    shutil.copy(HERE / 'group-picker.mjs', client)
    change(client / 'at-menu.js',
           ("import { t } from './i18n.js'", """import { rankMembers } from './group-picker.mjs'
import { t } from './i18n.js'"""),
           ("const rows = bots.filter(bot => bot.name.toLowerCase().includes(needle)).map",
            """const candidates = here.room ? rankMembers(bots, query) : bots.filter(bot => bot.name.toLowerCase().includes(needle))
  const rows = candidates.map"""))
    change(client.parents[2] / 'app/ui/src/composer-area.js',
           ("import { ComposerPlus, ComposerVoice }", """import { roomTrigger } from '../../../ds-bot/src/client/group-picker.mjs'
import { literalSpans } from '../../../ds-bot/src/shared/mentions.js'
import { ComposerPlus, ComposerVoice }"""),
           ('  const rawTrigger = disabled ? null : (referenceTrigger',
            '''  const [selectedRange, setSelectedRange] = useState(false)
  const nativeTrigger = disabled ? null : (referenceTrigger'''),
           ('    : activeComposerTrigger(text, caret, { fileMentions: true }))',
            '''    : activeComposerTrigger(text, caret, { fileMentions: true }))
  const rawTrigger = !isRoomChat || disabled || referenceTrigger || !Array.isArray(roster.roomsById[sessionId]?.members) ? nativeTrigger
    : selectedRange ? null : roomTrigger(nativeTrigger, text, caret,
        roster.roomsById[sessionId].members.map(id => roster.byId[id]), literalSpans)'''),
           ("    if (typeof pos === 'number') setCaret(pos)", """    if (typeof pos === 'number') {
      setCaret(pos)
      setSelectedRange(pos !== event.target.selectionEnd)
    }"""),
           ('        const pos = event.target?.selectionStart',
            '''        setSelectedRange(false)
        const pos = event.target?.selectionStart'''),
           ("    if (!trigger || (trigger.kind !== 'mention'", "    if (!trigger || trigger.membersOnly || (trigger.kind !== 'mention'"),
           ('trigger?.kind, trigger?.query, actions])', 'trigger?.kind, trigger?.query, trigger?.membersOnly, actions])'),
           ('      classicCatalog,\n      onRunCommand:', '      classicCatalog: trigger.membersOnly ? null : classicCatalog,\n      onRunCommand:'))
    # Use the built-in approval header. Viewing never submits an answer.
    change(client / 'member-status.js',
           ("import { t } from './i18n.js'", "import { t, language } from './i18n.js'"),
           ("    as: 'div',\n    className: 'bt-approval-fill',",
            "    as: 'div',\n    className: 'bt-approval-fill hv-room-access',"),
           ('    headMeta: showBot ? whoMeta(bot, ask.at) : null,',
            """    headMeta: showBot ? whoMeta(bot, ask.at) : null,
    headerAction: ask.roomId && globalThis.dsBotApp?.localDesk && actions?.setHiveDesk && !readOnly
      ? h('button', { type: 'button', className: 'bt-soft bt-soft-sm',
          onClick: () => actions.setHiveDesk(true) },
        language().startsWith('zh') ? '查看实时桌面' : 'View live desktop')
      : null,"""))
    # Expanded header and docked details normally render two copies of
    # the same room's approval controls. Keep one visible, retaining state
    # of in-flight actions. A narrow drawer can cover the header entirely.
    change(client.parents[2] / 'app/ui/src/overlays-lazy.js',
           ('h(LazyBotPanel, { pane, leaving:', """h(LazyBotPanel, { pane,
      roomApproval: layout.panel !== 'overlay' && current && ui.approvalOpen &&
        roster.roomsById[current]?.id === ui.approvalOpen &&
        roster.roomsById[pane.id]?.id === ui.approvalOpen,
      leaving:"""))
    change(client / 'browser-pane.js',
           ('function BotPanel({ pane, leaving,', 'function BotPanel({ pane, roomApproval, leaving,'),
           ("className: 'bt-panel-view' },\n                    h(DetailsDrawer,",
            """className: 'bt-panel-view', 'data-hv-room-approval': roomApproval || undefined },
                    h(DetailsDrawer,"""))
    # Historical entries record that a request happened. Only the active
    # approval bar should tell the user that an answer is still needed.
    change(client / 'locales/zh.js',
           ("'{name} 等待你的批准',", "'{name} 发起了审批请求',"))


def patch_palette(client):
    shutil.copy(HERE / 'commands.mjs', client)
    change(client / 'local.js', ('function Screen({', 'export function Screen({'))
    # A chat card opens the current desktop without replaying an old action
    # or answering a pending request. Keep the original timeline and screenshots.
    change(client / 'approval-card.js',
           ("label: t('This time'), variant: 'secondary'",
            "label: t('This time'), variant: globalThis.dsBotApp?.localDesk ? 'primary' : 'secondary'"),
           ("label: t('Always'), variant: 'primary'",
            "label: t('Always'), variant: globalThis.dsBotApp?.localDesk ? 'secondary' : 'primary'"))
    change(client / 'computer.js',
           ("import { t } from './i18n.js'", "import { t, language } from './i18n.js'"),
           ("import { SelectMenu } from './select-menu.js'", """import { SelectMenu } from './select-menu.js'
import { pointChoices, readPointShortcut, savePointShortcut } from './desk-keys.mjs'

function DeskPointSetting({ Row, readOnly }) {
  const [value, setValue] = useState(() => readPointShortcut())
  const [failed, setFailed] = useState(false)
  const zh = language().startsWith('zh')
  const label = zh ? '指点提问快捷键' : 'Point & ask shortcut'
  const hint = zh ? '仅在 Hive Desk 窗口内生效。点选位置后先生成草稿，按 Esc 取消标注。'
    : 'Only inside Hive Desk. Pick a spot to draft a question or press Esc to cancel.'
  return h(Row, { label, settingId: 'hive-point-shortcut', hint: failed ?
    h('span', { role: 'alert' }, zh ? '未能保存，请检查本机存储。' : 'Could not save. Check local storage.') : hint },
    h(SelectMenu, { 'aria-label': label, value, disabled: readOnly,
      options: pointChoices.map(id => ({ value: id, label: id === 'off' ? t('Off') : id })),
      onChange: next => {
        if (readOnly) return
        setFailed(!savePointShortcut(next))
        setValue(readPointShortcut())
      } }))
}"""),
           ("    computer.enabled ? h(Section, { key: 'provider',", """    globalThis.dsBotApp?.localDesk ? h(Section, { key: 'hive-desk', title: 'Hive Desk' },
      h(DeskPointSetting, { Row, readOnly })) : null,
    computer.enabled ? h(Section, { key: 'provider',"""),
           ("function ComputerShotThumb(", """function stoppedRepeat(message) {
  return typeof message === 'string' && /^(Error: )?Three identical actions left the window unchanged\\./.test(message)
}
const stepHint = message => stoppedRepeat(message) && language().startsWith('zh')
  ? '连续 3 次相同操作后画面未变。请检查目标或换一种操作。' : message
const stepFailure = message => stoppedRepeat(message)
  ? (language().startsWith('zh') ? '已拦截' : 'Stopped') : t('failed')

function ComputerShotThumb("""),
           ("title: step.error }, t('failed')", "title: stepHint(step.error) }, stepFailure(step.error)"),
           ("title: single?.errorHint || summaryTitle", "title: stepHint(single?.errorHint) || summaryTitle"),
           ("title: item.errorHint || item.summary", "title: stepHint(item.errorHint) || item.summary"),
           ("className: 'bt-cstep-err' }, t('failed')", "className: 'bt-cstep-err' }, stepFailure(item.errorHint)"),
           ("compactStepText(item.errorHint, 100)", "compactStepText(stepHint(item.errorHint), 100)"),
           ("  const canOpenComputer =", """  const canViewDesk = globalThis.dsBotApp?.localDesk && actions?.setHiveDesk && !roster?.readOnly
  const canOpenComputer ="""),
           ("    canOpenComputer ? h('div', { className: 'bt-crun-foot' },", """    canOpenComputer || canViewDesk ? h('div', { className: 'bt-crun-foot' },
      canViewDesk ? h('button', { type: 'button', className: 'bt-crun-open hv-view-desk',
        onClick: () => actions.setHiveDesk(true) },
        language().startsWith('zh') ? '查看实时桌面' : 'View live desktop') : null,
      canOpenComputer &&"""),
           ("      roster.bots.map(bot => h(Row, {", """      globalThis.dsBotApp?.localDesk && computer.enabled
        ? h('div', { className: 'bt-set-row' }, h('span', { className: 'bt-set-hint' },
          language().startsWith('zh')
            ? 'Hive Desk 的键盘输入可能需要前台权限。仅为需要输入的 Bot 选择前台，仍须批准应用访问。'
            : 'Typing in Hive Desk may require Foreground. Choose it only for the Bot that needs to type. App approval still applies.'))
        : null,
      roster.bots.map(bot => h(Row, {"""))
    # Chief and Search share the same transient view. Neither path requests
    # control or marks model onboarding complete.
    change(client / 'team-core/actions.js',
           ("    openPalette: (query = '') =>", """    setHiveDesk: open => ui.set(state => ({ ...state, hiveDesk: open === true })),
    openPalette: (query = '') =>"""))
    change(client / 'model-menu.js',
           ("import { CheckIcon, SlidersIcon, TerminalIcon }", """import { language } from './i18n.js'
import { isMainOf } from './sources.js'
import { CheckIcon, SlidersIcon, TerminalIcon, MonitorIcon }"""),
           ("  const body = usable.length === 0", """  const showDesk = !lost && !bot.model && usable.length === 0 && isMainOf(roster, bot.id)
    && typeof globalThis.dsBotApp?.localDesk === 'function' && typeof actions.setHiveDesk === 'function'
  const zh = language().startsWith('zh')
  const body = usable.length === 0"""),
           ("        options: setupChoices(actions).map", """        trailingRow: showDesk ? h('button', {
          type: 'button', className: 'bt-q-opt bt-model-manage-opt',
          onClick: () => actions.setHiveDesk(true),
        },
          h('span', { className: 'bt-q-opt-ico', 'aria-hidden': true }, h(MonitorIcon)),
          h('span', { className: 'bt-q-body' },
            h('span', { className: 'bt-q-label' }, zh ? '先试用本机桌面 Hive Desk' : 'Explore Hive Desk'),
            h('span', { className: 'bt-q-desc' }, zh ? '无需密钥，默认只读。配置模型后才能让 Bot 工作。'
              : 'No API key needed. Opens in view-only mode. Bots still need a model.'))) : null,
        options: setupChoices(actions).map"""))
    # The standalone Electron shell lazy-loads its own overlay host.
    change(client.parents[2] / 'app/ui/src/overlays-lazy.js',
           ('const LazyCommandPalette = lazyOverlay(', '''const DeskScreen = lazyOverlay(
  () => import('../../../ds-bot/src/client/local.js'),
  'Screen',
)
const LazyCommandPalette = lazyOverlay('''),
           ('  const paletteToken = ui.palette?.token', '''  const deskOpen = ui.hiveDesk
  const setDeskOpen = actions.setHiveDesk
  const paletteToken = ui.palette?.token'''),
           ('    ui.palette ? h(OverlayBoundary, {', '''    deskOpen && !ui.palette && globalThis.dsBotApp?.localDesk ? h(OverlayBoundary, {
      name: 'hive-desk', onDismiss: () => setDeskOpen(false), actions,
    }, wrap(h(DeskScreen, { actions, roster, sid: current, close: () => setDeskOpen(false) }))) : null,
    ui.palette ? h(OverlayBoundary, {'''),
           ('h(LazyCommandPalette, { key:', 'h(LazyCommandPalette, { openDesk: () => setDeskOpen(true), key:'))
    change(client / 'palette.js',
           ("import { t } from './i18n.js'", """import { t, language } from './i18n.js'
import { MonitorIcon, TerminalIcon, ComputerUseIcon, ClockIcon, LayersIcon, PlugIcon } from './icons.js'
import { localCommands, botKey } from './commands.mjs'
const commandIcons = { monitor: MonitorIcon, folder: FolderIcon, terminal: TerminalIcon,
  control: ComputerUseIcon, clock: ClockIcon, layers: LayersIcon, plug: PlugIcon }"""),
           ('CommandPalette({ start,', 'CommandPalette({ openDesk, start,'),
           ('  const commands = [', '''  const desktop = typeof globalThis.dsBotApp?.localDesk === 'function'
  const botRows = people.filter(row => roster.byId[row.key])
  const shortcuts = desktop ? botRows.slice(0, 9) : []
  const commands = ['''),
           ('  ].filter(command => command && matchesName(command.title))', '''    ...localCommands({ localDesk: globalThis.dsBotApp?.localDesk, openDesk, actions,
      readOnly: roster.readOnly, zh: language().startsWith('zh') })
      .map(row => ({ ...row, icon: h(commandIcons[row.icon]) })),
  ].filter(command => command && matchesName(command.title, ...(command.keywords ?? [])))'''),
           ("            if (event.key === 'ArrowDown')", """            const target = botKey(event, shortcuts)
            if (target) { event.preventDefault(); event.stopPropagation(); choose(target); return }
            if (event.key === 'ArrowDown')"""),
           ('                row.shortcut ? h(KeyCaps,', """                shortcuts.includes(row) ? h(KeyCaps, { caps: [mac ? '⌘' : 'Ctrl', String(shortcuts.indexOf(row) + 1)], className: 'bt-palette-kbd' }) : null,
                row.shortcut ? h(KeyCaps,"""))



def patch_client(client):
    ui = client.parents[2] / 'app/ui/src'
    for name in ('post-link.mjs', 'post-card.js'):
        shutil.copy(HERE / name, ui)
    with (ui / 'app.css').open('a') as styles:
        styles.write('\n' + (HERE / 'post-card.css').read_text())
    change(ui / 'primitives.js',
           ("import { localPreviewHref }", """import { decorateSources } from './post-link.mjs'
import { SourceScope, PostCard, Citation } from './post-card.js'
import { localPreviewHref }"""),
           ("    tree = sanitizeHast(proc.runSync(proc.parse(file), file), urlTransform)", """    tree = sanitizeHast(proc.runSync(proc.parse(file), file), urlTransform)
    decorateSources(tree, !cacheable && !/\\n[ \\t]*\\n$/.test(text))"""),
           ("  const content = h(MarkdownFenceContext.Provider, { value: fenceContextValue },",
            "  const content = h(SourceScope, null, h(MarkdownFenceContext.Provider, { value: fenceContextValue },"),
           ("text: raw, components, linkFiles, urlTransform, streaming })))",
            "text: raw, components, linkFiles, urlTransform, streaming }))))"),
           ("      const { title, ...restProps } = props", """      const { title, ...restProps } = props
      const source = _node.data?.source
      if (source && globalThis.dsBotApp) {
        const link = linkBehavior(openP, href)
        if (!('href' in link) || link.href) return h(Citation, {key:href, source},
          h('a', { ...props, ...link }, children))
      }"""),
           ("  img: MarkdownImg,", """  img: MarkdownImg,
  'hive-post-link': ({node,children}) => {
    const post = node.data?.post
    if (!post || !globalThis.dsBotApp) return h('p', null, children)
    const link = linkBehavior(openP, post.href)
    if ('href' in link && !link.href) return h('p', null, children)
    return h(PostCard, {key:post.href, post, link, writeClipboard})
  },"""))
    change(ui/'chat-transcript.js',
           ("      'data-bt-to-bottom': '',", """      'data-bt-to-bottom': '',
      'data-hive-writing': running || undefined,"""),
           ("      'aria-label': t('Back to bottom'),",
            "      'aria-label': (running ? t('Working') + ' · ' : '') + t('Back to bottom'),"))
    shutil.copy(HERE / 'hover-gaze.mjs', client)
    change(client / 'mark.js',
           ('const PET_ZONE = ', "import { bindHoverGaze } from './hover-gaze.mjs'\nconst PET_ZONE = "),
           ('    const zone = live || pokeable ?', """    const hoverZone = live && !image && !gaze && !pokeable
      ? node.closest('.bt-row[data-bot-id],.bt-tile[data-bot-id],.bt-pill') : null
    if (hoverZone) {
      const unbind = bindHoverGaze(mark, node, hoverZone)
      return () => { unbind(); mark.destroy() }
    }
    const zone = live || pokeable ?"""),
           ('}, [awake.current, shape])', '}, [awake.current, shape, live, gaze, pokeable])'),
           ('size, live, state, follow: gaze }) },', "size, live, state, follow: gaze || ref.current.hasAttribute('data-hive-look') }) },"))
    change(client / 'avatar/live.js',
           ('    mark.engine.gaze(box && { x: (pointer.x - box.left - r) / r, y: (pointer.y - box.top - box.height / 2) / r })',
            """    // The original gaze is tuned for a large preview. Keep its spring and
    // clamping, but cover most of the gaze range inside a small sidebar face.
    const scale = mark.host.hasAttribute('data-hive-look') ? 2.15 : 1
    mark.engine.gaze(box && { x: (pointer.x - box.left - r) * scale / r, y: (pointer.y - box.top - box.height / 2) * scale / r })"""))
    # DS Bot unmounts the sidebar in Agent mode. On small screens the shell owns
    # the drawer. Keep one selected pane across these native layout transitions.
    change(client.parents[2] / 'app/ui/src/app.js',
           ('import { BotReturn, TeamSidebar, YouAvatar }', """import { HiveTabs } from '../../../ds-bot/src/client/hive.js'
import { BotReturn, TeamSidebar, YouAvatar }"""),
           ('  const effectivePref = hooks.useSidebarPref(pref => pref)', """  const effectivePref = hooks.useSidebarPref(pref => pref)
  const [hivePane, setHivePane] = useState('chats')
  const [returnToTeam, setReturnToTeam] = useState(false)
  const revealHive = () => {
    teamSidebarActions.setPanelYield?.(false)
    teamSidebarActions.setSidebarPref('open')
  }
  useEffect(() => {
    if (!returnToTeam || inClassicMode) return
    setReturnToTeam(false)
    revealHive()
  }, [returnToTeam, inClassicMode, teamSidebarActions])"""),
           ('      actions: teamSidebarActions,', '      actions: teamSidebarActions, hivePane, setHivePane,'),
           ("    isNarrow && !drawerOpen ? h('button', {", """    rosterReady && (inClassicMode || effectivePref === 'hidden') && !drawerOpen
      ? h(HiveTabs, { placement: 'bar', setPane: setHivePane, reveal: () => {
          if (!inClassicMode) return revealHive()
          setReturnToTeam(true)
          void Promise.resolve(actions.setSurface('bot')).catch(error => {
            setReturnToTeam(false)
            actions.reportError?.(error, 'surface')
          })
        } }) : null,
    isNarrow && !drawerOpen ? h('button', {"""))
    # Native system dialogs may not open on Linux. Keep the in-window browser available too.
    change(client / 'folder-menu.js', ("(info?.picker === 'browse' || (!isLocalElectron && typeof actions?.folderList === 'function') || (info?.picker !== 'native' && typeof actions?.folderList === 'function'))", "typeof actions?.folderList === 'function'"))
    change(client / 'settings.js', ('app?.teamWorkspaceChanged(answer.team)', "app?.teamWorkspaceChanged(answer.team)\n      window.dispatchEvent(new Event('hive-workspace'))"))
    for file in ('hive.js', 'rakazo.js', 'progress.mjs', 'local.js', 'shelf.mjs', 'desk-keys.mjs', 'marked-draft.mjs'):
        shutil.copy(HERE / file, client)
    change(client / 'team-core/actions.js',
           ('draftInsert: (sessionId, text) =>', 'draftInsert: (sessionId, text, markedImage) =>'),
           ('draft: { sessionId: partFor(sessionId), text, token:', 'draft: { sessionId: partFor(sessionId), text, markedImage, token:'))
    # Electron owns uploads in ComposerArea. The web draft recovery service
    # does not manage the desktop composer's attachment list.
    change(client.parents[2] / 'app/ui/src/composer-area.js',
           ("    captureInsertion: () => (field.current ?", r"""    // A screenshot question belongs after the draft, never over a retained selection.
    appendMarkedQuestion(text) {
      const current = textRef.current ?? ''
      const gap = !current || current.endsWith('\n\n') ? '' : current.endsWith('\n') ? '\n' : '\n\n'
      return this.insertText(gap + text + '\n\n')
    },
    captureInsertion: () => (field.current ?"""),
           ('h(ComposerVoice, { sessionId, inputActions,', 'h(ComposerVoice, { sessionId, addFiles, inputActions,'),
           ('      for (const item of next) startAttachmentUpload(item)\n    }\n  }, [disabled, buildAttachmentEntries, startAttachmentUpload])',
            '      for (const item of next) startAttachmentUpload(item)\n    }\n    return next.length\n  }, [disabled, buildAttachmentEntries, startAttachmentUpload])'))
    change(client / 'composer.js',
           ('function ComposerVoice({ sessionId, inputActions,', 'function ComposerVoice({ sessionId, addFiles, inputActions,'),
           ('    actions.clearDraftInsert(draft.token)', """    actions.clearDraftInsert(draft.token)
    if (draft.markedImage) {
      if (addFiles?.([draft.markedImage]) !== 1) {
        actions.notice?.(t('The files attached to this draft could not be put back.'), { tone: 'warn' })
        return
      }
      inputActions.appendMarkedQuestion(draft.text)
      return
    }"""))
    change(client / 'group-settings.js',
           ('import { WorkingFolders }', 'import { FolderMenu, WorkingFolders }'),
           ('const [members, setMembers] = useState([])', '''const [members, setMembers] = useState([])
  const [workDir, setFolder] = useState('')'''),
           ('{ admin, greet: true,', '{ admin, workDir, greet: true,'),
           ("    h('div', { className: 'bt-set-row bt-task-foot' },\n      h('button', { type: 'button', className: 'bt-soft bt-soft-sm', onClick: onCancel",
            """    admin && members.length ? h('div', { className: 'bt-set-row bt-bs-row' },
      h('span', { className: 'bt-set-copy' }, t('Working folder')),
      h(FolderMenu, { value: workDir, group: true, actions, run, disabled: busy, onPick: setFolder })) : null,
    h('div', { className: 'bt-set-row bt-task-foot' },
      h('button', { type: 'button', className: 'bt-soft bt-soft-sm', onClick: onCancel"""))
    change(client / 'new-chat.js',
           ("import { FishLogo }", "import { FolderMenu } from './folder-menu.js'\nimport { FishLogo }"),
           ("const [query, setQuery]", "const [workDir, setFolder] = useState('')\n  const [query, setQuery]"),
           ("roomFor([admin, ...picked], { admin,", "roomFor([admin, ...picked], { admin, workDir,"),
           ("roomFor(picked, sectionId ? { sectionId } : {})", "roomFor(picked, { workDir, ...(sectionId ? { sectionId } : {}) })"),
           ("h('div', { className: 'bt-nc-spacer' }),", """h('div', { className: 'bt-nc-spacer' }),
      (group && admin !== null) || picked.length > 1 ? h('div', { className: 'hv-pick' },
        t('Working folder'), h(FolderMenu, { value: workDir, group: true, actions,
          run: task => Promise.resolve(task).catch(err => setError(err.message)), disabled: busy, onPick: setFolder })) : null,"""))
    change(client / 'text-annotation.js',
           ("      allowQuote ? h('button', {", '''      allowQuote && globalThis.dsBotApp?.localDesk ? h('button', {
        type:'button',className:'bt-selection-action',
        onPointerDown:event=>event.preventDefault(),
        onClick:async()=>{
          const result=await globalThis.dsBotApp.localDesk({op:'clips',text:quoteText()})
          if(!result.items)return actions.reportError(new Error('Cannot save excerpt (8000 characters / 200 items)'), 'text-annotation')
          window.dispatchEvent(new Event('hive-clips'))
          close()
        },
      },document.documentElement.lang.startsWith('zh')?'收藏':'Save') : null,
      allowQuote ? h('button', {'''))
    change(client / 'sidebar.js',
           # A portalled desktop belongs to the drawer. Don't unmount it on the first click.
           (".bt-sec-add-menu,.bt-update-pop')) return", ".bt-sec-add-menu,.bt-update-pop,.hv-live')) return"),
           ('export const SIDEBAR_CSS = `', 'export const SIDEBAR_CSS = `' + (HERE / 'hive.css').read_text() + (HERE/'local.css').read_text()),
           ('import { memo }', "import { LocalDesk, useShelf } from './local.js'\nimport { HiveTabs, HiveTools, Activity, Rakazo } from './hive.js'\nimport { memo }"),
           ('  const order = useMemo(() => {','  const allEntries = useMemo(() => {'),
           ('  }, [roster, updated])', '''  }, [roster, updated])
  const shelf = useShelf(allEntries,roster)
  const order = shelf.order'''),
           ('import { frameLayout, dragColumn,', 'import { MIN_CHAT, frameLayout, dragColumn,'),
           ("h('span', { className: 'bt-brand' }, h(BrandName))",
            """h('span', { className: 'bt-brand', title:'Hivebot Local 4 · DS Bot' },
          globalThis.dsBotApp?.localDesk ? h('strong', null, 'Hivebot') : h(BrandName))"""),
           ('export function TeamSidebar(props) {', """export function TeamSidebar(props) {
  const [ownPane, setOwnPane] = useState('chats')
  const pane = props.hivePane ?? ownPane
  const setPane = props.setHivePane ?? setOwnPane"""),
           ('    top,\n    wideContent && roster.readOnly', '''    top,
    roster.ready ? h(HiveTabs, { pane, setPane, placement: wideContent ? 'sidebar' : 'rail',
      reveal: wideContent ? undefined : () => {
        actions.setPanelYield?.(false)
        actions.setSidebarPref?.('open')
        actions.setLeftDrawer?.(frameSnap.viewport < frameSnap.sidebarWidth + MIN_CHAT)
      } }) : null,
    wideContent && roster.readOnly'''),
           ('    h(\'div\', {\n      ref: listRef,', """    globalThis.dsBotApp?.rakazo ? h(Rakazo, { visible: wideContent && pane === 'rakazo', readOnly: !!roster.readOnly }) : null,
    wideContent && pane === 'local' && roster.ready ? h(LocalDesk, { actions, roster, useSessions, shelf }) : wideContent && pane === 'activity'
      ? h(Activity, { order, main, rowProps, markedUnread, renderSidebarEntry })
      : wideContent && pane === 'rakazo' ? null : h('div', {
      ref: listRef,"""),
           ('    foot)\n  const hideTitleToggle', '''    wideContent && roster.ready ? h(HiveTools, { actions, roster }) : null,
    foot)
  const hideTitleToggle'''))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='DS-Bot Git checkout containing v0.4.15')
    parser.add_argument('desktop', type=Path, help='DS Bot desktop folder containing resources/app')
    parser.add_argument('output', type=Path, help='new sibling directory')
    parser.add_argument('--engine03', action='store_true',
                        help='Linux x64 only: test and stage pinned DSH 0.3 in a new copy')
    parser.add_argument('--rakazo', type=Path, help='Local Rakazo checkout containing the pinned Page Kit commit (otherwise fetched during build)')
    args = parser.parse_args()
    source, desktop, out = (p.resolve() for p in (args.source, args.desktop, args.output))
    if out.exists() or desktop in out.parents or source in out.parents:
        raise SystemExit('Choose a fresh output outside the inputs')
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=source, text=True).strip()
    if git('rev-parse', '--verify', REV+'^{commit}') != REV:
        raise SystemExit('Use a fresh DS-Bot v0.4.15 clone')
    app = desktop / 'resources/app'
    for name, version in [('', '0.4.15'), ('node_modules/ds-bot', '0.4.15'), ('node_modules/@deepseek-ai/dsh', '0.2.2-rc.5')]:
        if json.loads((app / name / 'package.json').read_text())['version'] != version:
            raise SystemExit(f'Incompatible desktop package {name}')
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='hive-build-',dir=out.parent) as scratch:
        root = Path(scratch)
        # Build the pinned commit. Never edit an input checkout or a running installation.
        checkout = root/'source'
        subprocess.run(['git','clone','-q','--no-checkout','--no-hardlinks',str(source),str(checkout)],check=True)
        subprocess.run(['git','checkout','-q','--detach',REV],cwd=checkout,check=True)
        build(checkout,desktop,root/'stage',engine03=args.engine03,rakazo=args.rakazo)
        if out.exists():
            raise SystemExit('Output was created during build')
        (root/'stage').rename(out)
    print('Built',out)


def build(source,desktop,out,*,engine03=False,rakazo=None):
    if engine03:
        import engine03 as migration
        migration.configure(source, desktop)
    patch_client(source / 'ds-bot/src/client')
    if engine03:
        patch_palette(source / 'ds-bot/src/client')
        patch_group(source / 'ds-bot/src/client')
        patch_inbox(source / 'ds-bot/src/client')
        import agent_probe
        agent_probe.client(source / "ds-bot/src/client", change)
        import connector_patch
        connector_patch.apply(source / "ds-bot/src/client", change)
        connector_patch.test_cases(source / "ds-bot")
        import vault_scope
        vault_scope.apply(source / "ds-bot/src", change)
        vault_scope.test_cases(source / 'ds-bot')
        import spaces_patch
        spaces_patch.apply(source / "ds-bot/src/client", change)
        import usage_routes
        usage_routes.apply(source / "ds-bot/src/client", change)
        import local_delivery
        local_delivery.apply(source / "ds-bot/src/client", change)
        import sidebar
        sidebar.patch(source / 'ds-bot/src/client', change)
        import message_pins
        message_pins.apply(source / 'ds-bot/src/client', change)
        import speech_patch
        speech_patch.apply(source / 'ds-bot/src/client', change)
        import unread_patch
        unread_patch.apply(source / 'ds-bot/src/client', change)
        import pages_patch
        pages_patch.apply(source / 'ds-bot/src/client', change)
        import side_patch
        side_patch.apply(source / "ds-bot/src/client", change)
        import routines_patch
        routines_patch.apply(source / 'ds-bot/src/client', change)
        import chat_export
        chat_export.apply(source / 'ds-bot/src/client', change)
        import skip_image
        skip_image.apply(source / 'ds-bot/src/client', change)
        import image_markup
        image_markup.apply(source / 'ds-bot/src/client', change)
        import inline_video
        inline_video.apply(source / 'ds-bot/src/client', change)
        import chat_helpers
        chat_helpers.apply(source / 'ds-bot/src/client', change)
        import chat_model
        chat_model.apply(source / 'ds-bot/src/client', change)
        import instructions
        instructions.apply(source / 'ds-bot/src/client', change)
        import lifecycle
        lifecycle.apply(source / 'ds-bot/src/client', change)
        import chat_charts
        chat_charts.apply(source / 'ds-bot/src/client', change)
        import peer_chat
        peer_chat.apply(source / 'ds-bot/src/client', change)
        import chat_tables
        chat_tables.apply(source / 'app/ui/src', change)
        import chat_diagrams
        chat_diagrams.apply(source / 'app/ui/src', change)
        import new_bot
        new_bot.apply(source / 'ds-bot/src/client', change)
        import run_retry
        run_retry.apply(source / 'ds-bot/src', change)
        import chat_asks
        chat_asks.apply(source / 'ds-bot/src', change)
        import chat_links
        chat_links.apply(source / 'ds-bot/src/client', change)
        import phone_pairing
        phone_pairing.apply(source / 'ds-bot/src', change)
        import local_server
        local_server.apply(source / 'ds-bot/src', change)
        import team_asks
        team_asks.apply(source / 'ds-bot/src/client', change)
        import incoming
        incoming.apply(source / "ds-bot/src/client", change)
        import tickets
        tickets.apply(source / 'ds-bot/src', change)
        import artifacts
        artifacts.apply(source / 'ds-bot/src', change)
        import open_work
        open_work.apply(source / 'ds-bot/src', change)
        import bot_templates
        bot_templates.apply(source / 'ds-bot/src', change)
        import team_routing
        team_routing.apply(source / "ds-bot/src", change)
        import agent_import
        agent_import.apply(source / 'ds-bot/src', change)
        import teach_skills
        teach_skills.apply(source / 'ds-bot/src', change)
        import memory_notes
        memory_notes.apply(source / 'ds-bot/src', change)
        import review_notes
        review_notes.apply(source / 'ds-bot/src', change)
        import tool_steps
        tool_steps.apply(source / 'ds-bot/src', change)
        import tool_access
        tool_access.apply(source / 'ds-bot/src', change)
        import plugin_market
        plugin_market.apply(source / 'ds-bot/src', change)
        import transcript
        transcript.apply(source / 'app/ui/src', change)
        import page_kit
        page_kit.stage(source / 'ds-bot/src/host',rakazo)
    subprocess.run(['npm', 'ci', '--ignore-scripts', '--no-audit', '--no-fund'], cwd=source/'app', check=True)
    subprocess.run(['npm', 'run', 'build'], cwd=source/'app', check=True)
    if engine03:
        migration.test(source)
    shutil.copytree(desktop, out, symlinks=True)
    target = out / 'resources/app'
    if engine03:
        migration.stage(source, out)
    for name in ('ui/dist', 'src', 'node_modules/ds-bot/src/host'):
        if not (target/name).resolve().is_relative_to(out):
            raise SystemExit('Refusing to follow a link outside the copy')
    if engine03:
        patch_recovery(target / 'src')
        agent_probe.host(target / "node_modules/ds-bot/src/host", change)
    patch_host(target / 'node_modules/ds-bot/src/host')
    change(target/'src/main.mjs',
           ('function newHost() {', 'import { displayEnv, local as hiveLocal } from "./hive-local.mjs"\nfunction newHost() {'),
           ('  const env = proxyBridge ? proxyBridge.applyHostEnv(baseEnv) : baseEnv', '''  const localDisplay = displayEnv(process.env)
  if (localDisplay) {
    Object.assign(baseEnv,localDisplay)
    delete baseEnv.WAYLAND_DISPLAY
    baseEnv.XDG_SESSION_TYPE='x11'
  }
  const env = proxyBridge ? proxyBridge.applyHostEnv(baseEnv) : baseEnv'''),
           ('additionalArguments: [`--ds-bot-origin=', "additionalArguments: [...(displayEnv(process.env) ? ['--hive-local'] : []), `--ds-bot-origin="),
           ('  ipcMain.handle(IPC.dataLocation,', """  ipcMain.handle('hive:local', (event,request) => {
    assertWindow(event)
    return hiveLocal(event.sender, request)
  })
  ipcMain.handle('hive:rakazo', async (event, request) => {
    assertWindow(event)
    const { handle } = await import('./rakazo-host.mjs')
    return handle(event.sender, request)
  })
  ipcMain.handle(IPC.dataLocation,"""))
    change(target/'src/preload.cjs', ('    dataLocation: () =>', """    ...(process.argv.includes('--hive-local')
      ? { localDesk: request => ipcRenderer.invoke('hive:local', request) }
      : { rakazo: request => ipcRenderer.invoke('hive:rakazo', request) }),
    dataLocation: () =>"""))
    if engine03:
        local_delivery.install(target / 'src', change)
        new_bot.guard_destination(target / 'src/preload.cjs', change)
        speech_patch.install(target / 'src', change)
        team_asks.install(target / 'src', change)
        local_server.install(target / 'src', change)
        spaces_patch.install(target / 'src', change)
    if (target/'src/rakazo-host.mjs').is_symlink():
        raise SystemExit('Unexpected link in runtime')
    for file in ('rakazo-host.mjs','hive-local.mjs','shelf.mjs','workspace.py','screen.py','notebook.py'):
        if (target/'src'/file).is_symlink():
            raise SystemExit('Unexpected link in runtime')
        shutil.copy(HERE/file,target/'src')
    launcher=out/'hivebot'
    launcher.mkdir()
    (launcher/'integrations/rakazo').mkdir(parents=True)
    (launcher/'downloads').mkdir()
    shutil.copy(HERE/'runtime_check.py',launcher/'integrations/rakazo')
    shutil.copy(HERE/'local-start.sh',launcher/'integrations/rakazo')
    if engine03:
        shutil.copy(HERE/'start.sh', launcher/'integrations/rakazo')
        notices = launcher/'integrations/rakazo/upstream'
        notices.mkdir()
        for name in ('LICENSE', 'NOTICE'):
            shutil.copy(HERE/'upstream'/name, notices)
    shutil.copy(HERE.parents[1]/'downloads/hivebot-sand.zip', launcher/'downloads')
    shutil.rmtree(target / 'ui/dist')
    shutil.copytree(source / 'app/ui/dist',target / 'ui/dist')
    if engine03:
        migration.smoke(out)


if __name__ == '__main__':
    main()
