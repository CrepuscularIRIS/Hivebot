import {createElement as h, useState, Fragment} from 'react'
import {language, t} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {RoomAvatar} from './mark.js'
import {reorderIdList} from '../shared/conversation-order.js'
import {chatMove, joinSnapshot, sameJoin, rowAction, GROUP_LIMIT} from '../shared/hive-roster.mjs'

const text = (en,zh) => language().startsWith('zh') ? zh : en

function submit(ctx, request) {
  if (!request || ctx.readOnly) return
  void ctx.actions.reorderPinned(request).catch(error=>ctx.actions.reportError(error,'section'))
}

export function moveKey(ctx, event, id) {
  const req = chatMove(ctx,id,null,event.key === 'ArrowUp' ? 'before' : 'after')
  if (!req) return
  const i = req.baseOrder.indexOf(id)
  const target = req.baseOrder[i+(req.position === 'before' ? -1 : 1)]
  if (i < 0 || !target) return
  event.preventDefault()
  event.stopPropagation()
  submit(ctx,{...req,targetId:target})
}

export function resetMenu(roster, entry, actions, all, visible, icon) {
  if (roster.readOnly || entry.pinned || entry.hidden) return null
  const ctx = {order:visible, allEntries:all, actions}
  const req = chatMove(ctx,entry.id,null,'reset')
  if (!req || !all.some(({item}) => !item.pinned && item.hiveOrder?.section === req.sectionId &&
    (item.sectionId ?? null) === req.sectionId)) return null
  return [text('Sort this list by activity','本组按最近活动排序'), icon, () => submit(ctx,req)]
}

export function rosterTarget(ctx, active, row, destId, event, drop, update, ask) {
  if (!ctx || ctx.readOnly) return true
  const source = ctx.order.find(e=>e.item.id === active.id)
  const dest = ctx.order.find(e=>e.item.id === destId)
  const action = rowAction(source,dest)
  // Pin movement and genuine section changes stay with the native handlers.
  if (action === 'pin' || action === 'move') return false
  if (!action) { update(null); return true }
  if (action === 'order') {
    const box = row.getBoundingClientRect()
    const pos = event.clientY < box.top + box.height/2 ? 'before' : 'after'
    const move = chatMove(ctx,active.id,destId,pos)
    const valid = move && reorderIdList(move.baseOrder,active.id,destId,pos)
    if (!drop) update(valid ? {kind:'row-line',id:destId,pos} : null)
    else if (valid) submit(ctx,move)
    return true
  }
  if (!drop) update({kind:'row-line',id:destId,pos:action})
  else if (action === 'join') ask(joinSnapshot(source.item,dest.item))
  return true
}

export function dropLabel(pos) {
  if (pos === 'join') return t('Add to group chat')
  if (pos === 'private') return text('Private Bots cannot join','私密 Bot 不能加入群聊')
  if (pos === 'member') return text('Already a member','已在群内')
  if (pos === 'full') return text('Drag limit · 10 members','拖入群聊上限为 10 人')
  return null
}

export function JoinDialog({request, roster, actions, close}) {
  const [pending,setPending] = useState(false)
  const [failed,setFailed] = useState(false)
  const bot = roster.byId[request.bot], room = roster.roomsById[request.room]
  const changed = roster.readOnly || !sameJoin(request,bot,room)
  const title = t('Add to group chat')
  async function add() {
    if (pending || changed || failed) return
    setPending(true)
    try {
      const reply = await actions.updateRoom(request.room,{add:[request.bot], rosterJoin:request})
      if (!reply?.room?.members?.includes(request.bot)) throw new Error('Membership unconfirmed')
      close()
    } catch {
      setFailed(true)
      setPending(false)
    }
  }
  return h(Dialog,{variant:'modal',size:'sm',portal:true,focusTrap:true,title,label:title,
    className:'hv-join',onClose:pending ? undefined : close,
    footer:h(Fragment,null,
      h('button',{type:'button',className:'bt-soft',disabled:pending,onClick:close},t('Cancel')),
      h('button',{type:'button',className:'bt-send bt-soft-sm',disabled:Boolean(pending||failed||changed),onClick:add},
        pending ? text('Adding…','正在添加…') : text('Add member','添加成员')))},
    h('div',{className:'hv-join-body'},
      h('div',{className:'hv-later-head'},room ? h(RoomAvatar,{room,roster,size:36}) : null,
        h('strong',null,request.title),h('span',{className:'bt-tag'},(room?.members.length ?? request.members.length)+' / '+GROUP_LIMIT)),
      h('p',null,text('Add '+request.name+' to this group? All members can read group messages.',
        '将 '+request.name+' 加入群聊？所有成员都能看到群消息。')),
      request.folder || request.extra.length ? h('p',null,text('Group folders','群聊目录'),' · ',
        [request.folder,...request.extra].filter(Boolean).join(' · ')) : null,
      request.permission ? h('p',null,text('Group permissions','群聊权限'),' · ',request.permission) : null,
      !pending && (changed || failed) ? h('p',{role:'alert'},changed
        ? text('The group or Bot changed. Close and drag again.','群聊或 Bot 已变化，请关闭后重新拖入。')
        : text('Could not confirm the change. Check the group before retrying.','未能确认是否已加入，请先检查群成员再重试。')) : null))
}
