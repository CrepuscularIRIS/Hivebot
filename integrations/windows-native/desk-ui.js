import {createElement as h,useEffect,useRef,useState} from 'react'
import {BotAvatar} from './mark.js'
import {SelectMenu} from './ui/controls.js'
import {Dialog} from './ui/dialog.js'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const button=(label,fn,disabled=false,primary=false)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',
  onClick:fn,disabled,'data-primary':primary||undefined},label)
const row=(...items)=>h('div',{className:'hv-seat-row'},...items)
function inputSummary(req){
  const point=p=>'('+p.x+', '+p.y+')'
  switch(req.op){
    case 'text':return l('Type ','输入 ')+JSON.stringify(req.text)
    case 'key':return l('Press ','按键 ')+req.key
    case 'click':return (req.right?l('Right button','右键'):l('Left button','左键'))+
      (req.double?l(' · Double click ',' · 双击 '):l(' · Click ',' · 单击 '))+point(req)
    case 'drag':return l('Drag ','拖动 ')+point(req)+' → '+point(req.end)
    case 'scroll':return (req.down?l('Scroll down ','向下滚动 '):l('Scroll up ','向上滚动 '))+point(req)
    default:return JSON.stringify({...req,id:undefined})
  }
}
const message=code=>({
  stopped:l('The desktop stopped.','桌面已停止。'),
  expired:l('Control or approval expired. Check the screen.','接管或审批已到期，请核对画面。'),
  unavailable:l('Use a local chat with an active member.','请选择本地会话中的有效成员。'),
  busy:l('Desktop busy. Finish outstanding actions first.','桌面忙，请先完成当前操作。'),
  offline:l('Check your WSL2 distribution (Ubuntu-24.04 by default), user and dependencies with V. Windows control is separate.',
    '请按 V 检查 WSL2 发行版（默认 Ubuntu-24.04）、用户和桌面依赖。Windows 原生操控可单独使用。'),
})[code]||l('Could not reach the desktop. Check the current state before retrying.','无法连接桌面。请先检查当前状态，避免重复操作。')

