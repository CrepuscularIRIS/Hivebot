import {createElement as h,useState} from 'react'
import {language} from './i18n.js'
import {SelectMenu} from './ui/controls.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
export function feedbackError(code){
  return ({
    feedbackChanged:l('The account, space or review changed. Check again.','账号、空间或确认内容已变化，请重新核对。'),
    feedbackInput:l('Enter a description of up to 2,000 characters.','请填写不超过 2,000 个字符的说明。'),
    feedbackRead:l('Could not check this service. Try again.','无法核对服务状态，请重试。'),
    feedbackRefused:l('This service does not accept feedback here.','当前服务不接受此处的反馈。'),
    feedbackLimit:l('Feedback limit reached. Wait an hour before trying again.','已达到反馈次数上限，请一小时后再试。'),
    feedbackUnknown:l('Delivery unconfirmed. Check with the service before resending.','未确认是否送达。请先向服务方核实，避免重复提交。'),
  })[code]
}
export function FeedbackPanel({data,busy,button,perform,openProfile}){
  const page=data?.feedback
  const [kind,select]=useState(page?.draft?.kind??'feedback')
  const [body,edit]=useState(page?.draft?.description??'')
  const run=(mode,extra={})=>perform('feedback',{mode,ticket:data?.ticket,...extra})
  const kinds=[{value:'feedback',label:l('Feedback','使用建议')},{value:'bug',label:l('Bug report','问题报告')}]
  const back=button(l('Account overview','账号概览'),openProfile,busy)
  const refresh=()=>run('open',{spaceId:page?.space})
  if(data?.feedbackCopy)return h('section',{className:'hv-account-panel hv-team-feedback'},
    h('p',null,l('Copy the text before leaving. It will be cleared when you leave this page.',
      '离开此页会清空文字，请先复制需要保留的内容。')),
    h('textarea',{className:'bt-input',rows:5,readOnly:true,dir:'auto',value:data.feedbackCopy,
      'aria-label':l('Feedback copy','反馈副本'),style:{width:'100%',minHeight:100,boxSizing:'border-box'}}),
    controls(back))
  if(!page)return busy?null:controls(back,button(l('Refresh','刷新'),refresh))
  const review=page.review
  return h('section',{className:'hv-account-panel hv-team-feedback'},
    h(SelectMenu,{className:'hv-space-picker',variant:'compact',value:page.space,options:page.choices,
      disabled:busy||!!review||!!body,'aria-label':l('Feedback space','反馈空间'),onChange:spaceId=>run('open',{spaceId})}),
    !page.enabled ? h('p',null,l('Available only on hosted services with feedback enabled.','只有支持反馈的托管服务可以使用此功能。')):
    page.sent ? h('p',{role:'status'},l('Thanks for your feedback. The service confirmed receipt.','感谢反馈，服务已确认收到。')):
    review ? h('div',null,
      h('strong',null,kinds.find(row=>row.value===review.kind)?.label),
      h('p',{dir:'auto',style:{whiteSpace:'pre-wrap',overflowWrap:'anywhere'}},review.description),
      h('p',null,l('Send this text to the service shown above with this account and space?','确认使用当前账号和空间向上方服务发送这段文字？')),
      controls(button(l('Edit','返回编辑'),()=>run('edit'),busy),button(l('Confirm send','确认发送'),()=>run('apply'),busy,true))):
    h('div',null,
      h(SelectMenu,{variant:'compact',value:kind,options:kinds,'aria-label':l('Feedback type','反馈类型'),disabled:busy,onChange:select}),
      h('textarea',{className:'bt-input',rows:5,maxLength:2000,disabled:busy,autoComplete:'off',dir:'auto',
        'aria-label':l('Description','反馈说明'),placeholder:l('What happened or what could be improved?','遇到了什么问题，或希望改进什么？'),
        style:{display:'block',width:'100%',minHeight:100,marginBlock:'10px',resize:'vertical',boxSizing:'border-box'},
        value:body,onChange:e=>edit(e.target.value)}),
      controls(h('small',null,body.length+' / 2000'),button(l('Review feedback','核对反馈'),
        ()=>run('review',{description:body,kind}),busy||!body.trim(),true))),
    controls(back,page.sent && button(l('Send another','再写一条'),refresh,busy)))
}
