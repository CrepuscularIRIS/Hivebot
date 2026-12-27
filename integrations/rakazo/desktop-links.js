import {createElement as h,Fragment,useEffect,useRef,useState} from 'react'
import {Dialog} from './ui/dialog.js'
import {language,t} from './i18n.js'
import {flushDrafts} from './draft-keep.js'
import {hasUnsentReloadRisk} from './reload-action.js'
import {change,snapshot,stateOf} from './inbox-store.mjs'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const sections={overview:'Overview',general:'General',account:'Account',appearance:'Appearance',
  models:'Models',bots:'Bots',groups:'Group chats',schedules:'Scheduled tasks',connectors:'Connectors',
  computer:'Computer use',plugins:'Plugins',usage:'Usage',shortcuts:'Shortcuts',browser:'Browser',
  capabilities:'Capabilities',phone:'Phone'}
const request=req=>globalThis.dsBotApp.spaces(req)

export async function copyLocalLink(kind,id){
  const {active,profile}=await request({op:'link'})
  if(!profile || !active || !/^[A-Za-z0-9_-][A-Za-z0-9_.:-]{0,159}$/.test(id))throw Error('Unavailable')
  const url='hivebot://'+profile+'/app/'+(kind==='room'?'g/':'')+id+'?space='+active
  await navigator.clipboard.writeText(url)
}

// Resolve the current roster at click time, including the archive and visibility filters.
function resolve(data,roster){
  const {target}=data.link
  const {kind,space,id,page}=target
  if(kind==='invalid')return {error:l('Invalid local link. Check the profile and address.','本机链接无效，请核对环境和地址。')}
  const row=data.rows.find(r=>r.id===space&&!r.archived)
  if(!row || roster.readOnly)return {error:l('Space unavailable or access denied.','空间不可用或没有访问权限。')}
  if(space!==data.active)return {switchTo:row,label:row.name}
  if(kind==='home')return {label:l('Chats','聊天')}
  if(kind==='settings')return {label:t(sections[page])}
  const items=kind==='room'?roster.roomsById:roster.byId
  const item=items && Object.hasOwn(items,id) && items[id]
  if(snapshot().problem || !item || !item.name || item.hidden || item.archived || item.deleted || stateOf(roster,kind,id)==='archived')
    return {error:l('Chat unavailable. It may be archived, removed or private.','会话不可用，可能已归档、删除或没有访问权限。')}
  return {label:item.name}
}

export function LocalLink({roster,actions,setPane}){
  const [data,setData]=useState(null)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const lock=useRef(false)
  const live=useRef(roster)
  live.current=roster
  useEffect(()=>{
    const bridge=globalThis.dsBotApp
    if(!bridge?.onLocalLink)return
    let stopped=false,turn=0
    const check=async()=>{
      const seq=++turn
      try{
        const result=await request({op:'link'})
        if(result?.link && ['bot','room'].includes(result.link.target.kind))await change()
        if(!stopped && seq===turn && result?.link){
          setData(result)
          setError('')
        }
      }catch{/* A new main frame checks again on mount. */}
    }
    const off=bridge.onLocalLink(check)
    window.addEventListener('hive-link-queued',check)
    void check()
    return ()=>{stopped=true;off();window.removeEventListener('hive-link-queued',check)}
  },[])
  if(!data)return null
  const {ticket,target}=data.link
  const found=resolve(data,roster)
  const blocked=found.error||error
  const expired=l('The link expired or changed. Open it again.','链接已过期或发生变化，请重新打开。')
  const close=async()=>{
    if(lock.current)return
    lock.current=true
    try{await request({op:'consume',ticket,cancel:true})}
    catch{/* A closing frame cannot consume a ticket. */}
    finally{lock.current=false;setData(d=>d?.link.ticket===ticket?null:d)}
  }
  async function follow(){
    if(lock.current||blocked)return
    lock.current=true
    setBusy(true)
    try{
      const fresh=resolve(data,live.current)
      if(fresh.error || fresh.label!==found.label)return setError(expired)
      flushDrafts()
      if(fresh.switchTo){
        if(hasUnsentReloadRisk())return setError(l('Save drafts and attachments before switching.','请先保存草稿和附件。'))
        const id=fresh.switchTo.id
        const reply=await request({op:'prepare',id,ticket})
        if(!reply.confirmation || hasUnsentReloadRisk())return setError(l('Finish tasks, approvals and drafts before switching.','切换前请先处理任务、审批和草稿。'))
        const result=await request({op:'switch',id,ticket,confirmation:reply.confirmation})
        if(!result.switching)setError(expired)
        return
      }
      const result=await request({op:'consume',ticket})
      const last=resolve(data,live.current)
      if(!result.ok || last.error || last.label!==found.label)return setError(expired)
      setData(d=>d?.link.ticket===ticket?null:d)
      setPane('chats')
      if(target.kind==='settings')actions.openSettings(target.page)
      else{
        actions.closeSettings?.()
        actions.selectPanel?.(null)
        if(target.kind==='home'){
          actions.setSidebarPref?.('open')
          actions.setPanelYield?.(false)
        }else actions.openSession(target.id)
      }
    }catch{setError(expired)}
    finally{setBusy(false);lock.current=false}
  }
  const space=data.rows.find(row=>row.id===target.space)?.name
  const category={bot:'Bot',room:l('Group chat','群聊'),settings:l('Settings','设置'),home:l('Home','首页')}
  const detail=found.switchTo?l('Local space','本机空间'):space+' · '+category[target.kind]
  const action=found.switchTo?l('Switch space','切换空间'):l('Open','打开')
  return h(Dialog,{portal:true,className:'hv-local-link',label:l('Local link','本机链接'),
    title:l('Local link','本机链接'),onClose:close,focusTrap:true,busy,
    footer:h(Fragment,null,
      h('button',{className:'bt-soft bt-soft-sm',onClick:close,disabled:busy},blocked?t('Close'):t('Cancel')),
      !blocked && h('button',{className:'bt-fb-primary',onClick:follow,disabled:busy},action))},
    h('div',{className:'hv-spaces-content'},
      blocked?h('p',{role:'alert',className:'bt-error'},blocked):
        h(Fragment,null,h('div',{className:'hv-link-target'},
          h('small',{dir:'auto'},detail),h('strong',{dir:'auto'},found.label)),
          h('p',null,found.switchTo?
            l('Switch local spaces and restart Hive Desk? Review the destination again after switching.',
              '切换本机空间并重启 Hive Desk？切换后请再次确认目标。'):
            l('Open on this device. No message will be sent.','在此设备打开，不会发送消息。')))))
}
