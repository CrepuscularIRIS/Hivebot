import {createElement as h,useState} from 'react'
import {language} from './i18n.js'
import {SelectMenu} from './ui/controls.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
export function referralError(code){
  return ({
    refRead:l('Could not verify referral details. Check the service and refresh.','无法核实推荐信息，请检查服务并刷新。'),
    refChanged:l('The selected space or offer changed. Review again.','当前空间或推荐条件已变化，请重新核对。'),
    refInput:l('Use another organization’s sign-up link from this server.','请使用当前服务上其他组织的注册推荐链接。'),
    refUnknown:l('Could not verify submission. Check your account before trying again.','提交结果未确认。请先核对账号再尝试。'),
  })[code]
}
export function Referrals({data,busy,button,perform,openProfile}){
  const a=data?.referral
  const [copied,notice]=useState(null)
  const run=(mode,extra={})=>perform('referral',{mode,ticket:data?.ticket,...extra})
  const reload=()=>run('open',{spaceId:a?.space})
  const back=controls(button(l('Account overview','账号概览'),openProfile,busy),button(l('Refresh','刷新'),reload,busy))
  if(!a)return busy?null:back
  const review=e=>{
    e.preventDefault()
    const input=e.currentTarget.elements.invite
    const link=input.value
    input.value=''
    if(!busy)void run('review',{link})
  }
  const copy=async()=>{
    try{await navigator.clipboard.writeText(a.copy);notice(true)}
    catch{notice(false)}
  }
  return h('section',{className:'hv-account-panel hv-referral'},
    h(SelectMenu,{className:'hv-space-picker',variant:'compact',value:a.space,options:a.choices,
      disabled:busy||!!a.review,'aria-label':l('Referral space','推荐空间'),onChange:id=>run('open',{spaceId:id})}),
    !a.name?h('p',null,l('No referral offer for this account and space. Check with the organization owner.',
      '当前账号和空间没有可用推荐，请向组织所有者核对。')):
    h('div',null,h('h3',null,l('Organization','组织'),' · ',a.name),
      a.available && h('p',null,l('Eligible trial length in days','可申请试用天数'),' · ',a.days),
      a.review?h('div',{className:'hv-space-review'},
        h('strong',null,l('Referral code ending in ','推荐码尾号 '),a.review),
        h('p',null,l('This may permanently associate this organization with the referrer. No trial or purchase will start.',
          '确认后，此组织可能永久关联至推荐方。不会开通试用或购买。')),
        controls(button(l('Cancel','取消'),reload,busy),button(l('Submit referral','提交推荐码'),()=>run('apply'),busy,true))):
      h('div',null,
        h('p',null,l('Free months earned','已获得免费月数'),' · ',a.rewards),
        a.submitted && h('p',{role:'status'},l('Submitted. The service decides eligibility. This does not confirm a reward.',
          '已提交。资格以服务端判断为准，尚不能确认奖励。')),
        a.copy?h('div',{className:'hv-space-review'},
          h('p',null,l('Only share this sign-up link with intended recipients.','仅向预期接收人分享此注册链接。')),
          h('p',{dir:'ltr',style:{userSelect:'all'}},a.copy),
          copied!==null && h('p',{role:'status'},copied?l('Copied','已复制'):l('Select the link and copy manually.','请选择链接并手动复制。')),
          controls(button(l('Hide','隐藏'),reload,busy),button(l('Copy link','复制链接'),copy,busy))):
          controls(button(l('Show my link','显示我的链接'),()=>run('copy'),busy)),
        a.available && !a.submitted && h('form',{className:'hv-space-review',onSubmit:review},
          h('label',{className:'hv-vault-field'},l('Referral link from another organization','其他组织的推荐链接'),
            h('input',{type:'password',name:'invite',autoComplete:'off',className:'bt-input',required:true,disabled:busy,maxLength:2176})),
          controls(button(l('Review referral','核对推荐'),null,busy))))),
    !a.review && back)
}
