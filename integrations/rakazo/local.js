import { createElement as h, useState, useRef, useEffect } from 'react'
import { createPortal } from 'react-dom'
import { Dialog } from './ui/dialog.js'
import { language } from './i18n.js'
import { MonitorIcon, FolderIcon, TerminalIcon, GlobeIcon, ClockIcon, MemoryIcon,
  ComputerUseIcon, PlugIcon, ImageIcon, LayersIcon, ArrowUpIcon, CloseIcon, ChevronRightIcon } from './icons.js'
import { currentPart } from './text.js'
import { pointChord,readPointShortcut } from './desk-keys.mjs'
import { deskKey } from './desk-keys.mjs'
import { markedFile } from './marked-draft.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const call=async req=>{
  try { return await globalThis.dsBotApp.localDesk(req) }
  catch { return {error:'offline'} }
}
const btn=(title,onClick,props={},Icon=null)=>h('button',{type:'button',onClick,...props},Icon?h(Icon):null,title)
const keyMap={Enter:'Return',Backspace:'BackSpace',Tab:'Tab',ArrowLeft:'Left',ArrowRight:'Right',
  ArrowUp:'Up',ArrowDown:'Down',Delete:'Delete',Home:'Home',End:'End'}

function Screen({actions,roster,close,sid}) {
  const [point,mark]=useState(false)
  const [shortcut]=useState(()=>readPointShortcut())
  const pointButton=useRef(null)
  const saving=useRef(null)
  const [src,frame]=useState('')
  const [held,setHeld]=useState(false)
  const [notice,note]=useState('')
  const [busy,pending]=useState(false)
  const start=useRef(null)
  const hover=useRef(null)
  const canvas=useRef(null)
  const takeButton=useRef(null)
  const enabled=roster.computer?.enabled===true
  const readOnly=!!roster.readOnly
  const manual=held && !enabled && !readOnly
  const [restore,setRestore]=useState(false)
  useEffect(()=>{
    let stop=false,timer
    async function tick(){
      if (!document.hidden) {
        const body=document.body
        const quiet=body.dataset.btMotion==='quiet'||body.dataset.btEffects==='off'||
          matchMedia('(prefers-reduced-motion: reduce)').matches
        const appearance=(body.hasAttribute('data-ds-dark-theme')?1:0) |
          (language().startsWith('zh')?2:0) | (quiet?4:0)
        const move=hover.current
        hover.current=null
        const snap=await call({op:'frame',appearance,hover:move})
        if (stop)return
        frame(snap.png?'data:image/png;base64,'+snap.png:'')
        if(!snap.held)setHeld(false)
      }
      if (!stop)timer=setTimeout(tick,document.hidden?750:130)
    }
    tick()
    const release=()=>{setHeld(false);void call({op:'release'})}
    const hide=()=>{if(document.hidden)release()}
    document.addEventListener('visibilitychange',hide)
    return ()=>{stop=true;clearTimeout(timer);document.removeEventListener('visibilitychange',hide);void call({op:'release'})}
  },[])
  useEffect(()=>{
    if((enabled || readOnly)&&held){setHeld(false);void call({op:'release'})}
  },[enabled,held,readOnly])
  useEffect(()=>{
    start.current=null
    mark(false)
    return ()=>{if(saving.current)saving.current.cancelled=true}
  },[sid,readOnly])
  async function toggle() {
    if(busy||readOnly)return
    pending(true)
    try {
      if(manual) {
        await call({op:'release'})
        setHeld(false)
        if(restore)await actions.computerSetEnabled(true)
        setRestore(false)
        note(l('Control released','已结束接管'))
      } else {
        if(enabled)await actions.computerSetEnabled(false)
        setRestore(enabled)
        const result=await call({op:'take'})
        if(!result.held)throw Error(l('Desktop unavailable','桌面不可用'))
        setHeld(true)
        canvas.current?.focus()
        note('')
      }
    }catch(error){note(error.message)}
    finally{pending(false)}
  }
  async function send(req){
    if(!manual)return
    const answer=await call(req)
    if(answer.error){
      if(answer.error==='expired')setHeld(false)
      note(l('Input was not delivered. Check control.','操作未送达，请检查接管状态。'))
    }
  }
  // DS-Bot traps Tab and handles Escape on document capture. Intercept only
  // the guest surface (or the explicit release chord within this dialog).
  useEffect(()=>{
    if(!manual && !point && shortcut==='off')return
    const route=e=>{
      const screen=canvas.current
      if(!screen || document.hidden || !document.hasFocus() ||
         screen.closest('[inert]') || !screen.closest('.hv-live')?.contains(e.target))return
      if(pointButton.current && !pointButton.current.disabled && pointChord(e,shortcut)){
        e.preventDefault()
        e.stopImmediatePropagation()
        if(!e.repeat)pointButton.current.click()
        return
      }
      const action=deskKey(e,{manual,point,focused:e.target===screen && document.activeElement===screen})
      if(!action)return
      e.preventDefault()
      e.stopImmediatePropagation()
      if(e.repeat)return
      if(action==='cancel' || action==='release'){
        start.current=null
        if(saving.current)saving.current.cancelled=true
      }
      if(action==='cancel'){
        mark(false)
        screen.focus({preventScroll:true})
      }else if(action==='release'){
        mark(false)
        setHeld(false)
        setRestore(false)
        void call({op:'release'})
        takeButton.current?.focus({preventScroll:true})
        note(l('Control released · Bots stay paused','已结束接管 · Bot 保持暂停'))
      }else void send({op:'key',key:action})
    }
    window.addEventListener('keydown',route,true)
    return ()=>window.removeEventListener('keydown',route,true)
  },[manual,point,shortcut])
  function at(e){
    const r=e.currentTarget.getBoundingClientRect()
    return {x:Math.max(0,Math.min(959,Math.floor((e.clientX-r.left)*960/r.width))),
      y:Math.max(0,Math.min(599,Math.floor((e.clientY-r.top)*600/r.height)))}
  }
  function key(e){
    if(!manual || point || e.isComposing || e.altKey || e.metaKey || e.defaultPrevented)return
    const name=e.ctrlKey && /^[a-z]$/i.test(e.key)?'ctrl+'+e.key.toLowerCase():keyMap[e.key]
    if(!name && e.key.length!==1)return
    if(e.key==='Tab'||e.ctrlKey&&e.key==='v')return
    e.stopPropagation();e.preventDefault()
    void send(name?{op:'key',key:name}:{op:'text',text:e.key})
  }
  const takeLabel=manual?(restore?l('Return & resume Bot control','交还并恢复 Bot 操控'):l('Release control','结束接管'))
    :(enabled?l('Pause Bots & take control','暂停 Bot 并接管'):l('Take control','接管桌面'))
  async function ask(pos){
    if(saving.current)return
    const request={cancelled:false}
    saving.current=request
    pending(true)
    const result=await call({op:'save',mark:pos})
    saving.current=null
    pending(false)
    mark(false)
    if(!canvas.current || request.cancelled)return
    const file=markedFile(result)
    if(!file)return note(l('Cannot attach this screenshot.','标注截图未能附加，请重新截屏。'))
    actions.draftInsert(sid,l('Look at the red circle in the attached screenshot and explain what to do next.',
      '请查看附件截图中红圈标记的位置，解释接下来该怎么做。'),file)
    close()
  }
  const save=async()=>{
    const result=await call({op:'save'})
    note(result.name?'Hive Desk / '+result.name:l('Screenshot failed','截屏失败'))
  }
  return createPortal(h(Dialog,{label:'Hive Desk',variant:'modal',className:'hv-live',onClose:close,
      closeOnBackdrop:false,focusTrap:true},
    h('div',{className:'hv-head'},h(MonitorIcon),h('strong',null,'Hive Desk'),
      h('span',{className:'hv-lamp','data-control':manual},manual?l('You control','由你操控'):l('View only','仅查看')),
      h('span',{className:'hv-grow'}),
      btn(point?l('Cancel','取消'):l('Point & ask','指点提问'),()=>{
        start.current=hover.current=null
        mark(!point)
      },{ref:pointButton,disabled:busy||!src||readOnly||!sid,
        title:shortcut==='off'?undefined:shortcut,'aria-keyshortcuts':shortcut==='off'?undefined:shortcut,'aria-pressed':point}),
      btn(l('Screenshot','截屏'),save,{disabled:!src||readOnly},ImageIcon),
      btn(takeLabel,toggle,{ref:takeButton,className:'hv-primary',disabled:busy||!src||readOnly,'aria-pressed':manual,
        'aria-keyshortcuts':manual?'Shift+Escape':undefined}),
      btn(h(CloseIcon),close,{'aria-label':l('Close','关闭'),className:'hv-x'})),
    src?h('img',{className:'hv-screen','data-point':point,alt:l('Local desktop','本地桌面'),tabIndex:0,draggable:false,
      'data-control':manual,ref:canvas,src,onContextMenu:e=>e.preventDefault(),onKeyDown:key,
      onPaste:e=>{e.preventDefault();void send({op:'text',text:e.clipboardData.getData('text/plain').slice(0,512).replace(/[\x00-\x1f]/g,' ')})},
      onPointerMove:e=>{if(manual&&!point&&!e.buttons)hover.current=at(e)},
      onPointerLeave:()=>{hover.current=null},
      onPointerDown:e=>{e.preventDefault();hover.current=null;e.currentTarget.focus({preventScroll:true});e.currentTarget.setPointerCapture(e.pointerId);start.current=at(e)},
      onPointerCancel:()=>{start.current=null},
      onPointerUp:e=>{
        const from=start.current;start.current=null
        if(point){
          if(from && sid && !readOnly && !busy && e.button===0)return void ask(at(e))
          return
        }
        if(!from || !manual)return
        e.currentTarget.focus({preventScroll:true})
        const end=at(e)
        void send(Math.hypot(end.x-from.x,end.y-from.y)>5?{op:'drag',...from,end}:{op:'click',...end,right:e.button===2})
      },
      onWheel:e=>{if(!point && e.deltaY) void send({op:'scroll',down:e.deltaY>0,...at(e)})}
    }):h('div',{className:'hv-unavailable'},l('Waiting for the isolated display…','正在连接独立显示器…')),
    h('div',{className:'hv-bottom',role:'status'},manual&&!point?h('form',{className:'hv-send',onSubmit:e=>{
      e.preventDefault()
      const input=e.currentTarget.elements.words
      if(input.value){void send({op:'text',text:input.value});input.value=''}
    }},h('input',{name:'words',maxLength:200,placeholder:l('Type or paste here','输入或粘贴文字'),autoComplete:'off'}),
       h('button',{type:'submit','aria-label':l('Type','输入'),title:l('Type','输入')},h(ArrowUpIcon))):null,
    point?l('Click a spot to save a marked screenshot and draft a question.','点击画面，保存标注图并插入提问草稿。'):notice|| (manual?
      l('Shift+Esc to release · 60 s idle timeout · Bots stay paused','Shift+Esc 结束接管 · 空闲 60 秒自动释放 · Bot 保持暂停'):
      l('Dedicated Linux desktop · Saved to the original workspace / Hive Desk','独立 Linux 桌面 · 保存到初始工作区 / Hive Desk')))),document.body)
}

