import {createElement as h,useLayoutEffect,useEffect,useState,useRef,useSyncExternalStore} from 'react'
import {CollectionDesk} from './collections-ui.js'
import {isTransportFailure} from './rpc-error.js'
import {buttonPage} from './page-buttons.mjs'
import {language,t} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {Dialog} from './ui/dialog.js'
import {pageLink,pageLinksAsTitles} from './upstream/page-reference.mjs'
import {FileIcon,ReplyIcon,PinIcon,PinMarkIcon,ShareIcon,TrashIcon,PencilIcon,ChevronLeftIcon,CopyIcon,LockIcon,PlusIcon} from './icons.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
export const createPageTitle=()=>l('Create private page','创建私有页面')
const listeners=new Set()
export function openPages(source){for(const open of listeners)open(source)}
const time=value=>new Date(value).toLocaleString(language(),{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})
const dynamic=page=>page?.blocks?.length===1 && page.blocks[0].kit===true
function contents(page,actions,close){
  if(dynamic(page))return h(KitFrame,{key:page.id+':'+page.selected+':'+page.version,page,actions,close})
  const parts=buttonPage(page)
  if(parts)return h('article',{className:'hv-page-paper'},h('h2',null,page.title),
    parts.map((part,i)=>part.label && actions?h(AskButton,{key:page.id+':'+page.version+':'+i,page,part,actions}):h('p',{key:i},part.label??part.text)))
  return h('article',{className:'hv-page-paper'},
    h('h2',null,page.title),
    page.blocks.map((b,i)=>{
      if(b.kind==='text')return h('p',{key:i},b.text)
      const max=Math.max(1,...b.values.map(row=>Math.abs(row[1])))
      return h('figure',{key:i},b.title!==page.title?h('figcaption',null,b.title):null,
        b.values.map(([label,value],j)=>h('div',{key:j},
          h('span',null,label),h('meter',{min:0,max,value:Math.abs(value)}),h('b',null,value))))
    }))
}

export function usePageSearch(actions,wanted,enabled){
  const [matches,show]=useState([])
  useEffect(()=>{
    let active=true
    show([])
    if(!enabled||!wanted||!actions.pages||Array.from(wanted).length>200)return
    const timer=setTimeout(()=>{
      actions.pages({op:'list',query:wanted,limit:12}).then(({items})=>{
        if(active)show(items.map(p=>({key:'page:'+p.id,icon:h(FileIcon),title:p.title,
          subtitle:l('Page','页面')+' · v'+p.version,run:()=>openPages({pageId:p.id})})))
      }).catch(()=>{})
    },80)
    return ()=>{active=false;clearTimeout(timer)}
  },[wanted,enabled,actions])
  return matches
}

// Only index local summaries, never page bodies or share URLs. Subscribe once
// per renderer and coalesce references from a restored history into one read.
const updates=new Set(),reload=new Set()
const subscribe=fn=>{updates.add(fn);return ()=>updates.delete(fn)}
let summaries=[],timer
const current=()=>summaries
function publish(rows){
  summaries=rows
  for(const fn of updates)fn()
}
function invalidate(){
  clearTimeout(timer)
  timer=setTimeout(()=>{for(const fn of reload)fn()},90)
}
const matches=(row,target)=>target.groupId ? row.groupId===target.groupId :
  !!target.botId&&!row.groupId&&row.botId===target.botId
export function useChatPages(room,bot,enabled){
  const rows=useSyncExternalStore(subscribe,current,current)
  const target=room?{groupId:room.id}:{botId:bot?.id}
  const items=enabled?rows.filter(p=>matches(p,target)):[]
  return {items,pinned:items.filter(p=>p.chatPinned).sort((a,b)=>b.chatPinnedAt-a.chatPinnedAt||a.id.localeCompare(b.id)),target}
}

