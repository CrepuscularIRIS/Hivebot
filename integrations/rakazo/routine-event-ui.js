import {createElement as h,Fragment,useEffect,useState,useRef} from 'react'
import {language} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {Dialog} from './ui/dialog.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
function message(code){
  return ({
    waiting:l('Watching for new events','正在等待新事件'),
    delivered:l('Delivered to chat','已投递到会话'),
    busy:l('Task busy. Try again later.','任务繁忙，请稍后再检查。'),
    paused:l('Resume the task to receive events.','请先恢复任务。'),
    permission:l('Check the plugin and this bot’s access.','请核对插件和当前 Bot 的访问权限。'),
    offline:l('Server unavailable. Check the connection and retry.','服务不可用，请检查连接后重试。'),
    missing:l('Event no longer available. Choose another event.','事件不可用，请重新选择。'),
    changed:l('Configuration changed. Reopen and review the trigger.','配置已变化，请重新打开并核对触发条件。'),
    arguments:l('Check required fields, JSON and filter types. Do not enter secrets.','请核对必填项、JSON 与筛选类型。不要填入密钥。'),
    invalid:l('The server returned an invalid event response.','事件服务的响应无效。'),
    unknown:l('Delivery uncertain. Automatic checks stopped. Check deliveries before reconnecting.','投递状态不明，已停止自动检查。重新连接前请核对投递记录。')
  })[code]??l('Check the task and try again.','请核对任务后重试。')
}
const field=(text,control,key=text)=>h('div',{className:'hv-event-field',key},h('span',null,text),control)
const menu=(name,value,options,onChange)=>h(SelectMenu,{variant:'compact','aria-label':name,value,
  options:[{value:'',label:l('Choose…','请选择…')},...options],onChange})
const title=row=>row.title||row.name
const parse=text=>{try{const value=JSON.parse(text);return value&&typeof value==='object'&&!Array.isArray(value)?value:null}catch{return null}}

