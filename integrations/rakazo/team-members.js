import {createElement as h,useState} from 'react'
import {SelectMenu} from './ui/controls.js'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const sharing=()=>l('Members share chats, Bots and memory in this space only. Bots use the accounts of the person messaging them.',
  '成员共享此空间的会话、Bot 和记忆。其他空间仍然私密。Bot 使用发消息者的账号。')
const retained=()=>l('Access ends. Bots, chats and routines stay in the space.','访问权限将终止。Bot、会话和例行任务会留在空间内。')

export function Members({data,busy,perform,button}){
  const {roster:r,choices,ticket,preview,created,rules}=data||{}
  const [decision,decide]=useState(null)
  const [revealed,reveal]=useState(false)
  function roster(spaceId){void perform('spaces',{spaceId})}
  function confirm(label,detail,action,fields={}){
    return button(label,()=>decide({label,detail,action,...fields}),busy)
  }
  const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
  const back=()=>button(l('Back','返回'),()=>roster(),busy)
  if(preview)return h('section',{className:'hv-space-review'},
    h('h3',null,preview.spaceName),h('p',null,l('Invited by ','邀请人 '),preview.inviterName),
    h('p',null,preview.alreadyMember?l('You already belong to this space.','你已加入此空间。'):sharing()),
    controls(back(),button(preview.alreadyMember?l('Open space','进入空间'):l('Join space','加入空间'),
      ()=>perform('joinSpace',{ticket}),busy,true)))
  if(decision && r){
    const {label,detail,action,userId,enabled}=decision
    return h('section',{className:'hv-space-review'},
      h('h3',null,label,' · ',r.name),h('p',null,detail),
      controls(button(l('Cancel','取消'),()=>decide(null),busy),
        button(l('Confirm','确认'),()=>{
          decide(null)
          void perform('manageSpace',{ticket,action,userId,enabled})
        },busy,true)))
  }
  const paste=h('form',{className:'hv-team-controls hv-space-paste',autoComplete:'off',onSubmit:e=>{
    e.preventDefault()
    const input=e.currentTarget.elements.invite
    const link=input.value.trim()
    input.value=''
    void perform('previewInvite',{link})
  }},h('input',{className:'bt-input',type:'password',name:'invite',autoComplete:'off',spellCheck:false,
    required:true,disabled:busy,maxLength:2300,'aria-label':l('Invitation link','邀请链接'),
    placeholder:l('Paste invitation link','粘贴空间邀请链接')}),
    button(l('Preview','预览'),null,busy))
  if(!r)return h('section',null,paste,!busy && controls(button(l('Reload spaces','重新加载空间'),()=>roster(),busy)))
  if(rules){
    const settingLabels={models:l('Models','模型'),voice:l('Voice','语音'),
      confirmations:l('Confirmations','确认规则'),credentials:l('Credentials','凭据')}
    const line=(label,value)=>h('div',{className:'hv-space-person',key:label},h('span',null,label),h('bdi',null,value))
    return h('section',null,
      h('h3',null,r.name,' · ',l('Space rules','空间规则')),
      h('p',null,l('Read only. Model applies to everyone. Bot creation and tool limits apply to non-owners.',
        '只读。模型限制适用于所有人。创建 Bot 和工具限制适用于非所有者。')),
      line(l('Model','模型'),rules.model?.join(' / ')||l('Per Bot','由各 Bot 决定')),
      line(l('Create Bots','创建 Bot'),rules.membersCreateBots?l('Allowed','允许'):l('Restricted','受限')),
      line(l('Allowed tools','允许的工具'),rules.toolCount??l('No space limit','空间未限制')),
      h('h3',null,l('Your settings','你的设置')),
      Object.entries(settingLabels).map(([key,label])=>line(label,rules.overrides.includes(key)?
        l('Space override','空间单独设置'):l('Account default','跟随账号'))),
      controls(button(l('Back to members','返回成员'),()=>roster(r.spaceId),busy)))
  }
  const row=(p,add=false)=>h('div',{className:'hv-space-person',key:p.userId},
    h('div',null,h('bdi',null,p.name||p.email),
      !add && h('small',null,p.role==='owner'?l('Owner','所有者'):p.guest?l('Guest','访客'):l('Member','成员')),
      p.name && h('div',{className:'hv-space-email',dir:'ltr'},p.email)),
    add?confirm(l('Add','添加'),p.email+' · '+sharing(),'add',{userId:p.userId})
      :r.manage && p.role==='member' && confirm(l('Remove','移除'),p.email+' · '+retained(),'remove',{userId:p.userId}))
  return h('section',{className:'hv-space'},
    controls(h(SelectMenu,{className:'hv-space-picker',variant:'compact',disabled:busy,value:r.spaceId,
      'aria-label':l('Team space','团队空间'),options:choices,onChange:roster}),
      button(l('Space rules','空间规则'),()=>perform('spaces',{spaceId:r.spaceId,rules:true}),busy),
      button(l('Refresh','刷新'),()=>roster(r.spaceId),busy)),
    paste,
    created && h('div',{className:'hv-space-review'},
      h('p',null,l('Copy privately before leaving this view. Expires ','请在离开此页前私下复制。到期时间 '),
        new Date(created.expiresAt).toLocaleString()),
      revealed ? h('input',{className:'bt-input',readOnly:true,'aria-label':l('Single-use link','一次性链接'),
        value:created.url,onFocus:e=>e.target.select(),onClick:e=>e.target.select()})
        : button(l('Show link','显示链接'),()=>reveal(true),busy),
      revealed && button(l('Hide link','隐藏链接'),()=>reveal(false),busy)),
    h('h3',null,l('Members','成员'),' · ',r.members.length),
    r.members.map(p=>row(p)),
    !r.manage?controls(confirm(l('Leave space','退出空间'),retained(),'leave')):
      h('div',null,
        h('h3',null,l('Unused links','未使用的邀请链接'),' · ',r.open),
        controls(r.open>0 && confirm(l('Revoke all links','撤销全部链接'),
          l('All unused invitations to this space will stop working.','此空间所有未使用的邀请链接将立即失效。'),'cancel'),
          r.open>=20?h('p',null,l('Revoke or wait for links to expire.','请撤销链接或等待过期。')):
            confirm(l('Create link','创建链接'),l('Anyone with this link can join once. ','持链接者可以加入一次。')+sharing(),'create')),
        (r.addable.length>0 || r.enroll!==undefined) && h('h3',null,r.organization||l('Organization','组织')),
        r.addable.map(p=>row(p,true)),
        r.enroll!==undefined && controls(confirm(r.enroll?l('Stop auto-enrollment','停止自动加入'):l('Enable auto-enrollment','开启自动加入'),
          r.organization+' · '+(r.enroll?l('Existing members stay.','保留现有成员。'):
            l('Current and future organization members will join. ','当前和未来的组织成员都将加入。')+sharing()),
          'enroll',{enabled:!r.enroll}))))
}
