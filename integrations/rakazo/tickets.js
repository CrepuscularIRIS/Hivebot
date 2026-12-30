import {createElement as h,useEffect,useRef,useState,useSyncExternalStore} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {SelectMenu} from './select-menu.js'
import {Choice,SwitchRow} from './ui/controls.js'
import {useColumnDrag} from './upstream/ticket-drag.mjs'
import {board,priorities,statuses} from './upstream/tickets.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const key='hive.ticketBoard'
const changed='hive-ticket-setting'
function subscribe(fn){
  window.addEventListener(changed,fn)
  window.addEventListener('storage',fn)
  return ()=>{window.removeEventListener(changed,fn);window.removeEventListener('storage',fn)}
}
function enabled(){try{return localStorage.getItem(key)==='on'}catch{return false}}
const useEnabled=()=>useSyncExternalStore(subscribe,enabled,()=>false)
export function TicketSetting({actions,readOnly}){
  return h(SwitchRow,{label:l('Task board (Labs)','任务看板（实验）'),settingId:'hive-tickets',
    hint:l('Open group tasks as a board or table in Activity and group details on this device.',
      '在本机的动态和群详情里，通过看板或表格管理群任务。'),
    on:useEnabled(),disabled:readOnly,onChange:on=>{
      try{localStorage.setItem(key,on?'on':'off');window.dispatchEvent(new Event(changed))}
      catch{actions.notice(l('Cannot save this preference.','无法保存此偏好。'))}
    }})
}
const zh={todo:'待办',doing:'进行中',review:'待审核',blocked:'受阻',done:'已完成',closed:'不做了',
  low:'低',normal:'普通',high:'高',urgent:'紧急'}
export const ticketLabel=k=>l(statuses[k]??priorities[k],zh[k])
const dict=choices=>Object.fromEntries(Object.keys(choices).map(k=>[k,ticketLabel(k)]))
const button=(label,onClick,disabled=false,main=false,extra={})=>h('button',{
  type:'button',className:main?'bt-send':'bt-soft bt-soft-sm',onClick,disabled,...extra},label)
function select(label,value,options,change,disabled=false){
  return h(SelectMenu,{'aria-label':label,value,disabled,variant:'compact',onChange:change,
    options:Object.entries(options).map(([value,label])=>({value,label}))})
}
const phase=t=>t.status==='active'?(t.boardPending && t.boardPending===t.updatedAt?'todo':'doing'):t.status==='cancelled'?'closed':t.status
const statusLocked=t=>Boolean(t.flowTask || t.blocked)
const statusName=t=>ticketLabel(phase(t))
const nameOf=(roster,id)=>roster.byId?.[id]?.name??id
const archived=t=>Boolean(t.boardArchivedAt)
function asTicket(t){
  return {id:t.id,ref:t.id,title:t.goal,description:t.description,status:phase(t),assigneeBotId:t.botId,
    priority:t.priority??'normal',archivedAt:t.boardArchivedAt??null}
}
const boardTitle=()=>l('Task board','任务看板')
const openBoard='hive-open-board'
export function TicketButton({room,rooms}){
  const available=useEnabled()
  const groups=(room?[room]:rooms).filter(r=>!r.hiveArchive)
  if(!available || !groups.length)return null
  return h('div',{className:'hv-ticket-entry'},
    button(l('Open board','打开看板'),()=>window.dispatchEvent(new CustomEvent(openBoard,{detail:groups.map(g=>g.id)}))))
}

// Keep the dialog alive even if a resize unmounts the sidebar or details drawer.
export function TicketRoot({useRoster,actions}){
  const [ids,setIds]=useState(null)
  useEffect(()=>{
    const show=e=>{if(enabled()&&Array.isArray(e.detail)&&e.detail.length)setIds(e.detail)}
    window.addEventListener(openBoard,show)
    return ()=>window.removeEventListener(openBoard,show)
  },[])
  return ids && h(Board,{ids,useRoster,actions,onExit:()=>setIds(null)})
}
function Board({ids,useRoster,actions,onExit}){
  const roster=useRoster(value=>value)
  const groups=ids.map(id=>roster.roomsById?.[id]).filter(g=>g&&!g.hiveArchive)
  const [group,setGroup]=useState(ids[0])
  const room=groups.find(r=>r.id===group)
  if(!room)return h(Dialog,{variant:'modal',portal:true,onClose:onExit,title:boardTitle()},l('Group unavailable.','群组已不可用。'))
  return h(TaskPanel,{key:room.id,groups,room,roster,actions,onExit,setGroup})
}

