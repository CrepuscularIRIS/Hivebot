import { createElement as h, Fragment, useMemo, useState, useSyncExternalStore } from 'react'
import { createPortal } from 'react-dom'
import { language } from './i18n.js'
import { BotMark, RoomAvatar } from './mark.js'
import { ChevronRightIcon, ClockIcon, LayersIcon, CloseIcon } from './icons.js'
import { openLifecycle } from './lifecycle-state.mjs'
import { Dialog } from './ui/dialog.js'
import { snapshot, subscribe, choose, change, stateOf, localInbox, reload, partition } from './inbox-store.mjs'
import { shelfId, wakeDay, wakeTime } from './shelf.mjs'

const label = (en, zh) => language().startsWith('zh') ? zh : en
const useInbox = () => useSyncExternalStore(subscribe, snapshot, snapshot)

export function useShelf(all, roster) {
  const snap = useInbox()
  const groups = useMemo(() => partition(all, roster, snap), [all, roster, snap])
  const chats = all.filter(e => e.kind !== 'agent' && !e.item.hidden && !roster.mainBotIds?.includes(e.item.id))
  return {...snap, ...groups, chats, change}
}

export function shelfMenu(entry, room, roster) {
  if (!localInbox() || roster.readOnly) return []
  const kind = room ? 'room' : 'bot'
  const id = kind + ':' + entry.id
  const state = stateOf(roster, kind, entry.id)
  if (entry.hiveArchive) return [
    [room ? label('Restore group…','恢复群聊…') : label('Restore Bot…','恢复 Bot…'), LayersIcon, () => openLifecycle(entry.id,'restore',kind)],
    ...(entry.hiveArchive === 'pausing'
      ? [[label('Retry archive…','重试归档…'), LayersIcon, () => openLifecycle(entry.id,'archive',kind)]] : [])
  ]
  if (state === 'archived') return [[label('Restore chat','恢复会话'), LayersIcon, () => change(id,'restore')]]
  return [
    state === 'snoozed'
      ? [label('Unsnooze','取消稍后提醒'), ClockIcon, () => change(id,'restore')]
      : [label('Snooze…','稍后提醒…'), ClockIcon, () => choose(id)],
    [label('Archive locally','本机归档'), LayersIcon, () => change(id,'archive')],
    [room ? label('Archive group…','归档并停用群聊…') : label('Archive Bot…','归档并停用 Bot…'),
      LayersIcon, () => openLifecycle(entry.id,'archive',kind)],
  ]
}

export function WakeTag({roster, kind, id}) {
  const snap = useInbox()
  if (stateOf(roster, kind, id, snap) !== 'woke') return null
  return h('span', {className:'bt-tag hv-woke'}, h(ClockIcon), label('Woke','已到时'))
}

function when(until, now) {
  return new Date(until).toLocaleString(language(), {
    ...wakeDay(until, now), hour:'numeric', minute:'2-digit'
  })
}

function Later({entry}) {
  const close = () => choose(null)
  const now = Date.now()
  const title = label('Snooze','稍后提醒')
  const options = [['hour','1 hour','1 小时后'],['threeHours','3 hours','3 小时后'],
    ['tomorrow','Tomorrow','明天上午'],['nextWeek','Next week','下周一上午']]
  return createPortal(h(Dialog, {variant:'palette', className:'bt-palette hv-later', label:title,
    onClose:close, focusTrap:true},
    h('div',{className:'hv-later-head'},h(ClockIcon),h('strong',null,title),
      h('span',{className:'bt-row-title'},entry.item.name),
      h('button',{type:'button',className:'bt-round','aria-label':label('Close','关闭'),onClick:close},h(CloseIcon))),
    options.map(([key,en,zh]) => h('button',{key,type:'button',className:'bt-row',onClick:()=>{
      close()
      void change(shelfId(entry),key)
    }}, h('span',null,label(en,zh)),h('span',{className:'bt-row-preview'},when(wakeTime(key,now),now)))),
    h('div',{className:'bt-hint'},label('Work continues. Approvals stay in the inbox.','任务继续执行。待审批请求仍可在收件箱查看。'))
  ),document.body)
}

function Collection({archive=false, paused=false, items, actions, roster, shelf}) {
  const [expanded, set] = useState(false)
  if (!items.length) return null
  const title = paused ? label('Archived','已归档') : archive ? label('Local archive','本机归档') : label('Snoozed','稍后提醒')
  const restore = archive ? label('Restore','恢复') : label('Unsnooze','取消提醒')
  return h('div',{className:'bt-sec hv-collection','data-collapsed':String(!expanded)},
    h('div',{className:'bt-sec-head-wrap'},
      h('button',{type:'button',className:'bt-sec-head','aria-expanded':expanded,onClick:()=>set(!expanded)},
        h('span',{className:'bt-sec-chev','aria-hidden':true},h(ChevronRightIcon)),
        h('span',{className:'bt-sec-title'},title),
        h('span',{className:'bt-sec-count'},items.length))),
    h('div',{className:'bt-sec-body',inert:!expanded || undefined,'aria-hidden':!expanded || undefined},
      h('div',{className:'bt-sec-body-in'},items.map(({kind,item})=>{
        const key = kind + ':' + item.id
        const time = archive ? null : when(shelf.records[key],shelf.now)
        return h('div',{key,className:'hv-held','data-paused':paused || undefined},
          h('button',{type:'button',className:'bt-row',onClick:()=>actions.openSession(item.id),
            onContextMenu:event=>{
              if (roster.readOnly) return
              event.preventDefault()
              actions.openMenu({kind,id:item.id,x:event.clientX,y:event.clientY})
            }},
            kind === 'bot' ? h(BotMark,{bot:item,size:26}) : h(RoomAvatar,{room:item,roster,size:26}),
            h('span',{className:'bt-row-body'},h('span',{className:'bt-row-title'},item.name),
              time && h('span',{className:'bt-row-preview'},time))),
          !(paused && roster.readOnly) && h('button',{type:'button',className:'bt-soft bt-soft-sm',disabled:!!roster.readOnly,
            'aria-label':restore+' '+item.name,onClick:()=>paused ? openLifecycle(item.id,'restore',kind) : change(key,'restore')},restore))
      }))))
}

export function Collections({shelf, actions, roster}) {
  if (!localInbox()) return null
  return h(Fragment,null,
    h(Collection,{items:shelf.snoozed,shelf,actions,roster}),
    h(Collection,{items:['bot','room'].flatMap(kind=>shelf.archived.filter(e=>e.kind===kind && e.item.hiveArchive)),
      shelf,actions,roster,archive:true,paused:true}),
    h(Collection,{items:shelf.archived.filter(e=>!e.item.hiveArchive),shelf,actions,roster,archive:true}),
    shelf.problem && h('div',{className:'bt-error',role:'alert'},
      label('Chat list could not sync.','会话列表同步失败。'),
      h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:reload},label('Retry','重试'))))
}

export function SnoozePicker({shelf, roster}) {
  if (!shelf.choosing || roster.readOnly) return null
  const entry = shelf.chats.find(e=>shelfId(e) === shelf.choosing)
  return entry ? h(Later,{entry}) : null
}
