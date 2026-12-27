import { createElement as h, useEffect, useState, useSyncExternalStore } from 'react'
import { createPortal } from 'react-dom'
import { language } from './i18n.js'
import { Dialog } from './ui/dialog.js'
import { LayersIcon, TrashIcon } from './icons.js'
import { openLifecycle, snapshot, subscribe } from './lifecycle-state.mjs'

const tr = (en, zh) => language().startsWith('zh') ? zh : en

export function LifecycleDialog({actions, roster}) {
  const request = useSyncExternalStore(subscribe, snapshot, snapshot)
  return request && createPortal(h(Preview, {
    key:request.intent + request.id, request, actions, readOnly:!!roster.readOnly
  }), document.body)
}

function Preview({request, actions, readOnly}) {
  const [view, show] = useState(null)
  const [error, fail] = useState('')
  const [saving, busy] = useState(false)
  const [attempt, retry] = useState(0)
  useEffect(() => {
    let live = true
    actions.botLifecycle({...request,action:'preview'}).then(data => {
      if (live) show(data)
    }, e => { if (live) fail(e.message || String(e)) })
    return () => { live = false }
  }, [request, attempt])
  const close = () => { if (!saving && snapshot() === request) openLifecycle(null) }
  const removing = request.intent === 'delete'
  const restoring = request.intent === 'restore'
  const group = request.kind === 'room'
  const retired = view?.rooms.filter(r=>r.dissolve) ?? []
  const kept = view?.rooms.filter(r=>!r.dissolve) ?? []
  const title = group
    ? removing ? tr('Delete group','删除群聊') : restoring ? tr('Restore group','恢复群聊') : tr('Archive group','归档并停用群聊')
    : removing ? tr('Delete Bot','删除 Bot') : restoring ? tr('Restore Bot','恢复 Bot') : tr('Archive Bot','归档并停用 Bot')
  const confirm = async () => {
    if (!view || saving || readOnly) return
    busy(true)
    try {
      await actions.botLifecycle({...request,action:'commit',token:view.token})
      close()
    } catch (e) {
      show(null)
      fail(e.message || String(e))
    } finally { busy(false) }
  }
  const hint = group
    ? removing ? tr('Remove this group, chat and group tasks. The Bots and workspace files stay. This cannot be undone.',
      '将移除本群、群聊和群计划。保留 Bot 及工作区文件。删除无法撤销。')
    : restoring ? tr('Restore this chat together with archived members and the tasks paused by archiving.',
      '恢复该群聊及已归档的成员，重新启用归档时暂停的计划。')
    : tr('Stop this group and pause its tasks. Keep members and history. Private chats stay available.',
      '停止本群运行并暂停群计划，保留成员和历史。成员私聊不受影响。')
    : removing
    ? tr('Remove the chat and instruction history. DS-Bot archives memory and keeps workspace files. This cannot be undone.',
      '将移除会话和指令历史。DS-Bot 归档记忆，工作区文件保留。删除无法撤销。')
    : restoring ? tr('Keep membership and history. Resume only the tasks paused by this archive.',
      '保留群成员关系和历史。仅重新启用归档时暂停的计划。')
    : tr('Stop the direct chat, unpin and pause tasks. Keep history, files and group membership. You can restore this Bot later.',
      '停止私聊运行、取消置顶并暂停计划。保留历史、文件和群成员关系。可随时恢复。')
  return h(Dialog,{variant:'palette',className:'bt-palette hv-life',label:title,onClose:close,focusTrap:true},
    h('div',{className:'hv-later-head'},h(removing ? TrashIcon : LayersIcon),h('strong',null,title),
      h('span',{className:'bt-row-title'},view?.name)),
    error ? h('div',{className:'bt-error',role:'alert'},error) :
    !view ? h('div',{role:'status'},tr('Checking impact…','正在检查影响…')) :
    h('div',{className:'hv-life-details'},
      h('div',null,hint),
      view.busy && h('strong',null,tr('Work is running.','仍有工作在运行。')),
      ['pausing','restoring'].includes(view.phase) && h('strong',null,tr('Previous change incomplete.','上次操作尚未完成。')),
      group && h('section',null,
        h('strong',null,tr('Members','成员'),' · ',view.members.length),
        h('div',null,view.members.join(tr(', ','、')))),
      view.restoring.length>0 && h('section',null,
        h('strong',null,tr('Also restore','一并恢复'),' · ',view.restoring.length),
        h('div',null,view.restoring.join(tr(', ','、')))),
      !group && retired.length>0 && h('section',{className:'hv-life-loss'},
        h('strong',null,tr('Delete groups','同时删除群聊'),' · ',retired.length),
        h('div',null,tr('Fewer than two active Bots would remain. Chats and group tasks will be removed.',
          '这些群将不足两名活跃 Bot，群聊记录和群计划也会移除。')),
        retired.map(r=>h('div',{key:r.id},r.name))),
      !group && kept.length>0 && h('section',null,
        h('strong',null,tr('Keep groups','保留的群聊'),' · ',kept.length),
        kept.map(r => h('div',{key:r.id},r.name, r.admin && (removing ? tr(' · Admin cleared',' · 管理员将清空') : tr(' · Admin',' · 管理员'))))),
      h('section',null,
        h('strong',null,removing ? tr('Linked tasks','关联计划') : restoring ? tr('Resume tasks','重新启用') : tr('Pause tasks','暂停计划'),' · ',view.tasks.length),
        view.tasks.map((t,i) => h('div',{key:i},t.title,t.group && ' · '+t.group)))),
    h('div',{className:'hv-life-actions'},
      h('button',{type:'button',className:'bt-soft',disabled:saving,onClick:close},tr('Cancel','取消')),
      error ? h('button',{type:'button',className:'bt-soft',onClick:()=>{fail('');retry(attempt+1)}},tr('Refresh preview','刷新预览'))
        : h('button',{type:'button',disabled:saving || !view || readOnly,
          className:removing ? 'bt-soft hv-life-delete' : 'bt-soft hv-life-confirm',onClick:confirm},saving ? tr('Applying…','正在处理…') :
            removing && !group && retired.length ? tr('Delete Bot and groups','删除 Bot 和群聊') : title)))
}