export function LocalDesk({actions,roster,useSessions,shelf}) {
  const connected = !!globalThis.dsBotApp?.localDesk
  const [open,show]=useState(false)
  const [problem,report]=useState('')
  const sid=useSessions(state=>state.ids.find(id=>state.byId[id]?.retainedBy?.mainView>0))
  const bot=roster.bots.find(b=>currentPart(b)===sid) ?? roster.byId[roster.mainBotId]
  const link=(name,Icon,action,disabled=false)=>btn(name,async()=>{
    report('')
    try{await action()}catch(e){report(e.message)}
  },{disabled},Icon)
  const settings=page=>()=>actions.openSettings(page)
  return h('div',{className:'bt-list hv-desk'},
    h('p',null,l('This computer','本地电脑')),
    connected ? btn([h('b',{key:'name'},'Hive Desk'),h('small',{key:'caption'},l('Desktop · Board · Notes','实时桌面 · 看板 · 笔记')),h(ChevronRightIcon,{key:'go'})],
      ()=>show(true),{className:'hv-launch'},MonitorIcon) :
      h('small',{role:'status'},l('Hive Desk is disconnected. Open Hivebot Local with Start-Hivebot.cmd on Windows.',
        'Hive Desk 未连接。Windows 请用本地包的 Start-Hivebot.cmd 启动。')),
    h('div',{className:'hv-links'},
      link(l('Files','文件'),FolderIcon,()=>actions.openFiles(),!actions.canOpenFiles()),
      link(l('Terminal','终端'),TerminalIcon,()=>actions.newTerminal(),!actions.canOpenTerminal()),
      link(l('Browser','浏览器'),GlobeIcon,()=>actions.openBrowser(bot.id),!actions.openBrowser||!bot),
      link(l('Control','操控权限'),ComputerUseIcon,settings('computer'))),
    h('p',null,l('Team','团队')),
    h('div',{className:'hv-links'},
      link(l('Schedule','定时任务'),ClockIcon,settings('schedules')),
      link(l('Memory','记忆'),MemoryIcon,()=>actions.openMemory(bot.id),!bot),
      link(l('Skills','技能'),LayersIcon,settings('capabilities')),
      link(l('Plugins','插件'),PlugIcon,settings('plugins'))),
    h('small',null,bot?l('Browser & memory · ','浏览器与记忆 · ')+bot.name:null),
    connected ? h(Clips,{actions,sid,readOnly:!!roster.readOnly}) : null,
    connected ? h(Shelf,{shelf,readOnly:!!roster.readOnly}) : null,
    problem?h('div',{role:'alert'},problem):null,
    open?h(Screen,{actions,roster,sid,close:()=>show(false)}):null)
}

