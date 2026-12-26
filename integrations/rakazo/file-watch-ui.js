import {createElement as h,Fragment,useEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {FileIcon,FolderIcon} from './icons.js'
import {Dialog} from './ui/dialog.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const label=()=>l('File changes','文件变化')
const text=code=>({
  'file-access':l('Check the bot’s working folder and access. Links are not followed.','请核对 Bot 工作目录与权限。不跟随链接。'),
  'file-missing':l('A selection is missing. Restore it or choose another path.','找不到所选路径，请恢复原路径或重新选择。'),
  'folder-changed':l('The working folder changed. Review the selection again.','工作目录已变更，请重新确认所选路径。'),
  'file-limit':l('Too many files or the check timed out. Choose a narrower folder.','文件过多或检查超时，请缩小范围。'),
  'file-path':l('Choose up to 20 valid paths and an interval of 5–1440 minutes.','请选择最多 20 个有效路径，间隔为 5–1440 分钟。'),
  changed:l('Task changed. Review the selection again.','任务已变更，请重新确认所选路径。'),
  paused:l('Paused. Resume this task to check again.','已暂停，恢复后才能检查。'),
  unknown:l('Delivery uncertain. Checks stopped. Review the chat before reconnecting.','投递结果不明，已停止检查。请先核对会话再重连。'),
  busy:l('Task busy. The change is pending.','任务繁忙，稍后重新检查。'),
  delivered:l('Delivered to chat','已投递到会话'),
  waiting:l('Watching for changes','正在监听变化')
})[code]??l('Reopen the task and try again.','请重新打开任务后重试。')
const stamp=t=>new Date(t).toLocaleString(language())
const parent=key=>key.split('/').slice(0,-1).join('/')||'.'
const join=(base,name)=>base==='.'?name:base+'/'+name
function Watch({task,bot,draft,actions,onDone,close}){
  const [watch,save]=useState(null),[editing,edit]=useState(!!draft)
  const [page,list]=useState(null),[paths,pick]=useState([]),[minutes,interval]=useState('15')
  const [busy,wait]=useState(false),[error,fail]=useState('')
  const lock=useRef(false)
  const call=(action,extra)=>actions.routine({id:task.id,action:'event-'+action,
    ...(draft?{draft}:{sessionId:task.sessionId}),expected:watch?.version??null,...extra})
  const op=async(action,extra,accept)=>{
    if(lock.current)return
    lock.current=true;fail('');wait(true)
    try{
      const result=await call(action,extra)
      if(result.error)fail(result.error)
      else await accept(result)
    }catch{fail('unavailable')}
    finally{lock.current=false;wait(false)}
  }
  const browse=(path,offset=0,token=page?.token)=>op('browse',{path,offset,token},list)
  const change=()=>{
    edit(true);list(null);pick(watch.event.paths);interval(String(watch.event.everyMinutes))
    void browse('.',0,null)
  }
  useEffect(()=>{
    if(draft)void browse('.')
    else void op('state',{},r=>save(r.watch))
  },[])
  useEffect(()=>{
    if(editing||!watch)return
    let live=true
    const timer=setInterval(()=>{
      if(!lock.current)call('state',{}).then(r=>{if(live&&!lock.current&&r.watch)save(r.watch)},()=>{})
    },3500)
    return ()=>{live=false;clearInterval(timer)}
  },[editing,watch?.version])
  const enable=()=>op('files',{token:page.token,everyMinutes:Number(minutes),paths,confirm:true,updatedAt:task.updatedAt},
    async r=>{save(r.watch);edit(false);onDone(await actions.schedules())})
  const button=(title,run,primary=false,disabled=false)=>h('button',{type:'button',
    className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':''),onClick:run,disabled:busy||disabled},title)
  const valid=page&&paths.length>0&&Number.isInteger(Number(minutes))&&+minutes>=5&&+minutes<=1440
  const footer=h('div',{className:'hv-routine-buttons'},button(l('Close','关闭'),close),
    editing?button(l('Start watching','开始监听'),enable,true,!valid):watch&&task.status==='active'?h(Fragment,null,
      button(l('Change','更改'),change),
      watch.status!=='unknown'?button(l('Check now','立即检查'),()=>op('check',{},r=>save(r.watch)),true):null):null)
  const toggle=key=>pick(prev=>prev.includes(key)?prev.filter(k=>k!==key):[...prev,key])
  const mark=key=>h('input',{type:'checkbox',checked:paths.includes(key),disabled:paths.length>=20&&!paths.includes(key),
    'aria-label':l('Watch ','监听 ')+key,onChange:()=>toggle(key)})
  const row=entry=>{
    const key=join(page.path,entry.name)
    const icon=h(entry.directory?FolderIcon:FileIcon)
    return h('div',{className:'hv-watch-row',key},mark(key),
      h('button',{type:'button',onClick:()=>entry.directory?browse(key):toggle(key),title:key,
        disabled:!entry.directory&&paths.length>=20&&!paths.includes(key),
        'aria-label':(entry.directory?l('Open ','打开 '):l('Select ','选择 '))+entry.name},
        icon,h('span',null,entry.name),entry.directory?h('small',null,'›'):null))
  }
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,onClose:close,label:label(),title:label(),
    width:'min(510px,100%)',className:'hv-pages',footer,busy},
    h('div',{className:'hv-page-body hv-event-form hv-watch-form'},
      h('strong',null,bot.name,' · ',task.title),
      h('small',null,task.prompt),
      error?h('div',{role:'alert'},text(error),' ',editing?button(l('Reload','重新加载'),()=>{
        list(null);pick([]);void browse('.',0,null)
      }):null):null,
      busy?h('small',{role:'status'},l('Checking…','正在检查…')):null,
      editing&&page?h('fieldset',{disabled:busy},
        h('div',{className:'hv-watch-head'},
          page.path!=='.'?button(l('Up','上一级'),()=>browse(parent(page.path))):null,
          h('label',null,mark(page.path),page.root,page.path==='.'?'':' / '+page.path)),
        h('div',{className:'hv-watch-list'},page.entries.length?page.entries.map(row):
          h('small',null,l('Empty folder','空文件夹'))),
        page.total>80?h('div',{className:'hv-watch-head'},
          button(l('Previous','上一页'),()=>browse(page.path,page.offset-80),false,page.offset===0),
          h('small',null,page.offset+1,'–',page.offset+page.entries.length,' / ',page.total),
          button(l('Next','下一页'),()=>browse(page.path,page.offset+80),false,page.offset+80>=page.total)):null,
        h('div',{className:'hv-watch-picks'},h('small',null,paths.length,' / 20'),
          paths.map(k=>h('button',{key:k,type:'button',className:'bt-soft bt-soft-sm',title:k,
            onClick:()=>toggle(k),'aria-label':l('Remove ','移除 ')+k},k==='.'?page.root:k,' ×'))),
        h('label',{className:'hv-event-field'},l('Check every (minutes)','检查间隔（分钟）'),
          h('input',{type:'number',className:'bt-input',min:5,max:1440,step:1,value:minutes,onChange:e=>interval(e.target.value)})),
        h('small',null,l('Folders include subfolders. Checks compare names, sizes and times. Only relative names and changes go to the model. The bot may use its existing tools.',
          '包含子目录。检查名称、大小和修改时间，向模型提供相对名称和变化。Bot 可按原权限使用工具。'))):null,
      !editing&&watch?h(Fragment,null,
        h('div',{className:'hv-watch-picks'},watch.event.paths.map(k=>h('code',{key:k},k))),
        h('p',{role:['waiting','delivered'].includes(watch.status)?'status':'alert'},text(task.status==='paused'?'paused':watch.status)),
        h('small',null,l('Files ','文件 '),watch.files,' · ',l('Every ','每 '),watch.event.everyMinutes,l(' min',' 分钟'),' · ',l('Deliveries ','已投递 '),watch.count),
        h('small',null,l('Last check ','上次检查 '),stamp(watch.time)),
        watch.detail?h('div',{className:'hv-watch-detail'},h('small',null,l('Last change ','最近变化 '),stamp(watch.lastChange)),h('code',null,watch.detail)):null
      ):null))
}

export function NewFiles({draft,bot,actions,onDone,close}){
  return h(Watch,{task:draft,draft,bot,actions,onDone,close})
}
export function FileButton({task,bot,actions,onView}){
  const [open,show]=useState(false)
  return h(Fragment,null,h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>show(true)},label()),
    open?h(Watch,{task,bot,actions,close:()=>show(false),onDone:view=>{show(false);onView(view)}}):null)
}
