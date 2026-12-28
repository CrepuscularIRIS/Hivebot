// Workspace mail. Each command consumes the last view. No background read receipts.
import {randomUUID} from 'node:crypto'
const paths=new Set(['mailboxes','threads','thread','setThreadState','send',
  'labels/list','labels/create','labels/delete','labels/setOnThread'].map(s=>'/rpc/mail/'+s))
paths.add('/rpc/me')
const validFields=row=>typeof row?.name==='string' && typeof row?.id==='string'
const plain=value=>typeof value==='string'?value:''
const noDirection=/[\u202a-\u202e\u2066-\u2069]/u
const destinations=s=>s.trim()?s.split(/[,;，；]/).map(item=>item.trim()):[]
function draft(req,current,check,text){
  const fields=['to','cc','subject','text']
  check(fields.every(f=>typeof req[f]==='string') && req.to.length<=3300 && req.cc.length<=3300,'mailInput')
  const to=destinations(req.to),cc=destinations(req.cc),all=to.concat(cc)
  check(to.length && all.length<=10 && new Set(all.map(addr=>addr.toLowerCase())).size===all.length &&
    all.every(addr=>text(addr,254) && /^[a-z0-9.!#$%&'*+/?^_{}~=-]+@[a-z0-9.-]+\.[a-z]{2,}$/i.test(addr)) &&
    (!req.subject || text(req.subject,500)) && !noDirection.test(req.subject) && req.text.trim() &&
    req.text.length<=20000 && !/[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(req.text),'mailInput')
  return {to,cc,subject:req.subject.trim(),text:req.text.trim(),
    ...(current?{inReplyToMessageId:current.replyId}:{})}
}
export async function mail(state,req,previous,rpcFor,check,text,navigation){
  const mode=req.mode,open=mode==='open'
  check(open || (previous?.ticket && previous.ticket===req.ticket),'mailChanged')
  const {choices,active}=await navigation(state)
  const space=open?(req.spaceId??active):previous.space
  const name=choices.find(c=>c.value===space)?.label
  check(name && (open || previous.name===name),'mailChanged')
  const rpc=rpcFor(state,{space},paths)
  const me=await rpc.me()
  check(me?.spaceId===space && me.userId===state.user,'mailChanged')
  const boxes=await rpc.mail.mailboxes()
  check(Array.isArray(boxes) && boxes.every(b=>text(b?.id)&&text(b.address)&&text(b.displayName)) &&
    new Set(boxes.map(b=>b.id)).size===boxes.length,'mailRead')
  const box=open?(req.box??boxes[0]?.id):previous.box
  const selected=boxes.find(b=>b.id===box)
  check((open && !boxes.length && !box) || selected && (open || selected.address===previous.address),'mailChanged')
  const address=selected?.address
  const ticket=randomUUID()
  const page={space,choices,box,address,boxes:boxes.map(b=>({value:b.id,label:b.displayName+' · '+b.address+' ('+b.unreadCount+')'}))}
  const commit=(extra={},context={})=>{
    state.mail={ticket,space,name,address,box,...context}
    return {ticket,mail:{...page,...extra}}
  }
  if(!selected)return commit()
  const mailboxId=selected.id
  const rpcMail=rpc.mail
  const query=open?{folder:'inbox',search:'',labelId:''}:previous.query
  const readLabels=async()=>{
    const labels=await rpcMail.labels.list({mailboxId})
    check(Array.isArray(labels)&&labels.every(l=>validFields(l)&&l.mailboxId===box),'mailChanged')
    return labels.map(({id,name})=>({id,name}))
  }
  const detail=async threadId=>{
    const row=await rpcMail.thread({mailboxId,threadId})
    check(row?.mailboxId===box && row.id===threadId && Array.isArray(row.messages) && row.messages.length &&
      row.messages.every(m=>m?.mailboxId===box && m.threadId===threadId && text(m.id)),'mailChanged')
    const last=row.messages.at(-1).id
    check(Array.isArray(row.labels) && row.labels.every(l=>validFields(l)&&l.mailboxId===box),'mailChanged')
    const replyId=row.messages.findLast(m=>!m.sent)?.id??last
    return {threadId,last,replyId,subject:plain(row.subject),labelIds:row.labels.map(l=>l.id),
      messages:row.messages.map(m=>({
        from:plain(m.fromAddress),subject:plain(m.subject),text:plain(m.text),
        to:m.to.map(plain),cc:m.cc.map(plain),sent:m.sent===true,verified:m.verified===true,
        receivedAt:plain(m.receivedAt),attachments:m.attachments.map(a=>plain(a.name)),
      }))}
  }
  if(open || mode==='list'){
    const folder=open?query.folder:req.folder??query.folder
    const search=open?'':req.search??query.search
    const labelId=open?'':req.labelId??query.labelId
    const labels=await readLabels()
    check(['inbox','unread','sent','archived'].includes(folder) && (search==='' || text(search,200)) &&
      (labelId==='' || labels.some(l=>l.id===labelId)),'mailInput')
    const {threads}=await rpcMail.threads({mailboxId,folder,limit:100,...(search?{search}:{}),...(labelId?{labelId}:{})})
    check(Array.isArray(threads) && threads.length<=100 && threads.every(t=>t?.mailboxId===box && text(t.id) && text(t.lastMessageId)),'mailRead')
    const rows=threads.map(t=>({id:t.id,from:plain(t.fromAddress),subject:plain(t.subject),snippet:plain(t.snippet),
      unread:t.unread===true,archived:t.archived===true,count:t.messageCount,date:plain(t.lastMessageAt)}))
    const filter={folder,search,labelId}
    return commit({rows,labels,...filter},{query:filter,labels,rows})
  }
  const ready=previous.review
  if(mode==='apply'){
    check(ready && previous.until>Date.now(),'mailChanged')
    if(ready.action==='send'){
      const sent=await rpcMail.send({mailboxId,...ready.value})
      check(text(sent?.id) && text(sent.threadId),'mailUnknown')
    }else if(ready.action==='delete'){
      check((await readLabels()).some(l=>l.id===ready.id&&l.name===ready.name),'mailChanged')
      check((await rpcMail.labels.delete({mailboxId,labelId:ready.id}))?.ok,'mailUnknown')
    }else if(ready.action==='create'){
      check((await rpcMail.labels.create({mailboxId,name:ready.name}))?.mailboxId===box,'mailUnknown')
    }else if(ready.action==='label'){
      const {threadId,labelIds,last}=previous.thread
      const current=await detail(threadId)
      const labels=await readLabels()
      check(current.last===last && current.labelIds.length===labelIds.length && current.labelIds.every(id=>labelIds.includes(id)) &&
        labels.some(l=>l.id===ready.id&&l.name===ready.name),'mailChanged')
      const ids=ready.remove?labelIds.filter(id=>id!==ready.id):[...labelIds,ready.id]
      const result=await rpcMail.labels.setOnThread({mailboxId,threadId,labelIds:ids})
      check(Array.isArray(result)&&result.length===ids.length&&result.every(l=>l.mailboxId===box&&ids.includes(l.id)),'mailUnknown')
    }else check(false,'mailChanged')
    return commit({done:ready.action},{query:{...query,labelId:''}})
  }
  if(mode==='state'){
    const thread=previous.thread
    check(thread && !ready && ['read','unread','archive','restore'].includes(req.action),'mailChanged')
    const {threadId,last}=thread
    const change=['read','unread'].includes(req.action)?{read:req.action==='read'}:{archived:req.action==='archive'}
    const result=await rpcMail.setThreadState({mailboxId,threadId,throughMessageId:last,...change})
    check(result?.threadId===threadId && Number.isInteger(result.updated),'mailUnknown')
    return commit({done:req.action},{query})
  }
  if(mode==='thread'){
    const summary=previous.rows?.find(row=>row.id===req.rowId)
    check(summary,'mailChanged')
    const thread=await detail(summary.id),labels=await readLabels()
    return commit({thread,labels,summary},{query,thread,labels,summary})
  }
  if(mode==='edit'){
    check(ready?.action==='send','mailChanged')
    return commit({draft:ready.value,thread:previous.thread},{query,thread:previous.thread})
  }
  check(mode==='review'&&!ready,'mailChanged')
  let review
  if(req.action==='send'){
    check(!noDirection.test(address),'mailChanged')
    review={action:'send',from:address,value:draft(req,previous.thread,check,text)}
  }else if(req.action==='create'){
    check(text(req.name,60) && !noDirection.test(req.name),'mailInput')
    review={action:'create',name:req.name.trim()}
  }else{
    const label=previous.labels?.find(l=>l.id===req.rowId)
    check(label && (req.action==='delete' || req.action==='label'&&previous.thread),'mailChanged')
    review={action:req.action,id:label.id,name:label.name,remove:previous.thread?.labelIds.includes(label.id)}
  }
  return commit({review,replyThread:previous.thread?.threadId},{review,thread:previous.thread,query,until:Date.now()+180000})
}
