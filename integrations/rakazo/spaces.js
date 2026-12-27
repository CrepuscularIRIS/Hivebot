import { createElement as h, Fragment, useEffect, useState } from 'react'
import { Dialog } from './ui/dialog.js'
import { ArchiveIcon, CheckIcon, ChevronDownIcon, LayersIcon, PencilIcon, PlusIcon } from './icons.js'
import { language, t } from './i18n.js'
import { flushDrafts } from './draft-keep.js'
import { hasUnsentReloadRisk } from './reload-action.js'

const l = (en, zh) => language().startsWith('zh') ? zh : en

function problem(code) {
  switch(code) {
    case 'duplicate': return l('That name is already in use. Check archived spaces too.', '名称已被使用，请同时检查已归档空间。')
    case 'pendingLink': return l('Finish the pending link first.', '请先处理待确认的链接。')
    case 'invalidLink': return l('Check the local link.', '请核对本机链接。')
    case 'name': return l('Enter a name of 1–42 characters.', '请输入 1 至 42 个字符的名称。')
    case 'busy': return l('Finish running tasks and pending requests first.', '请先结束运行中的任务并处理待审批事项。')
    case 'draft': return l('Save unfinished messages and attachments first.', '请先保存未发出的消息和附件。')
    case 'expired': return l('Confirmation expired. Select the space again.', '确认已过期，请重新选择空间。')
    case 'protected': return l('The original and current spaces cannot be archived.', '不能归档初始空间或当前空间。')
    default: return l('Space unavailable. Check the local profile and retry.', '空间不可用，请检查本地配置目录后重试。')
  }
}