export function pageLabels(text){
  return typeof text==='string' && text.includes('(page:') ? pageLinksAsTitles(text) : text
}
export function PageCards({text,roster,sessionId,actions}){
  const {items}=useChatPages(roster.roomsById?.[sessionId],roster.byId?.[sessionId],!roster.readOnly)
  useEffect(()=>{invalidate()},[text,sessionId])
  const ids=new Set()
  pageLinksAsTitles(text,page=>{ids.add(page.id);return page.title})
  const reply=l('Reply about page','引用页面')
  const byId=new Map(items.map(row=>[row.id,row]))
  return Array.from(ids,id=>byId.get(id)).filter(Boolean).map(row=>
    h(CardPosition,{key:row.id,id:row.id,sessionId,title:row.title},
      h('button',{type:'button',className:'hv-page-card',onClick:()=>openPages({pageId:row.id})},
        h(FileIcon),h('span',null,row.title),h('small',null,l('Page','页面')+' · v'+row.version)),
      actions?.quote?h('button',{type:'button',className:'bt-tool',title:reply,'aria-label':reply,
        onClick:()=>actions.quote(sessionId,pageLink(row))},h(ReplyIcon)):null))
}

export function PageDesk({actions,showPins}){
  const [pages,list]=useState([]),[view,set]=useState(null),[page,select]=useState(null)
  const [error,report]=useState(''),[busy,wait]=useState(false),[query,filter]=useState('')
  const [title,name]=useState(''),[text,edit]=useState(''),[copied,feedback]=useState(false)
  const locked=useRef(false),source=useRef(null),epoch=useRef(0)
  const [scope,restrict]=useState(null)
  const pagesTitle=l('Pages','页面')
  const change=mode=>{report('');feedback(false);set(mode)}
  const refresh=async()=>{
    const n=++epoch.current
    const rows=await actions.pages({op:'list'})
    if(n===epoch.current){list(rows);publish(rows)}
  }
  useEffect(()=>{
    if(!actions.pages)return
    const launch=origin=>{
      if(locked.current)return
      restrict(origin?.target??null)
      if(origin?.pageId)return open(origin.pageId)
      select(null);filter('');source.current=origin
      if(origin?.messageId)return change('create')
      change('list')
      refresh().catch(e=>report(e.message))
    }
    listeners.add(launch)
    const sync=()=>refresh().catch(()=>{})
    reload.add(sync)
    sync()
    window.addEventListener('focus',sync)
    return ()=>{epoch.current++;reload.delete(sync);listeners.delete(launch);if(!listeners.size)publish([]);window.removeEventListener('focus',sync)}
  },[actions])
  const busyRun=async job=>{
    if(locked.current)return
    locked.current=true;wait(true);report('')
    try{await job()}catch(e){report(e.message || l('Could not save changes.','保存失败。'))}
    finally{wait(false);locked.current=false}
  }
  const run=(op,args={})=>busyRun(async()=>{
    const result=await actions.pages({op,pageId:page?.id,expected:page?.version,...args})
    if(op==='remove'){select(null);filter('');change('list')}
    else{select(result);change(op==='create'||op==='share'||op==='private'||args.link?'share':'detail')}
    if(op!=='get')await refresh()
  })
  const button=(label,onClick,Icon,primary=false,disabled=false)=>h('button',{type:'button',disabled:busy||disabled,
    className:(primary?'bt-soft bt-sapp-primary':'bt-soft')+' bt-soft-sm',onClick},Icon?h(Icon):null,label)
  const open=id=>{change('loading');run('get',{pageId:id})}
  const pins=showPins && pages.filter(p=>p.pinned)
  const back=()=>{select(null);change('list')}
  const draft=existing=>{name(existing?.title??'');edit(existing?.text??'');change('edit')}
  const tooLong=Array.from(title.replace(/[\p{Cc}\u2028\u2029\s]+/gu,' ').trim()).length>200
  const dirty=view==='edit' && (title!==(page?.title??'') || text!==(page?.text??''))
  const cancel=()=>change(page?'detail':'list')
  const close=()=>{if(!locked.current)change(dirty?'discard':null)}
  const pagesButton=button(pagesTitle,back,ChevronLeftIcon)
  const old=page && page.selected!==page.version
  const privateText=l('Private','私有')
  const local=l('Local link','本机链接')
  let heading=pagesTitle,body,footer
  if(view==='list'){
    if(scope)heading=scope.name+' · '+pagesTitle
    const hits=pages.filter(p=>(!scope||matches(p,scope))&&p.title.toLowerCase().includes(query.trim().toLowerCase()))
    body=h('div',null,
      h('input',{type:'search',placeholder:l('Find a page','搜索页面'),value:query,onChange:e=>filter(e.target.value)}),
      hits.length?hits.map(p=>h('button',{key:p.id,type:'button',className:'hv-page-entry',onClick:()=>open(p.id)},
        h(p.pinned?PinMarkIcon:FileIcon),h('span',null,p.title),
        h('small',null,p.shared?local:p.botId?l('Chat page','会话页面'):privateText,' · v',p.version,' · ',time(p.updated)))):
        h('p',{className:'hv-empty'},query?l('No matching pages','没有匹配的页面'):l('Create a page or save a reply from its More menu.','新建页面，或从回复的更多菜单保存。')))
    footer=scope?button(l('All pages','全部页面'),()=>{restrict(null);filter('')},ChevronLeftIcon):button(l('New page','新建页面'),()=>draft(null),PlusIcon,true)
  }else if(view==='create'){
    heading=l('Create a private page?','创建私有页面？')
    body=h('p',null,l('Copy this reply’s text and supported charts. The original question, files and chat stay private.','复制这条回复的文字和支持的图表。原问题、文件和聊天记录不会随页面分享。'))
    footer=[button(t('Cancel'),close),button(l('Create page','创建页面'),()=>run('create',source.current),FileIcon,true)]
  }else if(view==='edit'){
    heading=page?l('Edit page','编辑页面'):l('New page','新建页面')
    body=h('div',null,h('input',{placeholder:l('Page title','页面标题'),value:title,onChange:e=>name(e.target.value)}),
      tooLong?h('p',{role:'alert'},l('Use up to 200 characters.','标题最多 200 个字符。')):null,
      h('textarea',{placeholder:l('Page content','页面内容'),value:text,onChange:e=>edit(e.target.value)}),
      page?.botId&&!page.groupId&&actions.schedules?h(RoutinePicker,{actions,page,text,edit}):null,
      page?.botId?h('p',null,l('Bots in this chat can read saved changes.','此会话的 Bot 可读取保存的更改。')):null,
      page?.shared?h('p',null,l('Saving revokes the current link.','保存会撤销当前链接。')):null)
    footer=[button(t('Cancel'),()=>dirty?change('discard'):cancel()),
      button(l('Save page','保存页面'),()=>run(!page?'new':text===page.text?'rename':'edit',{text,title}),null,true,
        !dirty||!text.trim()||!title.trim()||tooLong)]
  }else if(view==='discard'||view==='remove'){
    const remove=view==='remove'
    heading=remove?l('Delete page?','删除页面？'):l('Discard changes?','放弃更改？')
    body=h('p',null,remove?l('All versions and the local link will be removed.','所有版本和本机链接都会删除。'):l('Unsaved edits will be lost.','未保存的编辑将丢失。'))
    footer=[button(t('Cancel'),()=>change(remove?'detail':'edit')),
      button(remove?l('Delete permanently','永久删除'):l('Discard','放弃'),()=>remove?run('remove'):cancel(),TrashIcon,true)]
  }else if(page && (view==='detail'||view==='share')){
    heading=view==='share'?l('Share page','分享页面'):pagesTitle
    const sharing=view==='share'
    const status=page.shared?local:page.botId?l('Chat page','会话页面'):privateText
    body=h('div',null,
      h('div',{className:'hv-page-meta'},h(page.shared?ShareIcon:LockIcon),status,' · ',time(page.updated),
        !sharing?h(SelectMenu,{variant:'compact',className:'hv-version','aria-label':l('Version','版本'),value:page.selected,
          options:Array.from({length:page.version},(_,i)=>({value:page.version-i,label:'v'+(page.version-i)})),
          onChange:version=>run('get',{version})}):h('span',null,'v'+page.version)),
      !sharing&&!old&&page.botId?h('div',{className:'hv-page-target'},
        h('span',null,l('Pin page','置顶页面')),
        ...['chat','sidebar'].map(target=>{
          const pressed=target==='chat'?page.chatPinned:!!page.pinned
          const caption=target==='chat'?l('In chat','会话内'):l('In sidebar','侧栏')
          return h('button',{key:target,type:'button',className:'bt-soft bt-soft-sm',disabled:busy,
            'aria-pressed':pressed,onClick:()=>run('pin',{destination:target,pinned:!pressed})},
            h(pressed?PinMarkIcon:PinIcon),caption)
        })):null,
      contents(page,(!old&&!sharing)||dynamic(page)?actions:null,close),
      sharing?h('div',{className:'hv-page-share'},
        h('p',null,l('Anyone with the link on this computer can read this version while the host runs. Editing or restarting revokes it.','本机持有链接的人可以在服务运行期间阅读此版本。编辑或重启后链接失效。')),
        page.shareUrl?h('input',{readOnly:true,value:page.shareUrl,'aria-label':local,onFocus:e=>e.target.select()}):null):null,
      old?h('p',null,l('Restore as a new version. The current version stays in history and its link is revoked.','恢复会新增一个版本，保留当前版本并撤销旧链接。')):null)
    footer=sharing?[button(l('Done','完成'),()=>change('detail')),
      page.shareUrl?button(l('Revoke link','撤销链接'),()=>run('private'),LockIcon):null,
      page.shareUrl?button(copied?l('Copied','已复制'):l('Copy link','复制链接'),()=>busyRun(async()=>{
        await navigator.clipboard.writeText(page.shareUrl);feedback(true)
      }),CopyIcon,true):button(l('Enable local link','启用本机链接'),()=>run('share'),ShareIcon,true)]:
      old?[button(l('Latest version','最新版本'),()=>run('get')),
        button(l('Restore as new version','恢复为新版本'),()=>run('restore',{version:page.selected}),null,true)]:
      [pagesButton,page.botId?null:button(page.pinned?l('Unpin','取消置顶'):l('Pin','置顶'),()=>run('pin',{pinned:!page.pinned}),page.pinned?PinMarkIcon:PinIcon),
        button(l('Edit','编辑'),()=>draft(page),PencilIcon),button(l('Delete','删除'),()=>change('remove'),TrashIcon),
        dynamic(page)?null:button(l('Share','分享'),()=>run('get',{link:true}),ShareIcon,true)]
  }else body=h('p',null,l('Opening…','正在打开…'))
  return h('div',{className:'hv-page-root'},
    h(CollectionDesk,{actions,showPins,KitFrame}),
    pins?.length?h('div',{className:'hv-page-pins'},pins.map(p=>h('button',{key:p.id,type:'button',
      onClick:()=>{restrict(null);open(p.id)},title:p.title},h(PinMarkIcon),h('span',null,p.title)))):null,
    view?h(Dialog,{variant:'modal',portal:true,focusTrap:true,label:heading,title:heading,onClose:close,
      width:view==='create'||view==='remove'||view==='discard'?'min(420px,100%)':dynamic(page)&&view==='detail'?'min(760px,100%)':'min(620px,100%)',
      className:'hv-pages',busy,footer:Array.isArray(footer)?footer.map((item,i)=>item?h('span',{key:i},item):null):footer},
      h('div',{className:'hv-page-body'},error?h('p',{role:'alert'},error):null,body)):null)
}

