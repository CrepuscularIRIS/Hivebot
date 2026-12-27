import {createElement as h,useEffect,useRef,useState} from 'react'
import {language,t} from './i18n.js'
import {call as request} from './api.js'
import {SelectMenu} from './ui/controls.js'
import {ChevronRightIcon} from './icons.js'
import {currentPart} from './text.js'

const l=(en,cn)=>language().startsWith('zh')?cn:en
const ask=body=>request('hive-teach',body)
const btn=(text,onClick,disabled=false,primary=false)=>h('button',{type:'button',onClick,disabled,
  className:primary?'bt-send bt-create-go':'bt-soft bt-soft-sm'},text)
const hint=text=>h('div',{className:'bt-set-hint'},text)
const names=()=>({
  whenToUse:l('When to use','使用场景'),inputs:l('Inputs','所需输入'),steps:l('Steps','步骤'),
  howToCheck:l('How to check','检查方法'),whatToReturn:l('What to return','返回内容'),
  approvalBoundaries:l('Approval boundaries','审批边界'),failureHandling:l('Failure handling','失败处理')
})
function field(label,value,patch,options={}){
  const {rows,maxLength}=options
  return h('label',{key:label,className:'bt-field'},h('span',{className:'bt-field-label'},label),
    h(rows?'textarea':'input',{className:rows?'bt-input bt-input-area':'bt-input',value,rows,maxLength,
      'aria-label':label,autoComplete:'off',onChange:e=>patch(e.target.value)}))
}