import { useMemo } from 'react'
import { visible, shelfId } from './shelf.mjs'
export function useShelf(all,roster){
  const [records,set]=useState({})
  const [now,time]=useState(Date.now)
  const [problem,error]=useState(false)
  async function refresh(req){
    const reply=await call(req)
    error(!reply.records)
    if(reply.records)set(reply.records)
    time(Date.now())
  }
  useEffect(()=>{
    if(!globalThis.dsBotApp?.localDesk)return
    const load=()=>void refresh({op:'shelf'})
    load()
    const timer=setInterval(()=>time(Date.now()),15000)
    window.addEventListener('focus',load)
    return ()=>{clearInterval(timer);window.removeEventListener('focus',load)}
  },[])
  const order=useMemo(()=>Object.keys(records).length?visible(all,records,roster.inbox?.items??[],now):all,
      [all,records,roster.inbox,now])
  const chats=all.filter(e=>e.kind!=='agent'&&!e.item.hidden&&!roster.mainBotIds?.includes(e.item.id))
  const change=(id,action)=>refresh({op:'changeShelf',id,action})
  return {order,chats,records,now,change,problem}
}

function Shelf({shelf,readOnly}){
  const {records,now,chats,problem,change}=shelf
  if(!chats.length)return null
  return h('details',{className:'hv-shelf'},
    h('summary',null,l('Archive & snooze','归档与稍后显示')),
    h('small',null,l('Pending requests stay visible.','有待办请求时仍会显示。')),
    problem?h('p',{role:'alert'},l('Could not sync chats','无法同步收纳列表')):null,
    chats.map(entry=>{
      const id=shelfId(entry), value=records[id]
      const archived=value==='archive', asleep=value>now
      const action=(title,key)=>btn(title,()=>change(id,key),{disabled:readOnly,key})
      return h('div',{key:id},
        h('strong',null,entry.item.name||entry.item.title||entry.item.id),
        h('small',null,archived?l('Archived','已归档'):asleep?new Date(value).toLocaleString():''),
        h('div',null,archived||asleep?action(l('Restore','恢复'),'restore'):
          [action(l('Archive','归档'),'archive'),action('1h','hour'),action('24h','day')]))
    }))
}

