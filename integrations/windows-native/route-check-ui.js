import {createElement as h,useEffect,useRef,useState} from 'react'
import {Dialog} from './ui/dialog.js'
import {language} from './i18n.js'
import {routes,assigned,destination,runCheck} from './route-check.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const btn=(label,onClick,disabled=false)=>h('button',{className:'bt-soft bt-soft-sm',type:'button',onClick,disabled},label)
export function ModelCheck({roster,actions}){
  const [open,setOpen]=useState(false)
  if(roster.readOnly||!actions.testProvider||assigned(roster.bots).length!==routes.length)return null
  return h('div',{className:'hv-check'},btn(l('Test five models','五模型测试'),()=>setOpen(true)),
    open&&h(Check,{actions,close:()=>setOpen(false)}))
}

function Check({actions,close}){
  const [targets,list]=useState(null)
  const [results,set]=useState([])
  const [active,start]=useState(false)
  const guard=useRef(false)
  const closed=useRef(false)
  useEffect(()=>{
    let alive=true
    closed.current=false
    Promise.all(routes.map(row=>destination(actions,row).catch(()=>null))).then(t=>{if(alive)list(t)})
    return ()=>{alive=false;closed.current=true}
  },[])
  const check=async()=>{
    if(guard.current||!targets?.every(Boolean))return
    guard.current=true;start(true)
    for(const [i,row] of routes.entries()){
      const result=await runCheck(actions,row,targets[i],()=>closed.current).catch(()=>({ok:false}))
      if(closed.current)return
      set(old=>[...old,result])
    }
    start(false)
  }
  const exit=()=>{closed.current=true;close()}
  return h(Dialog,{title:l('Hive Lab · Model check','Hive Lab · 模型测试'),variant:'modal',portal:true,
    focusTrap:true,width:'min(520px,94vw)',onClose:exit},
    h('div',{className:'hv-paper hv-check-list'},
      h('p',null,l('DS Bot will send “Hi” to each saved model. This can incur charges. No chat history or computer access.',
      'DS Bot 将逐一向已配置的模型发送“Hi”，可能产生费用。不会附带聊天记录，也不使用电脑操控。')),
      routes.map(([name,provider,id],i)=>{
        const result=results[i]
        return h('div',{key:provider,className:'hv-paper-row','data-route':provider,
          'data-outcome':result?(result.ok?'ok':'failed'):undefined},
          h('strong',null,name,' · ',id,h('br'),h('small',null,targets?(targets[i]||l('Check provider settings','请核对供应商设置')):'…')),
          h('span',{role:'status'},result?(result.ok?l('OK','通过')+' · '+result.ms+' ms':
            l('Failed','失败')+(result.status?' · HTTP '+result.status:'')):(active&&results.length===i?'…':'—')))
      }),
      h('p',null,l('Closing stops the remaining checks. A request already sent may finish.',
        '关闭将停止后续测试，已发出的请求仍可能完成。')),
      h('div',{className:'hv-paper-actions'},
        btn(l('Close','关闭'),exit),
        btn(l('Send five tests','确认发送五次测试'),check,!targets?.every(Boolean)||active||results.length>0))))
}