// Compare the mounted cards in document order, even when older history is
// prepended. A bare save never supersedes a card; only another reply does.
const timelines=new WeakMap()
function CardPosition({id,sessionId,title,children}){
  const ref=useRef(null),[later,setLater]=useState(null)
  useLayoutEffect(()=>{
    const node=ref.current
    const root=node.closest('[data-chat-flow],[data-bt-flow],[data-bt-center]')??node.ownerDocument
    const map=timelines.get(root)??new Map()
    timelines.set(root,map)
    const key=JSON.stringify([sessionId,id])
    const cards=map.get(key)??new Map()
    map.set(key,cards)
    const update=()=>{
      let last
      for(const el of cards.keys())if(!last||last.compareDocumentPosition(el)&4)last=el
      for(const [el,show] of cards)show(last===el?null:last)
    }
    cards.set(node,setLater)
    update()
    return ()=>{cards.delete(node);if(!cards.size)map.delete(key);else update()}
  },[sessionId,id])
  return h('div',{ref,className:'hv-page-actions'},later?
    h('button',{type:'button',className:'bt-soft bt-soft-sm hv-page-later',onClick:()=>{
      const card=later.querySelector('.hv-page-card')
      card?.scrollIntoView({block:'center'})
      card?.focus({preventScroll:true})
    }},h(FileIcon),title,' · ',l('Updated below','下方有更新')):children)
}

