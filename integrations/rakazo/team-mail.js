import {recipientList} from './mail-addresses.mjs'
import {createElement as h,useState} from 'react'
import {language} from './i18n.js'
import {SelectMenu} from './ui/controls.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
const wrap=(...children)=>h('section',{className:'hv-team-mail'},...children)
const copy=text=>h('p',{className:'hv-mail-text',dir:'auto'},text)
const subject=value=>value||l('(No subject)','（无主题）')
const date=value=>Number.isFinite(Date.parse(value))?new Date(value).toLocaleString():''
export function mailError(code){
  const errors={
    mailDenied:l('Mail is disabled or access was denied. Check this service and account.','未启用邮件或访问被拒绝。请核对服务与账号权限。'),
    mailChanged:l('Mail or access changed. Refresh and check before trying again.','邮件或权限发生变化，请刷新后重新核对。'),
    mailInput:l('Check the fields and approved addresses. The service may have rejected the request.','请检查填写内容和收件人授权，服务可能已拒绝请求。'),
    mailRead:l('Mail unavailable. Check the connection and retry.','邮件暂时不可用，请检查连接后重试。'),
    mailLimit:l('Mail limit reached. Check the service before retrying.','已达到邮件限制，请核对服务状态后重试。'),
    mailUnknown:l('Result unconfirmed. Check the mailbox before repeating this action.','操作结果未确认，请先检查邮箱，避免重复操作。')
  }
  return Object.hasOwn(errors,code)?errors[code]:null
}
export function MailPanel({data,perform,busy,button,drafts}){
  const page=data?.mail
  const key=JSON.stringify([page?.space,page?.box,page?.address,page?.thread?.threadId,page?.thread?.replyId])
  const saved=drafts.get(key)
  const [discard,confirmDiscard]=useState(false)
  const [compose,writing]=useState(!!page?.draft)
  const [search,setSearch]=useState(page?.search??'')
  const [label,setLabel]=useState('')
  const [draft,edit]=useState(()=>({
    to:page?.draft?.to.join(', ')??'',cc:page?.draft?.cc.join(', ')??'',
    subject:page?.draft?.subject??'',text:page?.draft?.text??'',
  }))
  const update=value=>{
    edit(value)
    drafts.set(key,value)
    confirmDiscard(false)
  }
  const resume=saved?l('Resume draft','继续编辑'):null
  const run=(mode,extra={})=>perform('mail',{mode,ticket:data?.ticket,...extra})
  const action=(name,fn,primary=false,invalid=false)=>button(name,fn,busy||invalid,primary)
  const reload=action(l('Refresh','刷新'),()=>run('open',{spaceId:page?.space,box:page?.box}))
  if(!page)return busy?null:wrap(data?.mailCopy&&h('div',null,
    h('p',null,l('Copy the body before leaving this screen.','离开此页前请先复制正文。')),copy(data.mailCopy)),controls(reload))
  const {boxes,box,choices,space,thread,review,done,labels,rows,summary}=page
  const select=(name,value,options,onChange,disabled=false)=>h(SelectMenu,{
    'aria-label':name,value,options,variant:'compact',disabled:busy||disabled,onChange})
  const list=(filter={})=>run('list',filter)
  const back=action(l('Back to list','返回列表'),()=>list())
  const locked=!!review||compose||!!thread
  const frame=(...children)=>wrap(
    h('div',{className:'hv-mail-head'},
      select(l('Mail space','邮件空间'),space,choices,spaceId=>run('open',{spaceId}),locked),
      !!box&&select(l('Mailbox','邮箱'),box,boxes,box=>run('open',{spaceId:space,box}),locked)),...children)
  if(!box)return frame(h('p',null,l('No Bot mailbox in this space.','当前空间没有可用的 Bot 邮箱。')),controls(reload))
  if(done)return frame(h('p',{role:'status'},done==='send'?
    l('The service accepted the email. Check Sent for the record.','服务已接受邮件，请在已发送中核对。'):
    l('Mailbox updated.','邮箱已更新。')),controls(back))
  if(review){
    const value=review.value
    const title={send:l('Send email','发送邮件'),create:l('Create label','创建标签'),
      delete:l('Delete label for this mailbox','从此邮箱删除标签'),
      label:review.remove?l('Remove label from thread','从会话移除标签'):l('Add label to thread','给会话添加标签')}[review.action]
    const row=(label,v)=>h('div',null,h('small',null,label),' ',h('bdi',{dir:'ltr'},v))
    return frame(h('strong',null,title),value?h('div',{className:'hv-mail-letter'},
      row(l('From','发件人'),review.from),row(l('To','收件人'),value.to.join(', ')),
      !!value.cc.length&&row(l('Cc','抄送'),value.cc.join(', ')),h('bdi',null,subject(value.subject)),copy(value.text),
      h('p',null,l('This sends an external email. Check every address.','邮件将发往外部，请逐一核对收件地址。'))):copy(review.name),
      controls(action(l('Cancel','取消'),()=>list()),value&&action(l('Edit','返回编辑'),()=>run('edit')),
        action(value?l('Confirm send','确认发送'):l('Confirm change','确认更改'),()=>run('apply'),true)))
  }
  if(compose){
    const issue=recipientList(draft.to,draft.cc).error
    const advice={
      address:l('Check each address. Use commas between named recipients.','请核对地址，带姓名的收件人之间用逗号分隔。'),
      duplicate:l('Remove duplicate recipients in To and Cc.','请删除收件人或抄送中的重复地址。'),
      limit:l('Use at most ten recipients including Cc.','收件人和抄送合计不超过十人。')
    }[issue]
    const needSubject=!thread&&!draft.subject.trim()
    const input=(name,title,maxLength)=>h('label',null,title,h(name==='text'?'textarea':'input',{
      className:'bt-input',maxLength,rows:name==='text'?6:undefined,autoComplete:'off',disabled:busy,
      dir:name==='text'?'auto':'ltr',value:draft[name],readOnly:!!draft.uncertain,onChange:e=>update({...draft,[name]:e.target.value})}))
    return frame(h('p',{role:draft.uncertain?'alert':undefined},draft.uncertain?mailError('mailUnknown'):
      l('Drafts stay in this window until sign-out or close.','草稿仅在本窗口内保留，退出登录或关闭时清空。')),input('to',l('To','收件人'),3300),input('cc',l('Cc','抄送'),3300),
      h('small',{role:'status'},draft.to.trim()&&advice||l('Use names with <address> or separate addresses with spaces. Up to ten.','可用姓名 <邮箱>，或用空格分隔邮箱，最多十人。')),
      input('subject',l('Subject','主题'),500),
      needSubject&&h('small',null,l('Add a subject to this new message.','新邮件需要填写主题。')),
      input('text',l('Body','正文'),20000),
      controls(action(discard?l('Confirm discard','确认放弃'):l('Discard','放弃草稿'),()=>{
          if(!discard)return confirmDiscard(true)
          drafts.delete(key)
          list()
        }),action(l('Back to list','返回列表'),()=>list()),!draft.uncertain&&
        action(l('Review email','核对邮件'),()=>run('review',{action:'send',...draft}),true,!!issue||needSubject||!draft.text.trim())))
  }
  if(thread){
    const last=thread.messages.findLast(m=>!m.sent)??thread.messages.at(-1)
    const state=(actionName,caption)=>action(caption,()=>run('state',{action:actionName}))
    return frame(controls(back,
      summary.unread?state('read',l('Mark read','标为已读')):state('unread',l('Mark unread','标为未读')),
      summary.archived?state('restore',l('Move to inbox','移回收件箱')):state('archive',l('Archive','归档')),
      action(resume||l('Reply','回复'),()=>{
        update(saved??{...draft,to:last.sent?(last.to[0]??''):last.from,subject:'Re: '+thread.subject})
        writing(true)
      },true)),
      h('strong',null,subject(thread.subject)),
      !!labels.length&&h('div',{className:'hv-mail-head'},labels.map(item=>h('button',{
        key:item.id,type:'button',className:'bt-soft bt-soft-sm',disabled:busy,
        'aria-pressed':thread.labelIds.includes(item.id),onClick:()=>run('review',{action:'label',rowId:item.id})
      },(thread.labelIds.includes(item.id)?'✓ ':'+ '),item.name))),
      thread.messages.map((m,i)=>h('article',{className:'hv-mail-letter',key:i},
        h('bdi',{dir:'ltr'},m.from),h('small',null,date(m.receivedAt)),
        !m.verified&&!m.sent&&h('p',null,l('Unverified sender','发件人未经验证')),
        h('div',null,l('To · ','收件人 · '),h('bdi',null,m.to.join(', '))),
        !!m.cc.length&&h('div',null,l('Cc · ','抄送 · '),h('bdi',null,m.cc.join(', '))),
        copy(m.text),!!m.attachments.length&&h('small',null,l('Attachments · ','附件 · '),m.attachments.join(', ')))))
  }
  const folders=[['inbox',l('Inbox','收件箱')],['unread',l('Unread','未读')],['sent',l('Sent','已发送')],['archived',l('Archived','归档')]]
  return frame(h('div',{className:'hv-mail-head'},
    select(l('Folder','文件夹'),page.folder,folders.map(([value,label])=>({value,label})),folder=>list({folder})),
    select(l('Label','标签'),page.labelId,[{value:'',label:l('All labels','全部标签')},...labels.map(a=>({value:a.id,label:a.name}))],labelId=>list({labelId})),
    action(resume||l('Compose','写邮件'),()=>{if(saved)edit(saved);writing(true)},true)),
    h('form',{className:'hv-mail-head',onSubmit:e=>{e.preventDefault();list({search:search.trim()})}},
      h('input',{className:'bt-input',type:'search',maxLength:200,'aria-label':l('Search mail','搜索邮件'),
        placeholder:l('Search mail','搜索邮件'),value:search,disabled:busy,onChange:e=>setSearch(e.target.value)}),
      button(l('Search','搜索'),null,busy)),
    h('details',null,h('summary',null,l('Manage labels','管理标签')),
      h('div',{className:'hv-mail-head'},h('input',{className:'bt-input',maxLength:60,'aria-label':l('New label','新标签'),
        value:label,disabled:busy,onChange:e=>setLabel(e.target.value)}),
        action(l('Add label','添加标签'),()=>run('review',{action:'create',name:label.trim()}),false,!label.trim()),
        page.labelId&&action(l('Delete selected label','删除选中标签'),()=>run('review',{action:'delete',rowId:page.labelId})))),
    rows.map(t=>h('button',{type:'button',className:'hv-mail-row',key:t.id,disabled:busy,onClick:()=>run('thread',{rowId:t.id})},
      h('small',null,t.from,' · ',date(t.date)),h(t.unread?'strong':'span',null,t.unread?'● ':'',subject(t.subject),' · ',t.count),
      h('small',null,t.snippet))),
    !rows.length&&h('p',null,l('No conversations match.','当前筛选下没有邮件。')),
    rows.length===100&&h('p',null,l('Showing 100 results. Narrow the search.','已显示 100 条，请缩小搜索范围。')),
    controls(action(l('Refresh','刷新'),()=>list())))
}