function Editor({task,bot,call,close,initial,save}){
  const [watch,set]=useState(initial),[error,fail]=useState(null),[busy,wait]=useState(false)
  const [servers,list]=useState(null),[server,choose]=useState(''),[catalog,load]=useState(null)
  const [name,pick]=useState(''),[args,change]=useState('{}'),[filter,where]=useState('')
  const [editing,edit]=useState(false),[removing,remove]=useState(false)
  const lock=useRef(false)
  const active=task.status==='active'
  const op=async(action,extra,accept)=>{
    if(lock.current)return
    lock.current=true;wait(true);fail(null)
    try{
      const result=await call(action,{...extra,expected:watch?.version??null})
      if(result.error){fail(result.error);return}
      accept(result)
    }catch{fail('offline')}
    finally{lock.current=false;wait(false)}
  }
  const publish=result=>{
    set(result.watch);save(result.watch);remove(false)
    if(!result.watch){list(null);choose('');load(null);pick('')}
    edit(!result.watch&&active)
  }
  const start=()=>op('state',{},publish)
  useEffect(()=>{void start()},[])
  useEffect(()=>{
    if(editing||removing||!watch||busy)return
    let live=true
    const timer=setInterval(()=>{
      if(lock.current)return
      call('state',{}).then(result=>{
        if(live&&!lock.current&&result.watch?.time!==watch.time&&!result.error)publish(result)
      },()=>{})
    },3500)
    return ()=>{live=false;clearInterval(timer)}
  },[editing,removing,busy,watch?.time])
  const discover=()=>op('servers',{},result=>list(result.servers))
  useEffect(()=>{if(editing&&!servers)void discover()},[editing])
  const reset=event=>{
    pick(event)
    const same=watch?.event.serverId===server&&watch.event.name===event
    change(same?JSON.stringify(watch.event.arguments):'{}')
    where(same&&watch.filter?JSON.stringify(watch.filter):'')
  }
  const select=id=>{
    choose(id);load(null);reset('')
    if(id)void op('types',{serverId:id},load)
  }
  const type=catalog?.types.find(row=>row.name===name)
  const values=parse(args)
  const valid=type&&values&&(!filter.trim()||parse(filter))&&type.requiredArguments.every(key=>Object.hasOwn(values,key))&&
    type.argumentFields.every(row=>!Object.hasOwn(values,row.name)||
      (row.type==='integer'?Number.isSafeInteger(values[row.name]):typeof values[row.name]===row.type)&&
      (!row.choices||row.choices.includes(values[row.name])))
  const update=(row,value)=>{
    if(!values)return
    if(value==='')delete values[row.name]
    else{
      const next=row.type==='boolean'?value==='true':row.type==='string'?value:Number(value)
      Object.defineProperty(values,row.name,{value:next,enumerable:true,configurable:true})
    }
    change(JSON.stringify(values))
  }
  const input=row=>{
    const text=title(row),v=values&&Object.hasOwn(values,row.name)?String(values[row.name]):''
    const options=row.type==='boolean'?['true','false']:row.choices
    return field(text+(type.requiredArguments.includes(row.name)?' *':''),
      options?menu(text,v,options.map(value=>({value,label:value})),next=>update(row,next)):
      h('input',{'aria-label':text,type:row.type==='string'?'text':'number',step:row.type==='integer'?1:'any',
        value:v,disabled:!values,onChange:e=>update(row,e.target.value)}),row.name)
  }
  const enable=()=>op('enable',{confirm:true,updatedAt:task.updatedAt,serverId:server,token:catalog.token,
    name,args,edits:[],filter:filter.trim()?parse(filter):undefined},publish)
  const button=(text,onClick,primary=false,disabled=false)=>h('button',{type:'button',disabled:busy||disabled,
    className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':''),onClick},text)
  const heading=l('MCP events','MCP 事件')
  const footer=h('div',{className:'hv-routine-buttons'},
    button(l('Close','关闭'),close),
    removing?button(l('Confirm removal','确认移除'),()=>op('remove',{confirm:true},publish),true):
    editing?button(l('Enable trigger','启用触发'),enable,true,!valid):
    watch?h(Fragment,null,
      task.kind==='event'?null:button(l('Remove trigger','移除触发'),()=>remove(true)),
      active?button(l('Change','更改'),()=>{list(null);choose('');load(null);reset('');edit(true)}):null,
      active&&watch.status!=='unknown'?button(l('Check now','立即检查'),()=>op('check',{},publish),true):null):
    error?button(l('Try again','重试'),start):null)
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,onClose:close,label:heading,title:heading,
    width:'min(500px,100%)',className:'hv-pages',footer,busy},
    h('div',{className:'hv-page-body hv-event-form'},
      h('strong',null,bot.name,' · ',task.title),
      h('small',null,task.prompt),
      error?h('p',{role:'alert'},message(error)):null,
      busy?h('p',{role:'status'},l('Checking…','正在检查…')):null,
      removing?h('p',null,l('Stop event checks? The original schedule will continue.','停止事件检查？原定时计划将保留。')):
      editing?h('fieldset',{disabled:busy},
        servers?.length?field(l('Source','事件源'),menu(l('Source','事件源'),server,
          servers.map(s=>({value:s.id,label:s.name})),select)):
        servers?h('p',null,l('Enable a Streamable HTTP MCP plugin for this bot in Plugins.','请先在插件中为此 Bot 开启 Streamable HTTP MCP 服务。')):null,
        error||servers?.length===0?button(l('Refresh','刷新'),server?()=>select(server):discover):null,
        catalog?.types.length?field(l('Event','事件'),menu(l('Event','事件'),name,
          catalog.types.map(t=>({label:title(t),value:t.name})),reset)):
        catalog?h('small',null,l('No events support polling.','此服务没有可轮询的事件。')):null,
        type?h(Fragment,null,type.argumentFields.map(input),
          h('details',{open:!!type.requiredArguments.find(k=>!type.argumentFields.some(f=>f.name===k))},
            h('summary',null,l('Advanced filters','高级筛选')),
            field(l('Event filters (JSON)','事件参数 (JSON)'),h('textarea',{rows:2,'aria-label':l('Event filters (JSON)','事件参数 (JSON)'),
              value:args,onChange:e=>change(e.target.value)})),
            field(l('Match payload (JSON)','匹配内容 (JSON)'),h('textarea',{rows:2,'aria-label':l('Match payload (JSON)','匹配内容 (JSON)'),
              value:filter,placeholder:'{"where":{"status":["failed"]}}',onChange:e=>where(e.target.value)}))),
          h('small',null,task.kind==='event'?l('Only new matches trigger this task. Filter arguments go to the server. Never enter secrets.',
            '只在新事件匹配时启动任务。事件参数会发送给服务端，请勿填写密钥。'):l('Only new matching events start a model turn. The original schedule stays active. Filter arguments go to the server. Never enter secrets.',
            '只在新事件匹配时额外启动模型，保留原定时计划。事件参数会发送给服务端，请勿填写密钥。'))):null):
      watch?h(Fragment,null,h('b',null,watch.source,' · ',watch.event.name),
        h('code',null,JSON.stringify(watch.event.arguments)),
        watch.filter?h('code',null,JSON.stringify(watch.filter)):null,
        h('p',{role:['waiting','delivered'].includes(watch.status)?'status':'alert'},message(active?watch.status:'paused')),
        watch.gap?h('span',{role:'alert'},l('Some events may have been missed.','可能遗漏了部分事件。')):null,
        h('small',null,l('Last check ','上次检查 '),new Date(watch.time).toLocaleString(language()),
          ' · ',l('Deliveries ','已投递 '),watch.count)):
      !active?h('small',null,message('paused')):null))
}

// Until Enable succeeds the draft exists only in this native form.
export function NewEvent({draft,actions,bot,onDone,close}){
  const task={...draft,status:'active',kind:'event'}
  const call=(key,extra)=>actions.routine({id:draft.id,draft,action:'event-'+key,...extra})
  const save=watch=>{
    if(watch)actions.schedules().then(onDone,()=>{})
  }
  return h(Editor,{task,bot,call,initial:null,save,close})
}

export function EventButton({task,actions,bot,onView}){
  const [open,show]=useState(false),[watch,save]=useState(null)
  const call=(key,extra)=>actions.routine({id:task.id,sessionId:task.sessionId,action:'event-'+key,...extra})
  useEffect(()=>{
    let live=true
    call('state',{}).then(r=>{if(live)save(r.watch)},()=>{})
    return ()=>{live=false}
  },[task.id,task.updatedAt,open])
  if(task.kind!=='event'&&!watch)return null
  return h(Fragment,null,h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>show(true)},
    l('MCP events','MCP 事件'),watch?' · '+watch.event.name:null),
    open?h(Editor,{task,bot,call,initial:watch,save,close:()=>{
      show(false)
      if(task.kind==='event')actions.schedules().then(onView,()=>{})
    }}):null)
}