function Clips({sid,actions,readOnly}){
  const [clips,list]=useState([])
  const [query,search]=useState('')
  const [problem,error]=useState(false)
  const [text,edit]=useState('')
  async function sync(options={}){
    const reply=await call({op:'clips',...options})
    error(!reply.items)
    if(reply.items)list(reply.items)
    if(reply.items&&options.text)edit('')
  }
  useEffect(()=>{
    const refresh=()=>void sync()
    refresh()
    window.addEventListener('hive-clips',refresh)
    return ()=>window.removeEventListener('hive-clips',refresh)
  },[])
  return h('details',{className:'hv-shelf hv-clips'},
    h('summary',null,l('Saved excerpts','本机收藏')+' · '+clips.length),
    h('small',null,l('Saved on this profile across chats.','仅本机当前用户可见，跨会话共用。')),
    h('textarea',{value:text,rows:2,placeholder:l('New excerpt','添加摘录'),maxLength:8000,onChange:e=>edit(e.target.value)}),
    btn(l('Save','保存'),()=>sync({text}),{disabled:readOnly||!text.trim()}),
    problem?h('p',{role:'alert'},l('Storage error or limit reached','无法保存或已达上限')):null,
    clips.length?h('input',{type:'search',value:query,placeholder:l('Search saved','搜索收藏'),onChange:e=>search(e.target.value)}):null,
    clips.filter(i=>i.text.toLowerCase().includes(query.toLowerCase())).map(i=>h('div',{key:i.id},
      h('div',{className:'hv-excerpt'},i.text),
      btn(l('Draft','放入草稿'),()=>actions.draftInsert(sid,i.text),{disabled:!sid||readOnly}),
      btn(l('Remove','移除'),()=>sync({remove:i.id}),{disabled:readOnly}))))
}