function AskButton({page,part,actions,finish}){
  const [state,show]=useState(null),[busy,wait]=useState(false)
  const lock=useRef(false),active=useRef(false)
  const token=useRef(null)
  const call=(op,props={})=>actions.pages({op,pageId:page.id,clientNonce:token.current,...props})
  const dismiss=()=>{
    if(token.current)call('ask-dismiss').catch(()=>{})
    token.current=null
  }
  useEffect(()=>{active.current=true;return ()=>{active.current=false;dismiss()}},[])
  const errors={
    timeout:l('Still working. Check the chat for the answer.','仍在处理，请在会话中查看后续回复。'),
    ambiguous:l('Could not identify a single answer. Check the chat.','无法确认对应的回复，请查看会话。'),
    stopped:l('The bot could not finish. Check the chat.','Bot 未能完成，请查看会话。'),
    empty:l('No text reply. Check the chat.','没有文字回复，请查看会话。'),
    delivery:l('Could not confirm delivery. Check the chat before retrying.','无法确认是否送达，重试前请检查会话。')
  }
  const run=async task=>{
    if(lock.current)return
    lock.current=true;wait(true)
    try{
      const next=await task()
      if(active.current)show(next)
      else dismiss()
    }catch(e){if(active.current)show({kind:'failed',message:e.message})}
    finally{lock.current=false;if(active.current)wait(false)}
  }
  useEffect(()=>{
    if(state?.kind!=='working')return
    let stopped=false,timer
    const check=async()=>{
      try{
        const result=await call('ask-status')
        if(stopped)return
        if(result.kind==='working')timer=setTimeout(check,950)
        else show(result)
      }catch{if(!stopped)show({kind:'failed',reason:'delivery'})}
    }
    timer=setTimeout(check,480)
    return ()=>{stopped=true;clearTimeout(timer)}
  },[state])
  const btn=(label,onClick,primary=false)=>h('button',{type:'button',className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':''),
    disabled:busy,onClick},label)
  const reset=()=>{dismiss();show(null);finish?.(null)}
  const preview=()=>run(async()=>{
    const info=await call('ask-preview',{index:part.index,frameQuestion:part.id,text:part.text,expected:page.version})
    token.current=info.clientNonce
    return {...info,kind:'preview'}
  })
  useEffect(()=>{if(finish)preview()},[])
  useEffect(()=>{
    if(finish && state?.kind==='answer')finish(state.text)
  },[state])
  return h('section',{className:'hv-ask'},
    !state?(finish?l('Reviewing question…','正在核对问题…'):btn(part.label,preview)):state.kind==='preview'?h('div',null,
      h('strong',null,state.group?l('Ask in ','提问到群聊 ')+state.group+' · @'+state.bot:l('Ask ','提问给 ')+state.bot),
      finish?h('small',null,page.title,l(' · The page will receive this reply.',' · 页面将收到本次回复。')):null,
      h('p',null,state.text),
      h('small',null,l('The page title and question will appear in this chat and may be used by its model and memory.',
        '页面标题和问题会发送到该会话，供模型处理和记忆使用。'),typeof state.model==='string'?' · '+state.model:''),
      h('div',null,btn(t('Cancel'),reset),btn(l('Send to chat','发送到会话'),()=>run(()=>call('ask-send',{consent:true})),true))):
    state.kind==='working'?h('div',null,h('span',{role:'status'},l('Waiting for the bot…','正在等待回复…')),
      h('small',null,l('If you stop waiting, the reply will still appear in the chat.','停止等待后仍可在会话中查看回复。')),
      btn(l('Stop waiting','停止等待'),reset)):
    h('div',null,h('p',{role:state.kind==='answer'?'status':'alert'},state.kind==='answer'?pageLabels(state.text):
      state.message??errors[state.reason]??errors.delivery),btn(l('Done','完成'),reset)))
}

