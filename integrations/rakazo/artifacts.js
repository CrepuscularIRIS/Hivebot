import {createElement as h,useEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {SelectMenu} from './select-menu.js'
import {Choice} from './ui/controls.js'
import {ArchiveIcon,FileIcon} from './icons.js'
import {fileSizeText,writeClipboard} from './dsh-primitives.js'
import {call} from './api.js'
import {presentedFileTarget} from './file-target.js'
import {save} from './chat-files.js'
import {artifactTypeLabel,artifactPreviewKind,inferAttachmentMimeType,matchesArtifactDateFilter,
  matchesArtifactQuery,localCalendarDay,firstDayOfWeek} from './upstream/attachments.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const title=()=>l('Saved files','已存文件')
const versions=()=>l('File versions','文件版本')
const event='hive-file-versions'
const show=detail=>window.dispatchEvent(new CustomEvent(event,{detail}))
const btn=(label,onClick,disabled=false,main=false)=>h('button',{type:'button',disabled,onClick,
  className:main?'bt-send':'bt-soft bt-soft-sm'},label)
const menu=(label,value,pick,pairs)=>h(SelectMenu,{'aria-label':label,variant:'compact',value,onChange:pick,
  options:pairs.map(([value,label])=>({value,label}))})
const mime=row=>inferAttachmentMimeType(row.name,row.mime)||row.mime
const imageType=type=>/^image\/(png|jpeg|webp|gif)$/.test(type)
const playable=type=>type==='video/mp4'||imageType(type)
const when=row=>new Date(row.at).toLocaleString(language(),{dateStyle:'short',timeStyle:'short'})
const version=row=>'v'+row.version
const viewKey='hive.artifactView'
function initialView(){try{return localStorage.getItem(viewKey)==='list'?'list':'grid'}catch{return 'grid'}}
export function LibraryButton(){
  return h('div',{className:'hv-ticket-entry'},btn(title(),()=>show({})))
}
export function snapshotAction(item){
  const target=presentedFileTarget(item.actionUrl)
  if(!target||!globalThis.dsBotApp?.localDesk)return null
  return {key:'versions',label:versions(),icon:h(ArchiveIcon),dataAction:'versions',
    onClick:()=>show({target,name:item.name,description:item.description})}
}
export function ArtifactRoot({useRoster}){
  const [request,set]=useState(null)
  useEffect(()=>{
    const open=e=>set({source:e.detail,key:crypto.randomUUID()})
    window.addEventListener(event,open)
    return ()=>window.removeEventListener(event,open)
  },[])
  return request&&h(Library,{key:request.key,source:request.source,useRoster,close:()=>set(null)})
}

function Library({source,useRoster,close}){
  const roster=useRoster(value=>value)
  const [rows,fill]=useState([]),[id,select]=useState(null),[target,from]=useState(source.target)
  const [query,search]=useState(''),[date,span]=useState('all'),[bot,owner]=useState(''),[type,kind]=useState('')
  const [view,setView]=useState(initialView),[selection,mark]=useState(null),[confirm,ask]=useState(null)
  const [busy,wait]=useState(false),[error,report]=useState(false),[note,say]=useState('')
  const pending=useRef()
  const member=row=>roster.byId?.[row.bot]?.name??row.bot
  const active=rows.find(row=>row.id===id)
  const history=active?rows.filter(row=>row.family===active.family):[]
  const heads=[...new Map([...rows].reverse().map(row=>[row.family,row])).values()].sort((a,b)=>b.at-a.at)
  const today=localCalendarDay(new Date())
  const shown=heads.filter(row=>(!bot||row.bot===bot)&&(!type||mime(row)===type)&&matchesArtifactQuery(row,query)&&
    matchesArtifactDateFilter(localCalendarDay(new Date(row.at)),today,date,firstDayOfWeek(language())))
  async function load(req,message=''){
    if(pending.current)return
    const task=pending.current=new AbortController()
    wait(true);report(false);say('')
    try{
      const result=await call('artifact-library',req,task.signal)
      if(task.signal.aborted)return
      fill(result.rows);select(result.selected);ask(null);mark(null);say(message)
      if(req.op==='delete'){from(null);owner('');kind('')}
    }catch{if(!task.signal.aborted){report(true);ask(null)}}
    finally{if(task===pending.current){pending.current=null;wait(false)}}
  }
  useEffect(()=>{
    load({op:'list',target})
    return ()=>{pending.current?.abort();pending.current=null}
  },[])
  useEffect(()=>{mark(value=>value&&[])},[query,date,bot,type])
  function back(){select(null);from(null);mark(null);say('');report(false)}
  const remove=heads=>ask({op:'delete',heads})
  const restore=()=>ask({op:'restore',id,head:history[0].id})
  const refreshing=()=>load({op:'list',target})
  const saving=()=>load({op:'save',target,description:source.description},l('Saved on this device.','已保存在本机。'))
  const clear=()=>{search('');owner('');kind('');span('all')}
  const heading=confirm?(confirm.op==='delete'?l('Delete saved files?','删除已存文件？'):l('Restore as a new version?','恢复为新版本？')):
    active?.name??(target?source.name:title())
  const all=l('All files','全部文件')
  const filterBar=h('div',{className:'hv-ticket-bar'},
    h('input',{className:'bt-input',value:query,type:'search',placeholder:l('Find by name or description','按文件名或说明查找'),
      'aria-label':l('Search saved files','搜索已存文件'),onChange:e=>search(e.target.value)}),
    menu(l('Author','作者'),bot,owner,[['',l('All bots','全部成员')],...new Map(heads.map(row=>[row.bot,member(row)]))]),
    menu(l('Type','类型'),type,kind,[['',l('All types','所有类型')],...new Map(heads.map(row=>[mime(row),artifactTypeLabel(mime(row))]))]),
    menu(l('Saved','保存日期'),date,span,[['all',l('Any time','不限时间')],['today',l('Today','今天')],
      ['week',l('This week','本周')],['month',l('This month','本月')]]),
    h(Choice,{value:view,label:l('Layout','布局'),translate:false,options:[['grid',l('Grid','网格')],['list',l('List','列表')]],
      pick:value=>{setView(value);try{localStorage.setItem(viewKey,value)}catch{}}}))
  function card(row){
    const checked=selection?.includes(row.id)
    const count=rows.filter(item=>item.family===row.family).length
    return h('button',{key:row.id,type:'button',className:'hv-artifact',role:selection?'checkbox':undefined,
      'aria-checked':checked,disabled:busy||(!checked&&selection?.length>=100),onClick:()=>selection?
        mark(checked?selection.filter(key=>key!==row.id):[...selection,row.id]):select(row.id)},
      h('span',{className:'hv-art-type'},selection?(checked?'✓':'○'):h(FileIcon),artifactTypeLabel(mime(row))),
      h('span',null,h('strong',null,row.name),row.description&&h('small',null,row.description)),
      h('small',null,member(row),' · ',fileSizeText(row.size)),h('small',null,when(row),' · ',l(count===1?'1 version':count+' versions',count+' 版')))
  }
  const cancel=l('Cancel','取消'),deleting=confirm?.op==='delete'
  return h(Dialog,{title:heading,label:heading,variant:'modal',portal:true,className:'hv-tickets hv-artifacts',
    focusTrap:true,width:confirm?'min(460px,94vw)':'min(880px,94vw)',onClose:()=>{if(!busy)confirm?ask(null):close()}},
    h('div',{className:'hv-ticket-body','aria-busy':busy},
      busy&&h('p',{role:'status'},l('Working…','处理中…')),
      error&&h('p',{role:'alert'},l('Check the source file, version, access and storage limit, then retry.',
        '操作未完成，请检查源文件、版本、权限和容量后重试。'),btn(l('Refresh','刷新'),refreshing,busy)),
      note&&h('p',{role:'status'},note),
      confirm?h('div',null,h('p',null,deleting?
        l('Permanently delete all saved versions of '+confirm.heads.length+' files? Chat and originals stay intact.',
          '将永久删除 '+confirm.heads.length+' 个文件的全部已存版本，保留聊天和原文件。'):
        l('Append a copy of '+version(active)+'. Keep all versions and the original on disk.',
          '将 '+version(active)+' 复制为最新版本，保留全部历史和磁盘原文件。')),
        h('div',{className:'hv-ticket-bar'},btn(cancel,()=>ask(null),busy),
          btn(deleting?l('Delete permanently','永久删除'):l('Restore','恢复'),
            ()=>load(confirm,deleting?l('Saved copies deleted.','已删除保存的副本。'):l('New version created.','已生成新版本。')),busy,true))):
      target||active?h('div',null,
        h('div',{className:'hv-ticket-bar'},btn(all,back,busy),
          target&&btn(l('Save current file','保存当前文件'),saving,busy,true)),
        target&&h('p',null,l('Save the file as it is on disk now. Copies stay here after chat deletion. 2 MiB per file, 64 MiB total, 500 versions.',
          '保存此刻磁盘上的内容。删除聊天后副本仍保留在本机。单文件最多 2 MiB，总计 64 MiB、500 个版本。')),
        active&&h(Detail,{key:id,active,history,select,busy,restore,member,remove,media:target?[]:shown.filter(row=>playable(mime(row)))})):
      h('div',null,filterBar,
        h('div',{className:'hv-ticket-bar'},h('small',null,l(shown.length+' files',shown.length+' 个文件')),
          selection?btn(cancel,()=>mark(null),busy):btn(l('Select','选择'),()=>mark([]),busy||!shown.length),
          selection&&btn(l('Delete selected','删除所选')+' ('+selection.length+')',()=>remove(selection),busy||!selection.length,true)),
        shown.length?h('div',{className:'hv-art-grid','data-view':view},shown.map(card)):
        !busy&&h('div',{className:'hv-ticket-empty'},heads.length?btn(l('Clear filters','清除筛选'),clear):
          l('Open File versions on a delivered file to save a copy.','在交付卡片中打开“文件版本”即可保存副本。')))))
}

function Detail({active,history,select,busy,restore,member,remove,media}){
  const touch=useRef(null)
  const index=media.findIndex(row=>row.family===active.family)
  const browse=index>=0&&media.length>1&&playable(mime(active))
  const go=step=>{if(!busy&&media[index+step])select(media[index+step].id)}
  const swipe=browse?{
    onTouchStart:e=>{touch.current=e.touches.length===1?e.touches[0]:null},
    onTouchEnd:e=>{
      const start=touch.current,end=e.changedTouches[0]
      touch.current=null
      if(!start||!end)return
      const dx=end.clientX-start.clientX
      if(Math.abs(dx)>Math.max(56,Math.abs(end.clientY-start.clientY)*1.5))go(dx<0?1:-1)
    }
  }:null
  const [compare,toggle]=useState(false),[feedback,say]=useState('')
  const head=history[0],prior=head.id!==active.id
  return h('div',null,
    h('div',{className:'hv-ticket-bar'},
      menu(versions(),active.id,select,history.map(row=>[row.id,version(row)+' · '+when(row)])),
      h('small',null,member(active),' · ',fileSizeText(active.size),
        active.restored&&l(' · Restored from v',' · 恢复自 v')+active.restored),
      prior&&btn(compare?l('Hide comparison','收起对比'):l('Compare with latest','与最新版本对比'),()=>toggle(!compare),busy),
      prior&&btn(l('Restore copy','恢复副本'),restore,busy),
      btn(l('Delete all versions','删除所有版本'),()=>remove([head.id]),busy)),
    active.description&&h('p',null,active.description),
    feedback&&h('p',{role:'status'},feedback),
    h('div',{className:'hv-art-compare',...(!compare&&swipe)},h(Preview,{row:active,say}),compare&&h(Preview,{row:head,say})),
    browse&&!compare&&h('div',{className:'hv-ticket-bar'},btn(l('Previous media','上一个媒体文件'),()=>go(-1),busy||index===0),
      h('small',null,(index+1)+' / '+media.length),btn(l('Next media','下一个媒体文件'),()=>go(1),busy||index===media.length-1)))
}
function Preview({row,say}){
  const [data,set]=useState(null),[attempt,retry]=useState(0)
  useEffect(()=>{
    const task=new AbortController()
    let url
    call('artifact-library',{op:'get',id:row.id},task.signal).then(({bytes})=>{
      if(task.signal.aborted)return
      const raw=Uint8Array.from(atob(bytes),c=>c.charCodeAt(0))
      const type=mime(row)
      let text
      if(['text','markdown','html'].includes(artifactPreviewKind(type))){
        try{text=new TextDecoder('utf-8',{fatal:true}).decode(raw)}catch{}
      }
      if(playable(type))url=URL.createObjectURL(new Blob([raw],{type}))
      set({raw,text,url,type})
    }).catch(()=>{if(!task.signal.aborted)set(false)})
    return ()=>{task.abort();if(url)URL.revokeObjectURL(url)}
  },[row.id,attempt])
  if(data===null)return h('p',{role:'status'},l('Loading…','正在加载…'))
  if(!data)return h('div',{role:'alert'},l('Version unavailable.','此版本不可用。'),
    btn(l('Retry','重试'),()=>{set(null);retry(n=>n+1)}))
  async function copy(){
    const ok=await writeClipboard(data.text).catch(()=>false)
    say(ok?l('Copied','已复制'):l('Could not copy','复制失败'))
  }
  return h('section',null,h('div',{className:'hv-ticket-bar'},h('strong',null,version(row)),
    data.text!=null&&btn(l('Copy text','复制文本'),copy),
    btn(l('Download','下载'),()=>save(row.name,data.raw))),
    data.url&&data.type==='video/mp4'?h('video',{src:data.url,controls:true,preload:'metadata','aria-label':row.name}):
    data.url?h('img',{src:data.url,alt:row.name}):data.text!=null?h('pre',null,data.text):
      h('p',null,l('Download to view this file.','下载后查看此文件。')))
}