export function useTeaching({roster,sid,actions,manual,readOnly,point,call,canvas,close,release}){
  const bots=roster.bots.filter(b=>!b.hiveArchive)
  const preferred=bots.find(b=>currentPart(b)===sid)??bots.find(b=>b.id===roster.mainBotId)??bots[0]
  const [botId,choose]=useState(preferred?.id)
  const bot=bots.find(b=>b.id===botId)
  const [page,go]=useState(''),[list,rows]=useState([]),[goal,write]=useState('')
  const [item,set]=useState(null),[editing,edit]=useState(false),[confirm,remove]=useState(false)
  const [busy,wait]=useState(false),[error,note]=useState(''),[caption,annotate]=useState('')
  const [live,render]=useState(null),[masked,mask]=useState(true),[time,tick]=useState(Date.now())
  const active=useRef(),present=useRef(true),pending=useRef(false),finish=useRef(),original=useRef()
  const failure=()=>l('Could not save or open this skill. Check control, the name and your access, then retry.',
    '未能打开或保存技能。请检查接管状态、名称和权限后重试。')
  async function run(task){
    if(pending.current)return
    pending.current=true;wait(true);note('')
    try{await task()}catch{note(failure())}finally{pending.current=false;wait(false)}
  }
  function open(row){
    original.current=row;set(row);edit(false);remove(false);go('detail')
  }
  const library=id=>run(async()=>{
    const next=await ask({op:'list',botId:id})
    choose(id);rows(next);go('list');write('');remove(false)
  })
  async function observe(summary){
    const result=await call({op:'observe'})
    if(!result.hash)throw Error()
    return {hash:result.hash,summary}
  }
  function begin(){
    return run(async()=>{
      const snapshot=await observe('')
      if(!present.current)return
      const start=await ask({op:'start',botId,goal})
      const trace={id:start.id,botId}
      if(!present.current)return ask({...trace,op:'discard'})
      const session={trace,chain:Promise.resolve(),closed:false}
      active.current=session
      mask(true);annotate('');tick(Date.now());render(start);go('')
      session.chain=ask({...trace,op:'snapshot',snapshot}).then(render).catch(()=>{session.partial=true})
      requestAnimationFrame(()=>canvas.current?.focus())
    })
  }
  // Deliver to the dedicated display first. Append only accepted input in
  // submission order, even when the IPC acknowledgements arrive out of order.
  async function deliver(req){
    const session=active.current
    if(!session)return call(req)
    if(session.closed)return {error:'expired'}
    const result=call(req)
    const input=req.op==='text'&&masked?{op:'text',sensitive:true,text:''}:
      req.op==='text'?{...req,sensitive:false}:req
    session.chain=session.chain.then(async()=>{
      if(!(await result).ok)return
      const updated=await ask({...session.trace,op:'appendEvent',input})
      if(session===active.current){
        render(updated)
        if(updated.events+updated.snapshots>=299)void finish.current()
      }
    }).catch(()=>{session.partial=true;note(l('Recording incomplete. Stop and review.','录制不完整，请停止并检查。'))})
    return result
  }
  const capture=()=>run(async()=>{
    const session=active.current
    if(!session||session.closed)return
    const snapshot=await observe(caption)
    await session.chain
    if(session.closed)return
    render(await ask({...session.trace,op:'snapshot',snapshot}))
    annotate('');canvas.current?.focus()
  })
  async function stop(discard=false,leaving=false){
    const session=active.current
    if(!session||session.closed)return
    session.closed=true
    wait(true)
    try{
      await session.chain
      const snapshot=!discard&&!leaving&&manual?await observe(caption).catch(()=>null):null
      const result=await ask({...session.trace,op:discard?'discard':'stop',snapshot})
      active.current=null
      if(leaving)return
      render(null);release();note('');write('')
      if(!discard)open(result)
      if(session.partial&&!discard)note(l('Some actions were not recorded. Check the steps.','部分操作没有记录，请检查步骤。'))
    }catch{
      session.closed=false
      if(!leaving)note(failure())
    }finally{if(!leaving)wait(false)}
  }
  finish.current=stop
  useEffect(()=>{
    present.current=true
    return ()=>{present.current=false;void finish.current(false,true)}
  },[])
  useEffect(()=>{
    if(!live)return
    if(!manual){void finish.current();return}
    const timer=setInterval(()=>{
      tick(Date.now())
      if(Date.now()>=live.expiresAt)void finish.current()
    },1000)
    return ()=>clearInterval(timer)
  },[manual,live?.id])
  const update=(op,extra={})=>run(async()=>{
    const result=await ask({botId,op,id:item.id,revision:item.revision,...extra})
    if(op==='remove'){rows(list.filter(r=>r.id!==item.id));go('list');return}
    if(op==='testRun'||op==='run'){
      if(manual)release()
      try{
        await actions.send(result.sessionId,result.prompt)
        close();actions.openSession(botId)
      }catch{note(l('Run not confirmed. Check the chat and model before retrying.','未确认试跑结果，请检查聊天和模型再重试。'))}
      return
    }
    open(result)
  })
  const save=op=>update(op,{name:item.name,playbook:item.playbook})
  const back=()=>{
    note('')
    if(page==='detail'&&editing){open(original.current);return}
    if(page==='detail'){void library(botId);return}
    go('')
  }
  const seconds=live?Math.max(0,Math.ceil((live.expiresAt-time)/1000)):0
  const countdown=Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0')
  const button=live?btn(l('Stop recording','停止录制'),()=>stop(),busy,true):
    btn(page?l('Back','返回'):l('Teach a task','示教技能'),()=>page?back():library(botId),busy||point||!botId||readOnly)
  const alert=error?h('div',{className:'bt-error',role:'alert'},error):null
  const bar=live?h('div',{className:'hv-teach-bar'},
    h('strong',null,l('Recording','录制中')+' · '+bot?.name+' · '+countdown),
    h('span',{'aria-live':'polite'},l('Actions ','操作 ')+live.events+' · '+l('Snapshots ','快照 ')+live.snapshots),
    h('label',null,h('input',{type:'checkbox',checked:masked,onChange:e=>mask(e.target.checked)}),l('Protect input','隐藏输入')),
    h('input',{className:'bt-input',value:caption,maxLength:240,placeholder:l('Checkpoint note','检查点说明'),
      'aria-label':l('Checkpoint note','检查点说明'),onChange:e=>annotate(e.target.value)}),
    btn(l('Snapshot','添加快照'),capture,busy||live.snapshots>=32),
    btn(l('Discard','放弃'),()=>stop(true),busy),alert):!page?alert:null
  if(!page)return {button,bar,deliver,busy,recording:!!live}
  const status=r=>r.status==='saved'?l('Saved','已保存'):l('Draft','草稿')
  const picker=()=>h('div',{className:'hv-teach-stack'},
    h('div',{className:'hv-t-top'},h('strong',null,l('Teach a task','示教技能')),
      h(SelectMenu,{value:botId,onChange:library,disabled:busy,'aria-label':l('Bot','成员'),
        options:bots.map(b=>({value:b.id,label:b.name}))})),
    hint(l('Take control and demonstrate on Hive Desk. Text is hidden by default. Snapshots keep notes and fingerprints only.',
      '接管后在独立桌面演示。默认隐藏输入内容，快照只保留说明和画面指纹。')),
    field(l('Goal','目标'),goal,write,{maxLength:4000}),
    h('div',{className:'hv-t-top'},
      hint(manual?l('Stop within 10 min · 60 s idle ends control','最长 10 分钟 · 空闲 60 秒结束接管'):
        l('Take control above to start.','请先在上方接管桌面。')),
      btn(l('Start recording','开始录制'),begin,busy||!manual||!goal.trim()||!bot,true)),
    h('strong',null,l('Taught skills','已示教的技能')+' · '+list.length),
    list.map(r=>h('button',{type:'button',key:r.id,className:'hv-t-option',disabled:busy,
      onClick:()=>run(async()=>open(await ask({op:'get',botId,id:r.id})))},
      h('span',null,r.name),h('span',{className:'bt-set-hint'},status(r)),h(ChevronRightIcon))))
  const detail=()=>{
    const book=item.playbook
    const valid=!!(item.name.trim()&&book.steps.some(s=>s.trim())&&book.whenToUse.trim()&&book.approvalBoundaries.trim()&&book.failureHandling.trim())
    return h('div',{className:'hv-teach-stack'},
      h('div',{className:'hv-t-top'},h('strong',null,bot?.name+' · '+status(item)),hint(l('Snapshots ','快照 ')+item.snapshots.length)),
      editing?field(t('Name'),item.name,value=>set({...item,name:value}),{maxLength:80}):h('strong',null,item.name),
      h('div',{className:'hv-teach-buttons'},editing?btn(l('Keep draft','保存草稿'),()=>save('updateDraft'),busy||!valid):
        btn(t('Edit'),()=>{edit(true);remove(false)},busy),
        !editing&&item.canUndo?btn(l('Undo edit','撤销修改'),()=>update('undo'),busy):null,
        !editing?btn(l('Try it','试跑'),()=>update('testRun'),busy):null,
        !editing&&item.status==='saved'?btn(l('Run skill','执行技能'),()=>update('run'),busy,true):
          btn(l('Save skill','保存技能'),()=>save('save'),busy||!valid,true),
        !editing?btn(confirm?l('Confirm removal','确认移除'):t('Remove'),()=>confirm?update('remove'):remove(true),busy):null,
        confirm?btn(t('Cancel'),()=>remove(false)):null),
      hint(l('Trying sends the steps to this Bot with a safe-test instruction. Normal model charges and approvals apply.',
        '试跑会将步骤和安全测试要求发送给此 Bot，仍需审批并可能产生模型用量。')),
      Object.entries(names()).map(([key,label])=>{
        const lines=Array.isArray(book[key]),value=lines?book[key].join('\n'):book[key]
        return editing?field(label,value,v=>set({...item,playbook:{...book,[key]:lines?v.split('\n'):v}}),{rows:key==='steps'?5:2}):
          h('div',{key},h('span',{className:'bt-field-label'},label),
            h('div',{className:'hv-teach-copy'},key==='steps'?book.steps.map((s,i)=>(i+1)+'. '+s).join('\n'):value||'—'))
      }),
      h('details',null,h('summary',null,l('Checkpoints','检查点')),item.snapshots.map((s,i)=>h('div',{key:i},s.summary+' · '+s.hash.slice(0,10)))))
  }
  const panel=h('div',{className:'hv-teach-panel',key:page},alert,page==='list'?picker():detail())
  return {button,bar,panel,deliver,busy,recording:false}
}
