import {createElement as h,useEffect,useState,useRef} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {ComposerVoice} from './composer.js'
import {localMinute,meetingOf,meetingTitle,minutes} from './minutes.mjs'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const btn=(text,onClick,disabled=false,main=false)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick,disabled,'data-primary':main||undefined},text)
// The desktop installs its locale service after importing the client.
const libraryTitle=calendar=>calendar?l('Meetings','会议'):l('Pages','文档')
const fields=(name,props)=>h('input',{'aria-label':name,placeholder:name,className:'bt-input',...props})
const empty=()=>null

export function Library({actions,roster}){
  const [view,open]=useState('')
  return h('div',{className:'hv-library'},
    btn(libraryTitle(false),()=>open('pages')),btn(libraryTitle(true),()=>open('meet')),
    view&&h(Desk,{key:view,calendar:view==='meet',actions,roster,close:()=>open('')}))
}

function Desk({calendar,actions,roster,close}){
  const [rows,list]=useState([])
  const [page,setPage]=useState(null)
  const [subject,title]=useState('')
  const [start,schedule]=useState('')
  const [text,edit]=useState('')
  const [error,problem]=useState('')
  const [busy,pending]=useState(false)
  const [confirm,ask]=useState('')
  const [query,filter]=useState('')
  const [month,monthOf]=useState(localMinute(new Date()).slice(0,7))
  const [mic,enable]=useState(false)
  const [notes,summarize]=useState(false)
  const active=useRef(false)
  const older=page?.selected!==page?.version
  const dirty=page&&(text!==page.text || subject!==(meetingOf(page.title)?.subject??page.title) ||
    start!==(meetingOf(page.title)?.start??page.start??''))
  const pick=p=>{
    const when=meetingOf(p.title)
    title(when?.subject??p.title)
    schedule(when?.start??p.start??'')
    edit(p.text)
    setPage(p);ask('');enable(false);summarize(false)
  }
  const doWork=async work=>{
    if(active.current)return
    active.current=true;pending(true);problem('')
    try{await work()}catch(e){problem(e?.message||l('Reopen the document.','请重新打开文档。'))}
    finally{active.current=false;pending(false)}
  }
  const back=()=>doWork(async()=>{
    // A clean editor (or confirmed discard) has already returned to the
    // library. Do not trap the user there while its rows are refreshing.
    setPage(null);ask('');enable(false);summarize(false)
    list(await actions.pages({op:'list'}))
  })
  useEffect(()=>{void back()},[])
  const read=(pageId,version)=>doWork(async()=>pick(await actions.pages({op:'get',pageId,version,link:true})))
  const exit=()=>{
    if(!page)return close()
    if(busy)return
    if(confirm)return ask('')
    if(dirty)return ask('discard')
    return back()
  }
  const commit=op=>doWork(async()=>{
    const args={op,pageId:page.id,expected:page.version}
    if(op==='edit'||op==='new'){
      args.title=calendar?meetingTitle(subject,start):subject
      args.text=text.trim()?text:l("Agenda","议程")
    }
    if(op==='restore')args.version=page.selected
    const next=await actions.pages(args)
    if(op==='remove'){
      setPage(null);ask('');enable(false)
      list(await actions.pages({op:'list'}))
    } else {
      if(calendar&&start)monthOf(start.slice(0,7))
      pick(next)
    }
  })
  const content=l('Document text','正文')
  const run=page?.id?op=>commit(op):()=>{}
  const visible=rows.filter(r=>(!!meetingOf(r.title)===calendar)&&
    (!calendar||!month||r.title.startsWith(month))&&r.title.toLowerCase().includes(query.trim().toLowerCase()))
  if(calendar)visible.sort((a,b)=>a.title.localeCompare(b.title))
  const terms=notes&&minutes(text)
  const heading=libraryTitle(calendar)
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,title:heading,label:heading,
    width:'min(780px,95vw)',onClose:exit},
    h('div',{className:'hv-paper','aria-busy':busy},
      error&&h('p',{role:'alert'},error),
      confirm?h('div',{className:'hv-paper-actions'},
        h('b',null,({discard:l('Discard unsaved changes?','放弃未保存内容？'),remove:l('Delete all versions?','删除文档及全部版本？'),
          share:l('Anyone with this link on this machine can read this revision.','本机上持有此链接的人可阅读当前版本。')})[confirm]),
        btn(l('Cancel','取消'),()=>ask(''),busy),
        btn(l('Confirm','确认'),()=>confirm==='discard'?back():run(confirm),busy,true)):
      !page?h('div',null,
        h('div',{className:'hv-paper-actions'},
          calendar&&fields(l('Month','月份'),{type:'month',value:month,onChange:e=>monthOf(e.target.value)}),
          fields(l('Search by title','搜索标题'),{type:'search',value:query,onChange:e=>filter(e.target.value)}),
          btn(calendar?l('New meeting','新建会议'):l('New page','新建文档'),()=>{
            const now=localMinute(new Date())
            pick({title:'',text:'',start:calendar&&month&&month!==now.slice(0,7)?month+'-01T09:00':calendar?now:''})
          },busy,true)),
        busy&&!rows.length&&h('p',{role:'status'},l('Loading…','加载中…')),
        !visible.length&&!busy&&!error&&h('p',null,calendar?l('No meetings in this period.','这段时间没有会议。'):l('No matching pages.','没有匹配的文档。')),
        visible.map(row=>{
          const event=meetingOf(row.title)
          return h('button',{key:row.id,type:'button',className:'hv-paper-row',onClick:()=>read(row.id),disabled:busy},
            event&&h('time',null,event.start.replace('T',' ')),
            h('strong',null,event?.subject??row.title),
            h('small',null,row.shared?l('Shared','已共享'):row.botId?l('Chat','会话'):l('Private','私有'),' · v',row.version))
        })):
      h('div',null,
        h('div',{className:'hv-paper-actions'},
          btn(l('Back','返回'),exit,busy),
          page.id&&btn('←',()=>read(page.id,page.selected-1),busy||dirty||page.selected<=1),
          page.id&&h('small',null,'v',page.selected,' / ',page.version),
          page.id&&btn('→',()=>read(page.id,page.selected+1),busy||dirty||!older),
          older?btn(l('Restore as new version','恢复为新版本'),()=>commit('restore'),busy,true):
            btn(l('Save','保存'),()=>commit(page.id?'edit':'new'),busy||!dirty||!subject.trim()||(!calendar&&!text.trim())||(calendar&&!start),true)),
        fields(l('Title','标题'),{value:subject,onChange:e=>title(e.target.value),readOnly:older||busy,maxLength:calendar?180:200}),
        calendar&&fields(l('Local time','本地时间'),{type:'datetime-local',value:start,onChange:e=>schedule(e.target.value),readOnly:older||busy}),
        h('textarea',{className:'bt-input','aria-label':content,placeholder:calendar?l('Add the transcript or notes','输入转写或会议记录'):content,
          value:text,onChange:e=>edit(e.target.value),readOnly:older||busy}),
        calendar&&!older&&h('div',null,
          h('div',{className:'hv-paper-actions'},
            btn(notes?l('Hide summary','隐藏摘要'):l('Summarize locally','本机摘要'),()=>summarize(!notes),!text.trim()||busy),
            h('label',null,h('input',{type:'checkbox',checked:mic,onChange:e=>enable(e.target.checked)}),
              l('Participants agreed to dictation with the configured speech provider.','已征得参会人同意，使用配置的语音服务转写。')),
            mic&&h(ComposerVoice,{sessionId:'hive:minutes',voiceChat:false,disabled:busy,actions,useUi:empty,
              useRoster:selector=>selector(roster),inputActions:{captureInsertion:()=>null,
                insertText:value=>edit(prior=>[prior,value.trim()].filter(Boolean).join('\n'))}}))),
        terms&&h('div',{className:'hv-minutes'},...Object.entries(terms).map(([key,lines])=>lines.length>0&&
          h('section',{key},h('strong',null,({highlights:l('Opening points','开场要点'),decisions:l('Decision excerpts','决策摘录'),tasks:l('Follow-up excerpts','待办摘录')})[key]),
            lines.map((line,i)=>h('p',{key:i},line))))),
        page.id&&!older&&h('div',{className:'hv-paper-actions'},
          btn(l('Delete','删除'),()=>ask('remove'),dirty||busy),
          btn(page.shared?l('Revoke link','撤销链接'):l('Share locally','本机共享'),()=>page.shared?run('private'):ask('share'),busy||dirty),
          page.botId&&h('small',null,l('Chat members may edit this page.','此会话中的成员可以协作编辑。')),
          page.shareUrl&&fields(l('Read-only link','只读链接'),{value:page.shareUrl,readOnly:true,onFocus:e=>e.target.select()})))))
}