export function DeskButton({bot,roster,actions}){
  const [open,show]=useState(false)
  const [info,set]=useState({})
  const [scope,select]=useState('')
  const [error,warn]=useState('')
  const [busy,pending]=useState(false)
  const [stop,confirm]=useState(false)
  const [text,edit]=useState('')
  const active=useRef(false)
  const order=useRef(0)
  const current=useRef()
  const groups=(roster.rooms??[]).filter(r=>!r.hiveArchive&&r.members?.includes(bot.id))
  const selected=groups.find(r=>r.id===scope)
  const room=groups.find(r=>r.id===info.groupId)
  const title=info.groupId?(room?.name??l('Team','团队')):l('Private','私有')
  const call=(op,extra={})=>actions.desktopSeat({botId:bot.id,seat:current.current,op,...extra})
  function update(result){
    current.current=result.seat
    set(old=>({...result,png:result.png??(old.seat===result.seat?old.png:null)}))
  }
  useEffect(()=>{
    let gone=false,timer
    async function tick(){
      if(!active.current&&!document.hidden){
        const n=order.current
        try{
          const result=await call(open&&current.current?'frame':'status')
          if(!gone&&n===order.current){
            if(result.error&&result.error!=='busy')warn(message(result.error))
            if(!result.error||result.error==='stopped')update(result)
          }
        }catch{if(!gone&&open)warn(message())}
      }
      if(!gone)timer=setTimeout(tick,open&&current.current?300:2500)
    }
    tick()
    const release=()=>{if(current.current)void call('release').catch(()=>{})}
    const hide=()=>{if(document.hidden)release()}
    document.addEventListener('visibilitychange',hide)
    return ()=>{
      gone=true;clearTimeout(timer)
      document.removeEventListener('visibilitychange',hide)
      if(open)release()
    }
  },[open,bot.id])
  async function send(op,extra){
    if(active.current)return
    active.current=true;order.current++;pending(true);warn('')
    try{
      const result=await call(op,extra)
      if(result.error)warn(message(result.error))
      if(!result.error||result.error==='stopped')update(result)
      if(op==='text'&&result.ok)edit('')
    }catch{warn(message())}
    finally{active.current=false;pending(false)}
  }
  const ask=info.waiting
  const key=k=>button(k,()=>send('key',{key:k}),busy)
  const close=()=>{show(false);edit('');warn('');confirm(false);select('')}
  function click(e){
    if(!info.held)return
    const box=e.currentTarget.getBoundingClientRect()
    send('click',{x:Math.floor(960*(e.clientX-box.left)/box.width),y:Math.floor(600*(e.clientY-box.top)/box.height)})
  }
  return h('div',{className:'hv-seat-entry'},
    button(ask?l('Review desktop request','审批桌面请求'):info.seat?l('View isolated desktop','查看独立桌面'):l('Isolated desktop','独立桌面'),
      ()=>show(true),false,!!ask),
    open&&h(Dialog,{variant:'modal',portal:true,focusTrap:true,onClose:close,title:bot.name+' · '+l('Isolated desktop','独立桌面'),
      width:info.seat?'min(1020px,95vw)':'min(480px,94vw)'},
      h('section',{className:'hv-seat'},
        !info.seat?h('div',null,
          h('p',null,l('Optional offline Linux desktop on WSL2. Separate screen, clipboard, terminal and browser. No Windows files.','可选的 WSL2 离线 Linux 桌面。画面、剪贴板、终端和浏览器独立，无法访问 Windows 文件。')),
          h(SelectMenu,{'aria-label':l('Desktop sharing','桌面共享'),value:selected?.id??'',onChange:select,disabled:busy,
            options:[{value:'',label:l('Private · this direct chat','私有 · 当前成员私聊')},
              ...groups.map(g=>({value:g.id,label:l('Team · ','团队 · ')+g.name}))]}),
          h('p',null,selected?l('Members assigned to this group share /work. Changes are visible to them.','同群分配的成员共享 /work，改动对他们可见。'):
            l('Only this member’s direct chat can request access.','仅此成员的私聊可请求操作。')),
          h('p',null,l('Starting clears this Bot’s temporary Windows app access. Permanent permissions stay unchanged.',
            '启动成功后会清除此成员对 Windows 应用的临时授权。长期权限保持不变。')),
          button(busy?l('Starting…','启动中…'):l('Start desktop','启动桌面'),()=>send('start',{groupId:selected?.id??null}),busy,true)):
          h('div',null,
            row(h('strong',null,title),h('small',null,'Linux · ',l('Offline','离线'),' · 960 × 600'),
              button(info.held?l('Hand back','交还'):l('Take over','接管'),()=>send(info.held?'release':'take'),busy||!info.ready),
              button(l('Stop desktop','停止桌面'),()=>confirm(true),busy)),
            stop&&row(l('Unsaved work will be lost. Saved files stay.','未保存的工作会丢失，已保存的文件会保留。'),
              button(l('Cancel','取消'),()=>confirm(false)),
              button(l('Stop now','确认停止'),()=>{confirm(false);edit('');send('stop')},busy)),
            info.png?h('img',{className:'hv-seat-view',alt:l('Live desktop','实时桌面'),src:'data:image/png;base64,'+info.png,
              draggable:false,'data-held':info.held,onClick:click}):h('p',null,l('Connecting…','连接中…')),
            ask&&!info.held&&h('section',{className:'hv-seat-ask',key:ask.id},
              h('strong',null,bot.name+' · '+(ask.op==='frame'?l('Send a screenshot to the model?','发送桌面截图给模型？'):
                l('Allow this input?','允许这次输入？'))),
              ask.op!=='frame'&&h('code',null,inputSummary(ask)),
              row(button(l('Deny','拒绝'),()=>send('answer',{requestId:ask.id,approve:false}),busy),
                button(l('Allow once','仅此一次'),()=>send('answer',{requestId:ask.id,approve:true}),busy,true))),
            info.held?row(h('input',{className:'bt-input',value:text,maxLength:512,'aria-label':l('Desktop text','桌面文字'),
              onChange:e=>edit(e.target.value)}),button(l('Type','输入'),()=>send('text',{text}),busy||!text),
              key('Return'),key('Tab'),key('BackSpace'),key('Escape')):
              h('small',null,l('Only hive_desktop can request actions here. Approve each request separately. Idle desktops stop after 10 min.',
                '请让成员调用 hive_desktop，逐次审批截图或输入。后台闲置 10 分钟后自动停止。'))),
        error&&h('p',{role:'alert'},error))))
}

