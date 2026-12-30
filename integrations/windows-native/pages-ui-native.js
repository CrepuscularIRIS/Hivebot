import {createElement as h,useEffect,useState,useRef,useMemo} from 'react'
import {language} from './i18n.js'
import {Dialog} from './ui/dialog.js'
import {ComposerVoice} from './composer.js'
import {localMinute,meetingOf,meetingTitle,excerpts,monthGrid} from './minutes.mjs'
import {computeLineDiffAsync,buildDiffHunks} from '../../../app/ui/src/myers-diff.js'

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

function Calendar({grid,day,select,move}){
  const today=localMinute(new Date()).slice(0,10)
  const weekdays=l(['Mo','Tu','We','Th','Fr','Sa','Su'],['一','二','三','四','五','六','日'])
  return h('div',{className:'hv-month'},
    h('div',{className:'hv-month-nav'},
      btn(l('Previous','上月'),()=>move(grid.previous),!grid.previous),
      btn(l('Today','今天'),()=>{move(today.slice(0,7));select(today)}),
      btn(l('Next','下月'),()=>move(grid.next),!grid.next)),
    h('div',{className:'hv-month-days'},
      weekdays.map(d=>h('small',{key:d},d)),
      grid.days.map(({date,count},i)=>h('button',{type:'button',key:date,
        style:i===0?{gridColumnStart:grid.offset+1}:undefined,
        'aria-label':date+' · '+l(count===1?'1 meeting':count+' meetings',count+' 场会议'),
        'aria-current':date===today?'date':undefined,'aria-pressed':date===day,
        'data-date':date,'data-meetings':count,onClick:()=>select(day===date?'':date)},i+1))))
}

function Summary({groups,labels,locate,draft,blocked,busy}){
  const [limit,show]=useState(8)
  const more=Object.values(groups).some(lines=>lines.length>limit)
  return h('div',{className:'hv-minutes'},
    h('small',null,l('Local excerpts. Select a line to check the transcript.','本机摘录，点击句子可核对原文。')),
    ...Object.entries(groups).map(([key,lines])=>lines.length>0&&
      h('section',{key,'data-excerpt':key},h('strong',null,labels[key]),
        lines.slice(0,limit).map(row=>h('button',{type:'button',key:row.start,onClick:()=>locate(row),
          disabled:busy,title:l('Find in transcript','在原文中定位')},row.line)))),
    h('div',{className:'hv-paper-actions'},
      more&&btn(l('Show more','显示更多'),()=>show(limit+16),busy),
      more&&h('small',null,l('Draft includes all excerpts.','草稿包含全部摘录。')),
      blocked?h('small',null,blocked):btn(l('Draft minutes','起草纪要'),draft,busy,true)))
}

// Read the exact saved versions shown by the editor. A later collaboration
// update must not silently change the right side of an open comparison.
function RevisionDiff({page,actions}){
  const [state,set]=useState(null)
  const [limit,more]=useState(100)
  const [attempt,retry]=useState(0)
  const current=page.selected===page.version
  const from=current?page.version-1:page.selected
  const to=page.version
  const read=actions.pages
  useEffect(()=>{
    const controller=new AbortController()
    const {signal}=controller
    async function compare(){
      set(null)
      const other=await read({op:'get',pageId:page.id,version:current?from:to})
      if(signal.aborted)return
      const [a,b]=current?[other,page]:[page,other]
      const diff=await computeLineDiffAsync(a.text,b.text,{signal})
      if(signal.aborted)return
      const lines=[]
      if(diff.added || diff.removed){
        for(const part of buildDiffHunks(diff.rows,{context:2})){
          if(part.type==='gap')lines.push({kind:'gap',text:'… '+part.count+' …'})
          else for(let i=part.start;i<part.end;i++)lines.push(diff.rows[i])
        }
      }
      set({lines,added:diff.added,removed:diff.removed,title:a.title===b.title?null:[a.title,b.title]})
    }
    compare().catch(()=>{if(!signal.aborted)set({failed:true})})
    return ()=>controller.abort()
  },[page,current,from,to,attempt,read])
  return h('section',{className:'hv-revision','aria-busy':!state},
    h('header',null,h('strong',null,'v',from,' → v',to),
      !state?h('span',{role:'status'},l('Comparing…','正在对照…')):
      state.failed?btn(l('Retry comparison','重新对照'),()=>retry(attempt+1)):
      h('span',{role:'status'},'+',state.added,'  −',state.removed)),
    state?.title&&h('div',{className:'hv-revision-title'},state.title.join(' → ')),
    state?.lines?.length===0&&h('p',null,l('No body changes','正文无变化')),
    state?.lines?.length>0&&h('div',{className:'hv-diff-lines',tabIndex:0},
      state.lines.slice(0,limit).map((line,i)=>h('div',{key:i,'data-change':line.kind},
        h('small',null,line.oldNum),h('small',null,line.newNum),
        h('span',null,({add:'+',del:'−'})[line.kind]??' '),h('code',null,line.text,
          line.noNewline?l(' (no final newline)','（末尾无换行）'):''))),
      state.lines.length>limit&&btn(l('More lines','查看更多行'),()=>more(limit+100))))
}