function TaskPanel({groups,room,roster,actions,onExit,setGroup}){
  const [view,setView]=useState('kanban')
  const [scope,setScope]=useState('all')
  const [target,setTarget]=useState(null)
  const [undo,setUndo]=useState(null)
  const [confirm,setConfirm]=useState(null)
  const [note,setNote]=useState('')
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const lock=useRef(false),origin=useRef(null),editor=useRef(null)
  const blocked=busy || !!roster.readOnly
  const tasks=room.tasks??{}
  const names=Object.fromEntries(room.members.filter(id=>roster.byId[id] && !roster.byId[id].hiveArchive)
    .map(id=>[id,nameOf(roster,id)]))
  const byName=id=>nameOf(roster,id)
  const source=board((_,op,input)=>write(op,input),byName,()=>false)
  const rows=Object.values(tasks).filter(t=>scope==='archived'?archived(t):
    !archived(t) && (scope==='all'||!['done','cancelled'].includes(t.status)))
    .sort((a,b)=>b.updatedAt-a.updatedAt)
  const editing=target!==null
  const mode=editing?target===''?l('New task','新建任务'):l('Task details','任务详情'):boardTitle()
  const back=()=>{setError('');setTarget(null);setConfirm(null)}
  const open=id=>{setTarget(id);setConfirm(null);setError('');setNote('')}
  const closing=()=>{if(busy)return; if(confirm)setConfirm(null);else if(editing)(editor.current?.()??back());else onExit()}
  const writeOptions=useRef({})
  async function write(op,input){
    const opts=writeOptions.current
    const id=input.id??input.ticketId
    const before=opts.before??tasks[id]
    const result=await actions.editTicket({roomId:room.id,op,input,before,
      dispatch:opts.dispatch,nonce:opts.nonce,result:opts.result,reason:opts.reason})
    if(op==='tickets/move' && !opts.reverting)setUndo({before:result.task,prior:before})
    else setUndo(null)
    if(result.uncertain)setNote(l('Saved. Delivery is uncertain. Check the group before sending again.',
      '任务已保存，派发未确认。请先查看群消息，避免重复派发。'))
    else if(op==='tickets/create' || opts.dispatch)setNote(opts.dispatch?l('Saved and sent to the group.','已保存并发到群里。'):l('Task saved.','任务已保存。'))
  }
  async function run(action,options={},then){
    if(blocked||lock.current)return
    lock.current=true
    writeOptions.current=options
    setBusy(true);setNote('');setError('')
    try{await action();then?.()}
    catch(e){
      setError(String(e?.message).includes('Task changed')?
        l('Task changed. Reopen it to see the latest update.','任务已变更，请重新打开查看最新进度。'):
        l('Could not confirm the change. Check the current task before retrying.',
          '未能确认更改，请先核对当前任务再重试。'))
    }finally{lock.current=false;setBusy(false)}
  }
  function move(task,next,options={}){
    if(!task || phase(task)===next || statusLocked(task))return
    if(next==='done' && !options.result){setConfirm({task});setError('');return}
    return run(()=>source.changeTicket([task.id,'status',next]),{before:task,...options},()=>setConfirm(null))
  }
  const statusField=t=>select(l('Status','状态')+' · '+t.goal,phase(t),dict(statuses),
    next=>move(t,next),blocked||statusLocked(t)||archived(t))
  const table=view==='table'||scope==='archived'
  const drag=useColumnDrag({
    dragType:'application/x-hive-task',disabled:blocked||table,
    getItemColumn:id=>tasks[id]&&!statusLocked(tasks[id])?phase(tasks[id]):undefined,
    onMove:(id,k)=>{if(origin.current?.id===id)move(origin.current,k)},
  })
  const card=t=>{
    const c=source.card(asTicket(t))
    const events=drag.cardProps(t.id)
    return h('div',{className:'hv-ticket-card',key:c.id,'data-task-id':c.id,
      ...events,draggable:events.draggable&&!statusLocked(t),
      onDragStart:e=>{origin.current=t;events.onDragStart(e)}},
      h('button',{className:'hv-ticket-title',type:'button',onClick:()=>open(c.id),title:c.ref},
        h('span',null,c.title),h('small',null,c.ref)),
      h('span',{className:'hv-ticket-owner'},c.owner),
      c.priority!=='normal'?h('strong',{'data-priority':c.priority},ticketLabel(c.priority)):table?h('small',null,'—'):null,
      table?statusField(t):t.progress?h('small',null,t.progress):null)
  }
  const list=table?h('div',{className:'hv-ticket-table'},rows.map(card)):
    h('div',{className:'hv-ticket-lanes','data-dragging':drag.draggedId!==null||undefined},Object.keys(statuses).map(k=>{
      const column=rows.filter(t=>phase(t)===k)
      return h('section',{key:k,'data-lane':k,'data-over':drag.isDropTarget(k)||undefined,...drag.columnProps(k)},
        h('h3',null,h('i'),ticketLabel(k),h('small',null,column.length)),column.map(card))
    }))
  const controls=h('div',{className:'hv-ticket-bar'},
    groups.length>1?select(l('Group','群组'),room.id,Object.fromEntries(groups.map(g=>[g.id,g.name])),setGroup,busy):null,
    select(l('Show tasks','显示任务'),scope,{all:l('All tasks','全部任务'),open:l('Open tasks','未完成'),archived:l('Archived','已归档')},
      s=>{setScope(s);setNote('');setError('')},busy),
    scope!=='archived'&&h(Choice,{value:view,pick:setView,label:l('Board view','视图'),translate:false,
      options:[['kanban',l('Kanban','看板')],['table',l('Table','表格')]]}),
    scope!=='archived'&&button(l('New task','新建任务'),()=>open(''),blocked||!room.members.some(id=>names[id])||
      (room.goal?.flow===1&&room.goal.status==='active'),true))
  return h(Dialog,{title:mode+' · '+room.name,variant:'modal',portal:true,label:mode,
    className:'hv-tickets',focusTrap:true,width:editing||confirm?'min(590px,94vw)':'min(1240px,96vw)',onClose:closing},
    h('div',{className:'hv-ticket-body','aria-busy':busy},
      error&&h('p',{role:'alert'},error),note&&h('p',{role:'status'},note),
      undo&&!confirm&&!editing&&h('div',{className:'hv-ticket-undo'},l('Moved to ','已移至')+statusName(undo.before),
        button(l('Undo','撤销'),()=>move(undo.before,phase(undo.prior),{reverting:true,
          result:undo.prior.result,reason:undo.prior.reason}),blocked)),
      confirm?h(Finish,{task:confirm.task,blocked,onCancel:()=>setConfirm(null),onSave:result=>move(confirm.task,'done',{result})}):
      editing?target&&!tasks[target]?button(l('Back','返回'),back):
      h(Editor,{editor,key:target,task:tasks[target],blocked,back,names,source,run,statusField,byName}):
      h('div',null,controls,room.goal?.flow===1&&room.goal.status==='active'&&h('p',null,
        l('Tasks in a Pstack stage are opened by the assigned bot.','Pstack 阶段由负责成员建卡。')),
        rows.length?list:h('div',{className:'hv-ticket-empty'},l('No tasks here.','这里还没有任务。')))))
}