export function SpacePicker({readOnly}) {
  const [data,setData]=useState(null)
  const [open,setOpen]=useState(false)
  const [busy,setBusy]=useState(false)
  const [edit,setEdit]=useState(null)
  const [name,setName]=useState('')
  const [error,setError]=useState('')
  const [leaving,setLeaving]=useState(false)
  const current=data?.rows.find(row=>row.id===data.active)
  const title=l('Local spaces','本机空间')
  const close=()=>{ if (!busy) { setOpen(false); setEdit(null); setError('') } }
  const form=(op,row)=>{setError('');setEdit({op,row});setName(row?.name??'')}
  async function act(op,row) {
    if (busy || (readOnly && op!=='list')) return
    setBusy(true)
    setError('')
    try {
      if (op==='switch' || op==='prepare') {
        flushDrafts()
        if (hasUnsentReloadRisk()) { setError('draft'); return }
      }
      const reply=await globalThis.dsBotApp.spaces({
        op,id:row?.id,value:op==='offer'?name.trim():undefined,name:op==='offer'?undefined:op==='archive' ? row.name : name.trim(),
        confirmation:op==='switch' ? edit?.confirmation : undefined,
      })
      if (reply?.error) {
        if (op==='switch') setEdit(null)
        setError(reply.error)
      } else if (reply?.queued) {
        setOpen(false)
        setEdit(null)
        setName('')
        window.dispatchEvent(new Event('hive-link-queued'))
      } else if (op==='prepare' && reply.confirmation) {
        setEdit({op:'switch',row,confirmation:reply.confirmation})
      } else if (reply?.switching) {
        setLeaving(true)
      } else if (reply?.rows) {
        setData(reply)
        setEdit(null)
      } else setError('storage')
    } catch { setError('storage') }
    finally { setBusy(false) }
  }
  useEffect(()=>{void act('list')},[])
  const disabled=busy || leaving || readOnly || !data
  const button=(text,fn,icon,primary=false)=>h('button',{type:'button',className:primary?'bt-fb-primary':'bt-soft bt-soft-sm',
    disabled,onClick:fn},icon?h(icon):null,text)
  const iconButton=(text,icon,fn)=>h('button',{type:'button',className:'bt-round',disabled,
    'aria-label':text,title:text,onClick:fn},h(icon))
  const entry=row=>{
    const active=row.id===data.active
    return h('div',{key:row.id,className:'hv-space-row','data-active':active},
      h('button',{type:'button',className:'hv-space-open',disabled:active||disabled||row.archived,
        onClick:()=>act('prepare',row)},
        h(LayersIcon),h('span',null,row.name),
        active?h('small',null,h(CheckIcon),l('Current','当前')):null),
      row.archived ? button(l('Restore','恢复'),()=>act('restore',row)) : h(Fragment,null,
        iconButton(l('Rename ','重命名 ')+row.name,PencilIcon,()=>form('rename',row)),
        !active&&row.id!=='main' ? iconButton(l('Archive ','归档 ')+row.name,ArchiveIcon,()=>form('archive',row)) : null))
  }
  const manage=edit?.op==='create'||edit?.op==='rename'
  const link=edit?.op==='offer'
  const openLink=l('Open local link','打开本机链接')
  const action=link?openLink:edit?.op==='switch' ? l('Switch space','切换空间') : edit?.op==='archive'
    ? l('Archive space','归档空间') : edit?.op==='rename' ? l('Rename space','重命名空间') : l('New private space','新建私有空间')
  const archived=data?.rows.filter(row=>row.archived)??[]
  const hint=link ? l('Paste a link copied from a chat on this device. Review the destination before opening.', '粘贴从本机聊天右键菜单复制的链接，确认目标后再打开。')
    : edit?.op==='switch' ? l('The desktop will restart in this space. Only the selected team runs.', '桌面将重启并打开此空间。只有选中的团队会运行。')
    : edit?.op==='archive' ? l('The profile stays on disk. You can restore it here.', '文件和会话保留在本机，可在此处恢复。')
    : l('Each space has its own chats, model keys, permissions and Hive Desk.', '每个空间单独保存会话、模型密钥、权限和 Hive Desk。')
  return h(Fragment,null,
    h('button',{type:'button',className:'hv-space-trigger',title:title,'aria-label':title,'aria-expanded':open,
      onClick:()=>{setOpen(true);void act('list')}},
      h('strong',null,current?.name??title),h(ChevronDownIcon)),
    open ? h(Dialog,{portal:true,className:'hv-spaces',title:edit?action:title,label:title,
      onClose:leaving?null:close,focusTrap:true,busy:busy||leaving,
      footer:leaving ? h('span',{role:'status'},l('Opening space…','正在打开空间…')) :
        edit ? h(Fragment,null,
          button(t('Cancel'),()=>{setEdit(null);setError('')}),
          button(manage?t('Save'):action,()=>act(edit.op,edit.row),null,true)) :
        h(Fragment,null,
          globalThis.dsBotApp?.onLocalLink ? button(openLink,()=>form('offer')) : null,
          button(action,()=>form('create'),PlusIcon))},
      h('div',{className:'hv-spaces-content'},
        h('p',null,hint),
        !edit && globalThis.dsBotApp?.softwareGraphics ? h('p',{role:'status',className:'bt-set-hint'},
          l('Graphics recovery · This space is using software rendering after a GPU failure. A new build or kernel will retry hardware acceleration.',
            '图形恢复 · GPU 异常后，此空间已启用软件渲染。更换构建或更新系统内核后会重试硬件加速。')) : null,
        error?h('div',{role:'alert',className:'bt-error'},problem(error)):null,
        manage||link ? h('input',{autoFocus:true,className:'bt-input',value:name,
          ...(link?{placeholder:'hivebot://…',maxLength:385,autoComplete:'off',spellCheck:false}:{}),
          'aria-label':link?openLink:l('Space name','空间名称'),
          disabled,onChange:e=>setName(e.target.value),onKeyDown:e=>{
            if(e.key==='Enter'&&!e.nativeEvent.isComposing){e.preventDefault();void act(edit.op,edit.row)}
          }}) : edit ? h('strong',null,edit.row.name) : h(Fragment,null,
            data?.rows.filter(row=>!row.archived).map(entry),
            archived.length ? h('details',null,h('summary',null,l('Archived','已归档')+' · '+archived.length),archived.map(entry)) : null))) : null)
}