function Desk({calendar:meetings,actions,roster,close}){
  const [origin,setOrigin]=useState(null)
  const calendar=meetings&&!origin
  const transcript=useRef(null)
  const paper=useRef(null)
  const [rows,list]=useState([])
  const [page,setPage]=useState(null)
  const [subject,title]=useState('')
  const [start,schedule]=useState('')
  const [text,edit]=useState('')
  const [error,problem]=useState('')
  const [conflict,setConflict]=useState(false)
  const [comparing,compare]=useState(false)
  const [busy,pending]=useState(false)
  const [confirm,ask]=useState('')
  const [query,filter]=useState('')
  const [month,monthOf]=useState(localMinute(new Date()).slice(0,7))
  const [day,selectDay]=useState('')
  const moveMonth=month=>{monthOf(month);selectDay('')}
  const [mic,enable]=useState(false)
  const [notes,summarize]=useState(false)
  const active=useRef(false)
  const older=page?.selected!==page?.version
  const dirty=page&&(text!==page.text || subject!==(meetingOf(page.title)?.subject??page.title) ||
    start!==(meetingOf(page.title)?.start??page.start??''))
  const pick=p=>{
    compare(false)
    const when=meetingOf(p.title)
    title(when?.subject??p.title)
    schedule(when?.start??p.start??'')
    edit(p.text)
    setPage(p);ask('');enable(false);summarize(false);setConflict(false)
  }
  const doWork=async work=>{
    if(active.current)return
    active.current=true;pending(true);problem('')
    try{await work()}catch(e){problem(e?.message||l('Reopen the document.','请重新打开文档。'))}
    finally{active.current=false;pending(false)}
  }
  const returnToMeeting=()=>{
    pick(origin);setOrigin(null);summarize(true)
    if(paper.current)paper.current.scrollTop=0
  }
  const back=()=>doWork(async()=>{
    if(origin)return returnToMeeting()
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
    // A conflict copy gets a fresh ID. It cannot inherit a chat binding or a shared link.
    const copying=op==='copy'
    if(copying&&(!dirty||!conflict||!page.id||older))return
    const args=copying?{op:'new'}:{op,pageId:page.id,expected:page.version}
    if(op==='edit'||op==='new'||copying){
      if(origin&&meetingOf(subject.trim()))throw Error(l('Use a document title without a calendar prefix.','请使用不带日历时间前缀的文档标题。'))
      const label=copying?Array.from(l('Copy · ','副本 · ')+subject.trim()).slice(0,calendar?180:200).join(''):subject
      args.title=calendar?meetingTitle(label,start):label
      args.text=text.trim()?text:l("Agenda","议程")
    }
    if(op==='restore')args.version=page.selected
    let next
    try {next=await actions.pages(args)}
    catch(err){
      if(op!=='edit'||!String(err?.message).includes('Page changed.'))throw err
      setConflict(true)
      problem(l('The original changed or was removed. Your draft is still here. Save a private copy or go back to reopen the original.',
        '原件已更改或被删除。草稿仍在，可另存为私有副本，或返回列表重开原件。'))
      return
    }
    if(op==='remove'){
      if(origin)return returnToMeeting()
      list(current=>current.filter(row=>row.id!==page.id))
      setPage(null);ask('');enable(false)
      list(await actions.pages({op:'list'}))
    } else {
      if(calendar&&start){
        monthOf(start.slice(0,7))
        if(day)selectDay(start.slice(0,10))
        if(!next.title.toLowerCase().includes(query.trim().toLowerCase()))filter('')
      }
      pick(next)
    }
  })
  const content=l('Document text','正文')
  const run=page?.id?op=>commit(op):()=>{}
  const matches=rows.filter(r=>(!!meetingOf(r.title)===calendar)&&
    (!calendar||!month||r.title.startsWith(month))&&r.title.toLowerCase().includes(query.trim().toLowerCase()))
  const grid=calendar&&!page&&monthGrid(month,matches)
  const visible=calendar&&day?matches.filter(r=>r.title.startsWith(day+'T')):matches
  if(calendar)visible.sort((a,b)=>a.title.localeCompare(b.title))
  const terms=useMemo(()=>notes?excerpts(text):null,[notes,text])
  const labels={highlights:l('Opening points','开场要点'),decisions:l('Decision excerpts','决策摘录'),
    tasks:l('Follow-up excerpts','待办摘录'),review:l('Check wording','待核对')}
  const blocked=mic?l('Finish dictation and switch it off before drafting.','请结束听写并取消勾选转写后再起草。'):
    dirty||!page?.id?l('Save the meeting before drafting minutes.','先保存会议，再起草纪要。'):''
  const locate=({start,end})=>{
    const area=transcript.current
    if(!area)return
    area.focus()
    area.setSelectionRange(start,end)
    area.scrollIntoView({block:'center'})
  }
  // A separate, unsaved private Page. No shared link, Bot binding or write
  // until the user explicitly saves it with the normal Page controls.
  const draft=()=>{
    if(blocked||busy||!terms||older)return
    const parts=[subject,start.replace('T',' ')+' · '+l('Meeting','会议记录')+' v'+page.version]
    for(const [key,lines] of Object.entries(terms)){
      if(lines.length)parts.push(labels[key]+'\n'+lines.map(row=>'• '+row.line).join('\n'))
    }
    setOrigin(page)
    pick({title:'',text:''})
    title(l('Minutes · ','纪要 · ')+subject)
    edit(parts.join('\n\n'))
    paper.current.scrollTop=0
  }
  const create=()=>{
    const now=localMinute(new Date())
    let initial=''
    if(calendar){
      if(day)initial=day+'T09:00'
      else if(month&&month!==now.slice(0,7))initial=month+'-01T09:00'
      else initial=now
    }
    pick({title:'',text:'',start:initial})
  }
  const heading=libraryTitle(calendar)
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,title:heading,label:heading,
    width:'min(780px,95vw)',onClose:exit},
    h('div',{className:'hv-paper','aria-busy':busy,ref:paper},
      error&&h('p',{role:'alert'},error),
      confirm?h('div',{className:'hv-paper-actions'},
        h('b',null,({discard:l('Discard unsaved changes?','放弃未保存内容？'),remove:l('Delete all versions?','删除文档及全部版本？'),
          share:l('Anyone with this link on this machine can read this revision.','本机上持有此链接的人可阅读当前版本。')})[confirm]),
        btn(l('Cancel','取消'),()=>ask(''),busy),
        btn(l('Confirm','确认'),()=>confirm==='discard'?back():run(confirm),busy,true)):
      !page?h('div',null,
        h('div',{className:'hv-paper-actions'},
          calendar&&fields(l('Month','月份'),{type:'month',min:'0001-01',max:'9999-12',value:month,onChange:e=>moveMonth(e.target.value)}),
          fields(l('Search by title','搜索标题'),{type:'search',value:query,onChange:e=>filter(e.target.value)}),
          btn(calendar?l('New meeting','新建会议'):l('New page','新建文档'),create,busy,true)),
        h('div',{className:grid?'hv-diary':undefined},
          grid&&h(Calendar,{grid,day,select:selectDay,move:moveMonth}),
          h('div',{className:grid?'hv-agenda':undefined},
          grid&&h('div',{className:'hv-agenda-title'},
            h('strong',null,day||month,' · ',l(visible.length===1?'1 meeting':visible.length+' meetings',visible.length+' 场会议')),
            day&&btn(l('All month','整月'),()=>selectDay(''))),
          busy&&!rows.length&&h('p',{role:'status'},l('Loading…','加载中…')),
          !visible.length&&!busy&&!error&&h('p',null,calendar?l('No meetings in this period.','这段时间没有会议。'):l('No matching pages.','没有匹配的文档。')),
          visible.map(row=>{
            const event=meetingOf(row.title)
            return h('button',{key:row.id,type:'button',className:'hv-paper-row',onClick:()=>read(row.id),disabled:busy},
              event&&h('time',null,event.start.replace('T',' ')),
              h('strong',null,event?.subject??row.title),
              h('small',null,row.shared?l('Shared','已共享'):row.botId?l('Chat','会话'):l('Private','私有'),' · v',row.version))
          })))):
      h('div',null,
        h('div',{className:'hv-paper-actions'},
          btn(origin?l('Back to meeting','返回会议'):l('Back','返回'),exit,busy),
          page.id&&btn('←',()=>read(page.id,page.selected-1),busy||dirty||page.selected<=1),
          page.id&&h('small',null,'v',page.selected,' / ',page.version),
          page.id&&btn('→',()=>read(page.id,page.selected+1),busy||dirty||!older),
          page.version>1&&btn(comparing?l('Hide changes','收起对照'):l('Compare versions','对照版本'),
            ()=>compare(!comparing),busy||dirty),
          conflict&&dirty?btn(l('Save private copy','另存私有副本'),()=>commit('copy'),
            busy||!subject.trim()||(!calendar&&!text.trim())||(calendar&&!start),true):
          older?btn(l('Restore as new version','恢复为新版本'),()=>commit('restore'),busy,true):
            btn(l('Save','保存'),()=>commit(page.id?'edit':'new'),busy||!dirty||!subject.trim()||(!calendar&&!text.trim())||(calendar&&!start),true)),
        comparing&&!dirty&&h(RevisionDiff,{page,actions}),
        origin&&h('p',{className:'hv-minute-hint',role:'status'},page.id&&dirty?
          l('Unsaved changes to the minutes.','纪要有未保存的修改。'):page.id?
          l('Saved separately in Pages. Changes here do not edit the meeting.','已单独存入文档。修改此文档不会改动原会议。'):
          l('Review before saving. This creates a private page that stays if the meeting is deleted.',
            '请核对后保存为私有文档。删除会议不会删除这份纪要。')),
        fields(l('Title','标题'),{value:subject,onChange:e=>title(e.target.value),readOnly:older||busy,maxLength:calendar?180:200}),
        calendar&&fields(l('Local time','本地时间'),{type:'datetime-local',value:start,onChange:e=>schedule(e.target.value),readOnly:older||busy}),
        h('textarea',{ref:transcript,className:'bt-input','aria-label':content,placeholder:calendar?l('Add the transcript or notes','输入转写或会议记录'):content,
          value:text,onChange:e=>edit(e.target.value),readOnly:older||busy}),
        calendar&&!older&&h('div',null,
          h('div',{className:'hv-paper-actions'},
            btn(notes?l('Hide summary','隐藏摘要'):l('Summarize locally','本机摘要'),()=>summarize(!notes),!text.trim()||busy),
            h('label',null,h('input',{type:'checkbox',checked:mic,onChange:e=>enable(e.target.checked)}),
              l('Participants agreed to dictation with the configured speech provider.','已征得参会人同意，使用配置的语音服务转写。')),
            mic&&h(ComposerVoice,{sessionId:'hive:minutes',voiceChat:false,disabled:busy,actions,useUi:empty,
              useRoster:selector=>selector(roster),inputActions:{captureInsertion:()=>null,
                insertText:value=>edit(prior=>[prior,value.trim()].filter(Boolean).join('\n'))}}))),
        terms&&h(Summary,{groups:terms,labels,locate,draft,blocked,busy}),
        page.id&&!older&&h('div',{className:'hv-paper-actions'},
          btn(l('Delete','删除'),()=>ask('remove'),dirty||busy),
          btn(page.shared?l('Revoke link','撤销链接'):l('Share locally','本机共享'),()=>page.shared?run('private'):ask('share'),busy||dirty),
          page.botId&&h('small',null,l('Chat members may edit this page.','此会话中的成员可以协作编辑。')),
          page.shareUrl&&fields(l('Read-only link','只读链接'),{value:page.shareUrl,readOnly:true,onFocus:e=>e.target.select()})))))
}