function Finish({task,blocked,onCancel,onSave}){
  const [value,set]=useState('')
  return h('div',{className:'hv-ticket-editor'},h('b',null,task.goal),
    h('label',null,l('Result summary','完成摘要'),h('textarea',{className:'bt-input',autoFocus:true,value,maxLength:2000,
      onChange:e=>set(e.target.value)})),
    h('div',{className:'hv-ticket-bar'},button(l('Cancel','取消'),onCancel,blocked),
      button(l('Complete','完成'),()=>onSave(value),blocked||!value.trim(),true)))
}

function Editor({editor,task,blocked,back,names,source,run,statusField,byName}){
  const [nonce]=useState(()=>crypto.randomUUID().slice(0,8))
  const [base,setBase]=useState(task)
  const [title,setTitle]=useState(task?.goal??'')
  const [detail,setDetail]=useState(task?.description??'')
  const [owner,setOwner]=useState(task?.botId??Object.keys(names)[0])
  const [level,setLevel]=useState(task?.priority??'normal')
  const [comment,setComment]=useState('')
  const [dispatch,setDispatch]=useState(true)
  const [discard,setDiscard]=useState(false)
  const commenting=Boolean(comment.trim())
  const dirty=title!==(base?.goal??'')||detail!==(base?.description??'')
  useEffect(()=>{
    if(dirty || !task)return
    setBase(task);setTitle(task.goal);setDetail(task.description??'');setOwner(task.botId)
  },[task,dirty])
  const close=()=>{if(!discard&&(dirty||commenting||task&&owner!==task.botId))setDiscard(true);else back()}
  useEffect(()=>{
    editor.current=()=>{close();return true}
    return ()=>{editor.current=null}
  })
  const read=blocked||!!task?.boardArchivedAt
  const creating=!task
  const assigning=creating||owner!==task.botId
  const canAssign=creating||(!statusLocked(task)&&!['done','cancelled'].includes(task.status))
  const editDisabled=read||commenting||!!task?.flowTask
  const save=()=>creating?run(()=>source.createTicket([title,detail,owner,level]),{dispatch,nonce},back):
    run(()=>source.saveTicketText([task.id,title,detail]),{before:base},back)
  const priority=l('Priority','优先级')
  const ownerLabel=l('Owner','负责人')
  return h('div',{className:'hv-ticket-editor'},
    h('div',{className:'hv-ticket-bar'},button(discard?l('Discard and go back','放弃并返回'):l('Back','返回'),close,blocked),
      task&&h('small',null,task.id),task&&button(archived(task)?l('Restore','恢复'):l('Archive','归档'),
        ()=>run(()=>source.archiveTicket([task.id,!archived(task)]),{},back),blocked||dirty||!!comment.trim())),
    task?.flowTask&&h('p',null,l('Pstack requires the owner’s task and report.','Pstack 要求由负责成员更新任务并提交回报。')),
    task?.blocked&&h('p',null,l('System block. Resume work in the group.','系统已阻塞，请从群里恢复工作。')),
    h('label',null,l('Title','标题'),h('input',{className:'bt-input',maxLength:200,value:title,
      autoFocus:creating,readOnly:editDisabled||(!creating&&assigning),onChange:e=>setTitle(e.target.value)})),
    h('label',null,l('Description','说明'),h('textarea',{className:'bt-input',maxLength:4000,value:detail,
      readOnly:editDisabled||(!creating&&assigning),onChange:e=>setDetail(e.target.value)})),
    h('div',{className:'hv-ticket-bar'},
      h('label',null,ownerLabel,select(ownerLabel,owner,{...names,...(owner&&!names[owner]?{[owner]:byName(owner)}:{})},
        setOwner,read||commenting||!canAssign||(!creating&&dirty))),
      h('label',null,priority,select(priority,task?.priority??level,dict(priorities),v=>creating?setLevel(v):
        run(()=>source.changeTicket([task.id,'priority',v])),read||(!creating&&dirty))),
      task&&!dirty&&!assigning&&h('label',null,l('Status','状态'),statusField(task))),
    assigning&&h('label',{className:'hv-ticket-notify'},h('input',{type:'checkbox',checked:dispatch,
      disabled:read,onChange:e=>setDispatch(e.target.checked)}),
      l('Post the title and description to the group and ask the owner to start.',
        '将标题和说明发到群里，请负责人开始工作。')),
    commenting&&h('small',{role:'status'},l('Post or clear your comment before editing or reassigning.',
      '请先发表或清空评论，再编辑或改派任务。')),
    !creating&&assigning&&button(l('Reassign','确认改派'),()=>run(()=>source.changeTicket([task.id,'owner',owner]),{dispatch},back),
      read||dirty||!names[owner]||!canAssign,true),
    (creating||dirty)&&button(creating?l('Create','创建'):l('Save changes','保存更改'),save,
      editDisabled||!title.trim()||!names[owner]||(!creating&&assigning),true),
    task&&[[l('Progress','进度'),task.progress],[l('Result','结果'),task.result],[l('Reason','原因'),task.reason]]
      .filter(([,s])=>s).map(([label,value])=>h('div',{key:label,className:'hv-ticket-note'},h('small',null,label),h('div',null,value))),
    task&&h('section',null,h('b',null,l('Comments','评论')),
      (task.notes??[]).map((c,i)=>h('div',{className:'hv-ticket-note',key:i},
        h('small',null,c.by==='user'?l('You','你'):byName(c.by),' · ',new Date(c.at).toLocaleString()),h('div',null,c.text))),
      !read&&h('div',{className:'hv-ticket-bar'},h('input',{className:'bt-input','aria-label':l('Comment','评论'),
        disabled:dirty||assigning,placeholder:l('Comment on this task','添加任务评论'),value:comment,maxLength:500,onChange:e=>setComment(e.target.value)}),
        button(l('Comment','发表评论'),()=>run(()=>source.commentTicket([task.id,comment]),{},()=>setComment('')),
          dirty||assigning||!comment.trim()))))
}