// Keep pending work visible while another conversation is active. Idle windows
// wake on launch/focus; the list never asks a guest for pixels or input text.
export function DeskInbox({actions,roster,compact}){
  const [requests,list]=useState([])
  const [selection,select]=useState(null)
  const api=useRef(actions)
  api.current=actions
  useEffect(()=>{
    let timer,serial=0
    async function poll(){
      clearTimeout(timer)
      const id=++serial
      if(document.hidden){list([]);select(null);return}
      try{
        const result=await api.current.desktopSeat({op:'inbox'})
        if(id!==serial)return
        const rows=result.requests??[]
        list(rows)
        select(old=>rows.some(r=>r.id===old)?old:null)
        if(result.running)timer=setTimeout(poll,rows.length?1000:1800)
      }catch{
        if(id!==serial)return
        list([]);select(null)
        timer=setTimeout(poll,10000)
      }
    }
    const events=['hive-desks-changed','focus']
    events.forEach(event=>window.addEventListener(event,poll))
    document.addEventListener('visibilitychange',poll)
    void poll()
    return ()=>{
      serial++;clearTimeout(timer)
      events.forEach(event=>window.removeEventListener(event,poll))
      document.removeEventListener('visibilitychange',poll)
    }
  },[])
  const rows=requests.filter(r=>roster.byId[r.botId]&&(!r.groupId||roster.roomsById?.[r.groupId]))
  const selected=rows.find(r=>r.id===selection)
  if(!rows.length)return null
  const scope=r=>r.groupId?roster.roomsById[r.groupId].name:l('Private','私有')
  return h('section',{className:'hv-desk-inbox','data-compact':compact, 'aria-label':l('Desktop requests','桌面审批')},
    !compact&&h('strong',null,l('Desktop requests','桌面审批'),' · ',rows.length),
    rows.map(r=>{
      const bot=roster.byId[r.botId]
      const caption=scope(r)+' · '+(r.op==='frame'?l('Screenshot','截图'):l('Input','输入'))
      return h('button',{type:'button',key:r.id,'data-desk-review':r.botId,title:bot.name+' · '+caption,
        'aria-label':bot.name+' · '+caption,onClick:()=>select(r.id)},
        h(BotAvatar,{bot,size:28,badge:false,gaze:true}),
        !compact&&h('span',null,h('b',null,bot.name),h('small',null,caption)),
        h('small',null,r.seconds,l('s',' 秒')))
    }),
    selected&&h(DeskReview,{key:selected.id,request:selected,bot:roster.byId[selected.botId],
      scope:scope(selected),actions,close:()=>select(null)}))
}

function DeskReview({request,bot,scope,actions,close}){
  const [snapshot,set]=useState(null)
  const [busy,pending]=useState(false)
  const [error,warn]=useState('')
  const id={botId:bot.id,seat:request.seat,requestId:request.id}
  useEffect(()=>{
    let cancelled=false
    actions.desktopSeat({...id,op:'review'}).then(result=>{
      if(cancelled)return
      if(result.waiting?.id!==id.requestId||!result.png)warn(message(result.error))
      else set(result)
    }).catch(()=>{if(!cancelled)warn(message())})
    return ()=>{cancelled=true}
  },[request.id])
  async function answer(approve){
    pending(true)
    try{
      const result=await actions.desktopSeat({...id,op:'answer',approve})
      if(result.error)warn(message(result.error))
      else close()
    }catch{warn(message())}
    finally{pending(false)}
  }
  const frame=request.op==='frame'
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,onClose:close,
    title:bot.name+' · '+l('Isolated desktop','独立桌面'),width:'min(860px,95vw)'},
    h('section',{className:'hv-seat hv-review-sheet'},
      row(h('strong',null,scope),h('small',null,l('Expires in ','剩余 '),request.seconds,l('s',' 秒'))),
      snapshot&&h('img',{className:'hv-seat-view',alt:l('Desktop snapshot','桌面快照'),
        src:'data:image/png;base64,'+snapshot.png,draggable:false}),
      error&&h('p',{role:'alert'},error),
      h('section',{className:'hv-seat-ask'},
        h('strong',null,frame?l('Send a new screenshot to the model?','发送新截图给模型？'):l('Allow this input?','允许这次输入？')),
        !frame&&snapshot&&h('code',null,inputSummary(snapshot.waiting)),
        h('small',null,l('This preview is local. Closing leaves the request pending.','当前快照仅本机可见。关闭窗口会保留待审批请求。')),
        row(button(l('Deny','拒绝'),()=>answer(false),busy),
          button(l('Allow once','仅此一次'),()=>answer(true),busy||!snapshot||!!error,true)))))
}
