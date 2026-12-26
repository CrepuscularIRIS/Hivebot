import {createElement as h,useEffect,useState,useRef} from 'react'
import {language,t} from './i18n.js'
import {SelectMenu} from './select-menu.js'
import {Dialog} from './ui/dialog.js'
import {FileIcon,PinIcon,PinMarkIcon,ShareIcon,TrashIcon,PencilIcon,ChevronLeftIcon,CopyIcon,LockIcon,PlusIcon} from './icons.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
export const createPageTitle=()=>l('Create private page','创建私有页面')
const listeners=new Set()
export function openPages(source){for(const open of listeners)open(source)}
const time=value=>new Date(value).toLocaleString(language(),{month:'short',day:'numeric',hour:'2-digit',minute:'2-digit'})
function contents(page){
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

export function PageDesk({actions,showPins}){
  const [pages,list]=useState([]),[view,set]=useState(null),[page,select]=useState(null)
  const [error,report]=useState(''),[busy,wait]=useState(false),[query,filter]=useState('')
  const [title,name]=useState(''),[text,edit]=useState(''),[copied,feedback]=useState(false)
  const locked=useRef(false),source=useRef(null),epoch=useRef(0)
  const pagesTitle=l('Pages','页面')
  const change=mode=>{report('');feedback(false);set(mode)}
  const refresh=async()=>{
    const n=++epoch.current
    const rows=await actions.pages({op:'list'})
    if(n===epoch.current)list(rows)
  }
  useEffect(()=>{
    if(!actions.pages)return
    const launch=origin=>{
      if(locked.current)return
      if(origin?.pageId)return open(origin.pageId)
      select(null);filter('');source.current=origin;change(origin?'create':'list')
      if(!origin)refresh().catch(e=>report(e.message))
    }
    listeners.add(launch)
    const sync=()=>refresh().catch(()=>{})
    sync()
    window.addEventListener('focus',sync)
    return ()=>{listeners.delete(launch);window.removeEventListener('focus',sync)}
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
    const hits=pages.filter(p=>p.title.toLowerCase().includes(query.trim().toLowerCase()))
    body=h('div',null,
      h('input',{type:'search',placeholder:l('Find a page','搜索页面'),value:query,onChange:e=>filter(e.target.value)}),
      hits.length?hits.map(p=>h('button',{key:p.id,type:'button',className:'hv-page-entry',onClick:()=>open(p.id)},
        h(p.pinned?PinMarkIcon:FileIcon),h('span',null,p.title),
        h('small',null,p.shared?local:privateText,' · v',p.version,' · ',time(p.updated)))):
        h('p',{className:'hv-empty'},query?l('No matching pages','没有匹配的页面'):l('Create a page or save a reply from its More menu.','新建页面，或从回复的更多菜单保存。')))
    footer=button(l('New page','新建页面'),()=>draft(null),PlusIcon,true)
  }else if(view==='create'){
    heading=l('Create a private page?','创建私有页面？')
    body=h('p',null,l('Copy this reply’s text and supported charts. The original question, files and chat stay private.','复制这条回复的文字和支持的图表。原问题、文件和聊天记录不会随页面分享。'))
    footer=[button(t('Cancel'),close),button(l('Create page','创建页面'),()=>run('create',source.current),FileIcon,true)]
  }else if(view==='edit'){
    heading=page?l('Edit page','编辑页面'):l('New page','新建页面')
    body=h('div',null,h('input',{placeholder:l('Page title','页面标题'),value:title,onChange:e=>name(e.target.value)}),
      tooLong?h('p',{role:'alert'},l('Use up to 200 characters.','标题最多 200 个字符。')):null,
      h('textarea',{placeholder:l('Page content','页面内容'),value:text,onChange:e=>edit(e.target.value)}),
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
    const status=page.shared?local:privateText
    body=h('div',null,
      h('div',{className:'hv-page-meta'},h(page.shared?ShareIcon:LockIcon),status,' · ',time(page.updated),
        !sharing?h(SelectMenu,{variant:'compact',className:'hv-version','aria-label':l('Version','版本'),value:page.selected,
          options:Array.from({length:page.version},(_,i)=>({value:page.version-i,label:'v'+(page.version-i)})),
          onChange:version=>run('get',{version})}):h('span',null,'v'+page.version)),
      contents(page),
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
      [pagesButton,button(page.pinned?l('Unpin','取消置顶'):l('Pin','置顶'),()=>run('pin',{pinned:!page.pinned}),page.pinned?PinMarkIcon:PinIcon),
        button(l('Edit','编辑'),()=>draft(page),PencilIcon),button(l('Delete','删除'),()=>change('remove'),TrashIcon),
        button(l('Share','分享'),()=>run('get',{link:true}),ShareIcon,true)]
  }else body=h('p',null,l('Opening…','正在打开…'))
  return h('div',{className:'hv-page-root'},
    pins?.length?h('div',{className:'hv-page-pins'},pins.map(p=>h('button',{key:p.id,type:'button',
      onClick:()=>open(p.id),title:p.title},h(PinMarkIcon),h('span',null,p.title)))):null,
    view?h(Dialog,{variant:'modal',portal:true,focusTrap:true,label:heading,title:heading,onClose:close,
      width:view==='create'||view==='remove'||view==='discard'?'min(420px,100%)':'min(620px,100%)',
      className:'hv-pages',busy,footer:Array.isArray(footer)?footer.map((item,i)=>item?h('span',{key:i},item):null):footer},
      h('div',{className:'hv-page-body'},error?h('p',{role:'alert'},error):null,body)):null)
}
