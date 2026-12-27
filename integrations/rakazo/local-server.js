import {createElement as h,useEffect,useState} from 'react'
import {flushDrafts,readDraftSnapshot} from './draft-keep.js'
import {hasUnsentReloadRisk} from './reload-action.js'
import {language} from './i18n.js'

const zh=()=>language().startsWith('zh')
const l=(en,cn)=>zh()?cn:en
function portMessage({port,previous}){
  return l('Port '+previous+' was unavailable. Using '+port+' instead.',
    '端口 '+previous+' 不可用，已切换到 '+port+'。')
}

let announced=false
export function useServerNotice(ready,actions){
  useEffect(()=>{
    const server=globalThis.dsBotApp?.localServer
    if(!ready||!server||announced)return
    let live=true,timer,tries=0
    const show=()=>{
      if(!live||announced||document.hidden)return
      void server({op:'status'}).then(info=>{
        if(!live||announced)return
        if(info.error&&++tries<20){timer=setTimeout(show,250);return}
        if(!info.previous)return
        announced=true
        actions.notice(portMessage(info),{tone:'info'})
      }).catch(()=>{})
    }
    document.addEventListener('visibilitychange',show)
    show()
    return ()=>{live=false;clearTimeout(timer);document.removeEventListener('visibilitychange',show)}
  },[ready,actions])
}

function draftTexts(roster){
  const ids=new Set([...roster.bots.map(b=>b.id),...(roster.rooms??[]).map(r=>r.id),
    ...(roster.agents??[]).flatMap(a=>a.sessions??[])])
  const rows=[]
  for(const chatId of ids){
    const saved=readDraftSnapshot(chatId)
    if(!saved)continue
    if(saved.pendingSend||saved.quotes.length)return null
    if(saved.text)rows.push({chatId,part:saved.part,text:saved.text})
  }
  return rows
}

export function LocalServerSection({Section,Row,readOnly,roster}){
  const server=globalThis.dsBotApp.localServer
  const [state,display]=useState(null)
  const [error,report]=useState('')
  const [confirmation,confirm]=useState(null)
  const [busy,wait]=useState(false)
  async function act(op){
    wait(true)
    report('')
    try{
      let drafts
      if(op==='prepare'||op==='stop'){
        flushDrafts()
        if(hasUnsentReloadRisk()||!(drafts=draftTexts(roster))){
          confirm(null);report('draft');return
        }
      }
      const reply=await server({op,confirmation,zh:zh(),drafts:op==='stop'?drafts:undefined})
      confirm(reply.confirmation??null)
      if(reply.error)report(reply.error)
      if(reply.port)display(reply)
    }catch{report('unknown');confirm(null)}
    finally{wait(false)}
  }
  useEffect(()=>{void act('status')},[])
  useEffect(()=>{
    if(!confirmation)return
    const timer=setTimeout(()=>{confirm(null);report('expired')},30000)
    return ()=>clearTimeout(timer)
  },[confirmation])
  const message=error==='draft'?l('Save unsent attachments or quotes and finish pending sends before stopping.',
    '请先处理未发送的附件、引用和待发送消息。'):
    error==='busy'?l('Finish active tasks and approvals first.','请先处理运行中的任务和审批。'):
    error==='readonly'?l('Use the primary window.','请在主窗口操作。'):
    error==='expired'?l('Confirmation expired. Try again.','确认已过期，请重试。'):
    l('Could not verify the server. Try again.','无法确认本机服务状态，请重试。')
  const button=(op,text)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',
    disabled:busy||(readOnly&&op!=='status'),onClick:()=>act(op)},text)
  return h(Section,{title:l('Local server','本机服务')},
    h(Row,{label:state?'127.0.0.1:'+state.port:l('This computer','此电脑'),
      hint:state?.previous?portMessage(state):l('Serves the team window on this computer only.','仅向此电脑上的团队窗口提供服务。')},
      !state?button('status',l('Refresh','刷新')):confirmation?null:button('prepare',l('Stop server','停止服务'))),
    confirmation&&h(Row,{label:l('Stop the local server?','停止本机服务？'),
      hint:l('The team window will close. Scheduled tasks pause until you start the server again.',
        '团队窗口将关闭。服务重新启动前，计划任务暂停运行。')},
      button('cancel',l('Cancel','取消')),button('stop',l('Confirm stop','确认停止'))),
    error&&h('div',{role:'alert',className:'bt-set-row'},h('span',{className:'bt-set-hint'},message)))
}
