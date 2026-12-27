// Task picks belong to this desktop composer only. Never parse instructions from
// typed @names, saved text, pasted transcripts or message history.
import {loadPicks,restorePicks,writePicks} from './task-draft.mjs'
import {createElement as h,useEffect,useMemo,useRef,useState} from 'react'
import {ClockIcon,CloseIcon} from './icons.js'
import {Dialog} from './ui/dialog.js'
import {isTransportFailure} from './rpc-error.js'
import {desktopPins} from './sidebar-groups.mjs'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const label=()=>l('Scheduled tasks','定时任务')
const none={items:[]}
const summary=row=>row.bot+' · '+row.name
const stale=()=>l('Check the tasks in Scheduled tasks and select them again.','请在定时任务中核对后重新选择。')
const button=(text,fn,primary=false)=>h('button',{type:'button',className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':''),onClick:fn},text)

export function useRoutineChips(actions,chat,trigger,disabled,report,notify,focus){
  const local=!!chat&&desktopPins()&&typeof actions?.routine==='function'
  const drafts=useRef(new Map())
  const [revision,refresh]=useState(0)
  const saved=useMemo(()=>local?loadPicks(chat):null,[local,chat,revision])
  const [catalog,loaded]=useState(null)
  const state=local?drafts.current.get(chat)??none:none
  const {items,review,notice}=state
  const recovery=!items.length&&saved
  const conflict=()=>report(l('Task draft could not be saved. Reopen the chat and check local storage.','任务草稿保存失败。请重新打开会话并检查本机存储。'))
  useEffect(()=>{
    if(!notice)return
    if(notice.warn)report(notice.text)
    else notify(notice.text)
    if(!items.length)drafts.current.delete(chat)
    else drafts.current.set(chat,{...state,notice:null})
  },[notice,chat])
  const checking=state.busy
  const visible=local&&!disabled&&!review&&!checking&&!recovery&&trigger?.kind==='mention'&&!trigger.quoted&&!trigger.membersOnly
  const update=patch=>{
    const entry={...state,...patch}
    if(!entry.items.length&&!entry.notice&&!entry.busy&&!entry.outcome)drafts.current.delete(chat)
    else drafts.current.set(chat,entry)
    refresh(n=>n+1)
  }
  useEffect(()=>{
    if(!visible){loaded(null);return}
    let live=true
    actions.routine({action:'mention-list',chat}).then(({rows})=>{
      if(live)loaded({chat,rows})
    },()=>{if(live)loaded(null)})
    return ()=>{live=false}
  },[chat,visible,actions?.routine])

  const query=trigger?.query?.trim().toLowerCase()??''
  const menu=visible&&catalog?.chat===chat?catalog.rows
    .filter(row=>row.name.toLowerCase().startsWith(query)&&!items.some(t=>t.id===row.id))
    .map(row=>({
      key:'routine:'+row.id,kind:'insert',routine:row,insertText:'',title:row.name,icon:ClockIcon,section:label(),
      subtitle:[row.bot,row.next&&new Date(row.next).toLocaleString(language(),{dateStyle:'short',timeStyle:'short'})].filter(Boolean).join(' · ')
    })):[]
  const pick=row=>{
    if(checking||review||!menu.some(entry=>entry.routine===row))return false
    if(items.length>=64){report(l('Choose up to 64 tasks.','最多选择 64 项任务。'));return false}
    const next=[...items,row]
    if(!writePicks(chat,state.snapshot??null,next)){conflict();return false}
    report(null)
    update({items:next,snapshot:loadPicks(chat),notice:null})
    return true
  }
  const remove=id=>{
    if(!review&&!checking){
      const next=items.filter(row=>row.id!==id)
      if(!writePicks(chat,state.snapshot,next)){conflict();return}
      update({items:next,snapshot:loadPicks(chat),notice:null})
    }
    focus()
  }
  const refs=items.map(({id,revision})=>({id,revision}))
  const request=(action,props)=>actions.routine({action,chat,items:refs,...props})
  const cancel=()=>{
    if(checking||!review)return
    void request('mention-dismiss',{clientNonce:review.clientNonce}).catch(()=>{})
    update({review:null,...(review.retry?{items:[],notice:{warn:true,text:l('Check deliveries before sending again.','再次发送前请核对投递记录。')}}:{})})
    focus()
  }
  const reviewTasks=async(valid,send,hasText)=>{
    if(review||checking||drafts.current.get(chat)!==state)return
    update({busy:true})
    try{
      const result=await request('mention-preview')
      update({busy:false,review:{...result,valid,send,hasText}})
    }catch{
      update({busy:false,notice:{warn:true,text:stale()}})
    }
  }
  const run=async()=>{
    if(!review||checking||disabled||drafts.current.get(chat)!==state)return
    if(!review.retry&&!review.valid()){
      update({review:null,notice:{warn:true,text:l('Draft changed. Review before sending.','草稿已变化，请重新核对。')}})
      return
    }
    if(!review.retry&&!writePicks(chat,state.snapshot,items,review.clientNonce)){
      update({review:null,notice:{warn:true,text:l('Task selection changed or storage unavailable. Nothing sent.','任务选择已变化或存储不可用，未发送。')}})
      return
    }
    const pending={items:refs,clientNonce:review.clientNonce}
    update({busy:true})
    let result
    try{
      result=await request('mention-run',{clientNonce:review.clientNonce,confirm:true})
    }catch(e){
      if(isTransportFailure(e))update({busy:false,review:{...review,retry:true}})
      else{
        const rejected=e?.code==='bot/stale'&&e.details?.taskPicksRejected===true
        if(rejected)writePicks(chat,pending,[])
        update({busy:false,items:[],review:null,notice:{warn:true,text:rejected?stale():
          l('Check deliveries before sending again.','再次发送前请核对投递记录。')}})
      }
      return
    }
    const delivered=result.state==='delivered'&&result.sent===items.length
    const send=delivered&&review.hasText&&review.valid()
    const message=l('Tasks delivered: ','任务已投递 ')+result.sent+'/'+items.length+
      (!delivered?l('. Check deliveries. No chat message sent.','。请核对投递记录，聊天消息未发送。'):
        review.hasText&&!send?l('. Draft changed or chat closed. Message not sent.','。草稿已变更或会话已关闭，消息未发送。'):'')
    if(delivered)writePicks(chat,pending,[])
    update({busy:false,review:null,items:[],notice:{text:message,warn:!delivered||review.hasText&&!send}})
    if(send)await review.send()
    else if(review.valid())focus()
  }
  const rail=items.length&&!review?h('div',{className:'dsb-quote-rail',role:'list','aria-label':label()},
    items.map(row=>h('div',{key:row.id,className:'dsb-quote-chip',role:'listitem'},
      h('span',{className:'dsb-quote-pill',title:summary(row)},h('span',{className:'dsb-quote-excerpt'},'@'+row.name+' · '+row.bot)),
      h('button',{type:'button',className:'dsb-quote-x',disabled:checking||disabled,
        'aria-label':l('Remove ','移除 ')+summary(row),onClick:()=>remove(row.id)},h(CloseIcon))))):null
  const heading=l('Run scheduled tasks once?','运行一次定时任务？')
  const panel=review?h(Dialog,{variant:'modal',portal:true,focusTrap:true,label:heading,title:heading,onClose:cancel,
    width:'min(480px,100%)',busy:!!checking,className:'hv-pages',
    footer:checking?h('span',{role:'status'},l('Sending…','投递中…')):h('div',{className:'hv-routine-buttons'},
      button(l('Cancel','取消'),cancel),!disabled?button(review.retry?l('Try again','重试'):
        review.hasText?l('Run tasks and send message','运行任务并发送消息'):l('Run tasks','运行任务'),run,true):null)},
    h('div',{className:'hv-page-body hv-mention-review'},
      review.rows.map(row=>h('div',{key:row.id},h('b',null,summary(row)),h('p',null,row.prompt))),
      review.retry?h('span',{role:'alert'},l('No response. Retry checks the same request.','没有收到回执。重试会核对同一请求。')):null)):null
  const resume=async()=>{
    if(!recovery||checking||disabled)return
    update({busy:true})
    try{
      if(saved.clientNonce){
        const result=await actions.routine({action:'mention-status',chat,...saved})
        const text=result.state==='delivered'&&result.sent===saved.items.length?
          l('Tasks delivered: ','任务已投递 ')+result.sent+'/'+saved.items.length+l('. Check the chat before sending any text.','。发送正文前请先核对聊天记录。'):
          result.state==='missing'?l('No receipt found. Check deliveries before resending.','未查到回执。请先核对投递记录。'):
          l('Confirmed: ','已确认 ')+result.sent+'/'+saved.items.length+l('. Check the remaining tasks.','。请核对剩余任务。')
        update({busy:false,outcome:text})
      }else{
        const {rows}=await actions.routine({action:'mention-list',chat})
        const restored=restorePicks(saved,rows)
        if(!restored){update({busy:false,outcome:stale()});return}
        update({busy:false,items:restored,snapshot:saved,outcome:null})
      }
    }catch{
      update({busy:false,outcome:l('Could not check tasks. Try again.','核对任务失败，请重试。')})
    }
  }
  const dismiss=()=>{
    if(checking||!saved)return
    if(!writePicks(chat,saved,[])){conflict();return}
    update({outcome:null})
    focus()
  }
  const receipt=saved?.clientNonce
  const hint=recovery?h('div',{className:'dsb-composer-notice hv-send-recovery',role:'status',
    style:{flexWrap:'wrap',width:'100%',textAlign:'start'}},
    h('span',{style:{flex:'1 1 180px',overflowWrap:'anywhere'}},state.outcome??(receipt?
      l('Task delivery unconfirmed. Checking will not run it again.','任务投递待确认，核对不会重复执行。'):
      l('Saved task selections: ','已保存任务选择 ')+saved.items.length)),
    checking?h('span',null,l('Checking…','正在核对…')):h('div',{className:'hv-routine-buttons'},
      !disabled&&button(receipt?l('Check delivery','核对投递'):l('Restore tasks','恢复任务'),resume),
      button(receipt?l('Dismiss receipt','关闭回执'):l('Discard tasks','放弃任务'),dismiss))):null
  return {menu,pick,rail:hint??rail,panel,reviewTasks,active:!!items.length,
    back:()=>{if(review)cancel();else if(items.length)remove(items.at(-1).id)}}
}