// The approved task is resolved by the host, never from a frame-supplied
// name or arguments. The frame remains hidden until the review is dismissed.
function ReviewRoutine({call,routineId,finish,openChat}){
  const [offer,set]=useState(null),[state,show]=useState('loading')
  const [error,report]=useState('')
  const live=useRef(false),busy=useRef(false),panel=useRef(null)
  const token=useRef()
  const dismiss=()=>{if(token.current)call('routine-dismiss',{routineId,clientNonce:token.current}).catch(()=>{})}
  useEffect(()=>{
    live.current=true
    let closed=false
    call('routine-preview',{routineId}).then(next=>{
      if(closed){call('routine-dismiss',{routineId,clientNonce:next.clientNonce}).catch(()=>{});return}
      token.current=next.clientNonce
      set(next);show('review')
    },()=>{if(!closed)show('missing')})
    return ()=>{live.current=false;closed=true;dismiss()}
  },[])
  useLayoutEffect(()=>{panel.current?.focus({preventScroll:true})},[state])
  const send=async()=>{
    if(!offer||busy.current||!live.current)return
    busy.current=true;show('sending');report('')
    try{
      await call('routine-run',{routineId,confirm:true,clientNonce:offer.clientNonce,revision:offer.revision})
      if(live.current)show('sent')
    }catch(e){
      if(!live.current)return
      const message=String(e?.message??'')
      if(isTransportFailure(e)){
        show('retry')
        report(l('No response. Try again to check this same request.','未收到响应。重试会核对同一次请求。'))
      }else{
        show('failed')
        report(/deliver|running/i.test(message)
          ?l('Check deliveries in Scheduled tasks before sending again.','请先检查定时任务的投递记录，避免重复发送。')
          :l('The task or page changed. Reopen the page and check the task.','任务或页面已变化，请重新打开页面并核对任务。'))
      }
    }finally{busy.current=false}
  }
  const button=(text,onClick,primary=false)=>h('button',{type:'button',className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':''),
    disabled:state==='sending',onClick},text)
  const reviewing=['review','retry','sending'].includes(state)
  const message=state==='loading'?l('Checking task…','正在核对任务…'):
    state==='missing'?l('Task unavailable in this chat. Check Scheduled tasks.','当前会话无法运行该任务，请检查定时任务。'):
    state==='sent'?l('Delivered to ','已投递到 ')+offer.bot:
    reviewing?l('Run this task with ','确认向 ')+offer.bot+l('?',' 发送这项任务？'):l('Task not confirmed','任务未确认')
  return h('section',{className:'hv-ask hv-page-run',ref:panel,tabIndex:-1,'aria-label':l('Review task','核对任务')},
    h('div',null,h('strong',{role:'status'},message),
      reviewing?h('b',null,offer.name):null,
      reviewing?h('p',null,offer.prompt):null,
      reviewing?h('small',null,l('This sends the saved instructions now. Model charges may apply. The page will not receive the reply.',
        '立即发送已保存的任务，可能产生模型费用。页面不会收到回复。')):null,
      state==='sent'?h('small',null,l('Check the chat for the result. The schedule is unchanged.','结果请在原会话查看，后续计划不变。')):null,
      error?h('p',{role:'alert'},error):null,
      h('div',null,button(reviewing?t('Cancel'):l('Back to page','返回页面'),finish),
        reviewing?button(state==='retry'?l('Try again','重试'):state==='sending'?l('Sending…','正在发送…'):l('Run task','运行任务'),send,true):null,
        state==='sent'?button(l('Open chat','打开会话'),openChat,true):null)))
}

function RoutinePicker({actions,page,text,edit}){
  const [rows,set]=useState([])
  useEffect(()=>{
    let current=true
    actions.schedules().then(view=>{
      if(current)set(view.tasks.filter(t=>t.botId===page.botId&&!t.roomId&&t.mode!=='script'&&t.status==='active'&&/^[-\w]{1,128}$/.test(t.id)))
    },()=>{})
    return ()=>{current=false}
  },[page.botId])
  if(!rows.length||text.split('</Page>').length!==2)return null
  const add=id=>{
    const task=rows.find(t=>t.id===id)
    if(!task)return
    const label=JSON.stringify(task.title).replaceAll('<','\\u003c').replaceAll('>','\\u003e')
    edit(text.replace('</Page>',()=>'\n<RunRoutineButton label={'+label+'} routineId="'+id+'" />\n</Page>'))
  }
  return h(SelectMenu,{variant:'compact','aria-label':l('Add task button','添加任务按钮'),value:'',
    options:[{value:'',label:l('Add task button','添加任务按钮')},...rows.map(t=>({value:t.id,label:t.title}))],onChange:add})
}

// Only the stock, opaque viewer shell can speak for this frame. Its nested
// document never receives a DS endpoint, host token, or another page's state.
function KitFrame({page,actions,close,onDetails}){
  const frame=useRef(null),used=useRef(null),loaded=useRef(false),asking=useRef(false)
  const [view,display]=useState(null),[error,report]=useState(''),[height,resize]=useState(260)
  const [request,ask]=useState(null),[saved,status]=useState('')
  const [connected,link]=useState(!!page.managed)
  const latest=page.selected===page.version
  const call=(op,extra={})=>actions.pages({op,pageId:page.id,version:page.selected,expected:page.version,...extra})
  useEffect(()=>{
    let active=true
    const style=getComputedStyle(document.body)
    const palette={}
    for(const [name,token] of Object.entries({background:'card',foreground:'ink','rk-accent':'accent',
      'rk-fill':'hover','rk-secondary':'ink-2','rk-line':'line','rk-primary':'accent','rk-primary-ink':'accent-ink'})){
      palette[name]=style.getPropertyValue('--bt-'+token).trim()
    }
    let ticket
    call(page.managed?'collection-view':'frame',{theme:document.body.hasAttribute('data-ds-dark-theme')?'dark':'light',
      lang:language().startsWith('zh')?'zh':'en',palette}).then(result=>{
      ticket=result.ticket
      if(!active){if(ticket)call('lists-close',{ticket}).catch(()=>{});return}
      if(!/^http:\/\/127\.0\.0\.1:\d+\/viewer\/[\w-]{32}$/.test(result.url)){
        report(l('Invalid viewer address.','查看器地址无效。'));return
      }
      display(result)
    }).catch(e=>{if(active)report(e.message)})
    return ()=>{active=false;if(ticket)call('lists-close',{ticket}).catch(()=>{})}
  },[])
  const send=data=>frame.current?.contentWindow?.postMessage(data,'*')
  const answer=(id,text)=>send({type:'rakazo-page:answer',id,ok:typeof text==='string',text})
  useLayoutEffect(()=>{
    if(!view||view.ticket&&!connected)return
    let active=true,revision=0,interval,last,pending=false
    const disconnect=message=>{
      if(!active)return
      active=false;clearInterval(interval)
      call('lists-close',{ticket:view.ticket}).catch(()=>{})
      display(null);report(message)
    }
    const tick=async()=>{
      if(!active||pending||document.hidden)return
      pending=true
      try{
        const current=await call('lists-follow',{ticket:view.ticket})
        if(active&&last!==undefined&&current!==last)send({type:'rakazo-page:lists-changed'})
        last=current
      }catch(e){disconnect(e.message)}
      finally{pending=false}
    }
    if(view.ticket){tick();interval=setInterval(tick,1500)}
    let writes=Promise.resolve()
    const receive=e=>{
      const node=frame.current,data=e.data
      if(!node||!node.contentWindow||e.source!==node.contentWindow||e.origin!=='null'||!data||typeof data!=='object')return
      if(data.type==='rakazo-page:height' && Number.isFinite(data.height)){
        resize(Math.max(150,Math.min(680,Math.ceil(data.height))))
        return
      }
      const focused=document.activeElement===node
      if(data.type==='rakazo-page:escape'&&focused&&!asking.current){close();return}
      if(!latest||asking.current&&data.type!=='rakazo-page:state')return
      if(data.type==='rakazo-page:state' && !page.managed){
        if(!data.values || typeof data.values!=='object'||Array.isArray(data.values))return
        const n=++revision
        status(l('Saving…','正在保存…'))
        writes=writes.then(()=>call('frame-state',{values:data.values})).then(()=>{
          if(active&&n===revision)status(l('Saved locally','已在本机保存'))
        }).catch(()=>{if(active)report(l('Could not save page state. Reopen the latest version.','未能保存页面状态，请重新打开最新版本。'))})
        return
      }
      const fresh=focused && typeof data.gesture==='string' && data.gesture && used.current!==data.gesture
      if(data.type==='rakazo-page:reply' && fresh && page.botId && typeof data.text==='string'){
        const text=data.text.replace(/\s+/g,' ').trim()
        if(!text||text.length>300)return
        used.current=data.gesture
        call('frame-reply').then(({id,sessionId})=>{
          if(!active||!id||!sessionId)return
          close()
          actions.openSession(id)
          actions.quote(sessionId,pageLink(page))
          actions.draftInsert(id,text)
        }).catch(e=>{if(active)report(e.message)})
        return
      }
      if(data.type==='rakazo-page:run-routine'){
        if(!view.runRoutine||!fresh||typeof data.id!=='string'||!/^[-\w]{1,128}$/.test(data.id))return
        used.current=data.gesture
        asking.current=true
        ask({routineId:data.id})
        return
      }
      if(typeof data.id!=='string'||!data.id||data.id.length>64)return
      if(data.type==='rakazo-page:list' && view.ticket){
        const respond=(ok,value)=>{if(active)send({type:'rakazo-page:list-answer',id:data.id,ok,...(ok?{result:value}:{error:value})})}
        // Only the desktop's fixed template can ask to open an outer panel.
        // No details (including backlinks) are posted into either sandbox.
        if(data.read?.details!==undefined){
          if(page.managed&&onDetails&&fresh&&data.id==='record-details'&&data.source==='items'&&
             data.change===undefined&&typeof data.read.details==='string'&&/^[a-f0-9]{32}$/.test(data.read.details)){
            used.current=data.gesture
            onDetails(data.read.details)
          }
          return
        }
        const write=data.change!==undefined
        if(typeof data.source!=='string'||write===(data.read!==undefined)||write&&!fresh){
          respond(false,l('Click again to confirm this edit.','请再次点击确认更改。'));return
        }
        if(write)used.current=data.gesture
        call(write?'lists-write':'lists-read',{ticket:view.ticket,source:data.source,
          cursor:data.read?.cursor,change:data.change}).then(result=>respond(true,result),e=>respond(false,e.message))
        return
      }
      if(data.type==='rakazo-page:ask'){
        if(!view.ask||!fresh||asking.current||typeof data.text!=='string'||!data.text.trim()||data.text.trim().length>2000){
          answer(data.id,null);return
        }
        used.current=data.gesture
        asking.current=true
        ask({id:data.id,text:data.text.trim()})
      }else if(data.type==='rakazo-page:copy'){
        const result=ok=>send({type:'rakazo-page:copied',id:data.id,ok})
        if(!fresh||typeof data.text!=='string'||data.text.length>20000){result(false);return}
        used.current=data.gesture
        navigator.clipboard.writeText(data.text).then(()=>result(true),()=>result(false))
      }
    }
    window.addEventListener('message',receive)
    return ()=>{active=false;clearInterval(interval);window.removeEventListener('message',receive)}
  },[view,connected])
  const connect=mode=>call('lists-connect',{ticket:view.ticket,mode}).then(()=>link(true),e=>report(e.message))
  const revoke=()=>{
    display(null)
    call('lists-close',{ticket:view.ticket}).catch(()=>{})
    report(l('Disconnected. Reopen the page to reconnect.','已断开。重新打开页面可再次连接。'))
  }
  const finish=text=>{
    if(!request.routineId)answer(request.id,text)
    asking.current=false
    ask(null)
    frame.current?.focus({preventScroll:true})
  }
  return h('section',{className:'hv-kit'},
    h('div',{className:'hv-kit-heading'},h('strong',null,page.title),
      view?.ticket&&connected&&!page.managed?h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:revoke},
        l('Disconnect','断开连接')):null,
      h('small',{role:'status'},latest?saved:l('Preview only','仅预览'))),
    error?h('p',{role:'alert'},error):null,
    view?.ticket&&!connected?h('div',{className:'hv-connect'},
      h('strong',null,l('Allow this page to read local lists?','允许此页面读取本机集合？')),
      h('p',null,l('Only connect trusted pages. Access ends when you close the page.','仅连接可信页面。关闭页面后权限失效。')),
      view.sources.map(s=>h('div',{key:s.source},h('strong',null,s.name),' · ',s.fields.map(f=>f.name).join(', '),
        h('small',null,s.can.length?s.can.map(k=>({create:l('Add','新增'),update:l('Edit','编辑'),delete:l('Delete and restore','删除和恢复')})[k]).join(' · '):l('Read only','只读')))),
      h('div',null,h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>connect('read')},l('Read only','只读')),
        view.sources.some(s=>s.can.length)?h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>connect('edit')},
          l('Allow listed changes','允许上述更改')):null)):
    view?h('iframe',{className:'hv-kit-frame',title:page.title,ref:frame,src:view.url,
      sandbox:'allow-scripts',referrerPolicy:'no-referrer',style:{height},hidden:!!request,
      allow:"camera 'none'; microphone 'none'; geolocation 'none'; clipboard-read 'none'; clipboard-write 'none'",
      onLoad:()=>{if(!loaded.current){loaded.current=true;send(view.document)}}}):null,
    request?.routineId&&view?h(ReviewRoutine,{call,routineId:request.routineId,finish:()=>finish(null),
      openChat:()=>{close();actions.openSession(page.botId)}}):
    request?.id?h(AskButton,{key:request.id,page,part:request,actions,finish}):null)
}
