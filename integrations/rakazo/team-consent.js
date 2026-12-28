import {createElement as h} from 'react'
import {SelectMenu} from './ui/controls.js'
import {language} from './i18n.js'
const l=(en,zh)=>language().startsWith('zh')?zh:en
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
export function sharingError(code){
  return ({
    sharingRead:l('Cannot verify the sharing notice. Check the server and client version.','无法核实共享声明，请检查服务和客户端版本。'),
    sharingChanged:l('The space or notice changed. Refresh and review again.','空间或声明已变更，请刷新并重新核对。'),
    sharingUnknown:l('Could not confirm the result. Refresh before trying again.','未能确认结果。请先刷新再操作。'),
  })[code]
}
export function Sharing({data,busy,button,perform,openProfile}){
  const a=data?.sharing
  const run=(mode,extra={})=>perform('sharing',{mode,ticket:data?.ticket,...extra})
  const refresh=()=>run('open',{spaceId:a?.space})
  const back=button(l('Account overview','账号概览'),openProfile,busy)
  const reload=button(l('Refresh','刷新'),refresh,busy)
  if(!a)return busy?null:controls(back,reload)
  const review=(action,token)=>run('review',{action,token})
  const labels={
    allow:l('Allow','允许'),decline:l('Not now','暂不允许'),revoke:l('Reset choice','撤销选择'),
    reset:l('Reset all choices','重置全部选择'),
  }
  const topics={
    model:[l('Models','模型'),l('Messages, files, bot instructions, memories and connected app content may be sent to run bots.',
      '运行 Bot 时可能发送消息、文件、Bot 指令、记忆和已连接应用的内容。')],
    voice:[l('Voice','语音'),l('Recordings for transcription and text for speech synthesis.','发送录音以转写，发送朗读文本以合成语音。')],
    memory:[l('Memory','记忆'),l('Conversations, names, memories, searches, bot and space IDs for storage and recall.',
      '发送会话、姓名、记忆、搜索内容、Bot 和空间标识，以便存储和检索。')],
  }
  const p=a.pending
  const policy=url=>url && h('small',{className:'hv-policy',dir:'ltr'},url)
  const card=r=>h('div',{key:r.token,className:'hv-space-review'},
    h('strong',{dir:'auto'},r.name),h('span',null,' · ',r.allowed?l('Allowed','已允许'):r.declined?l('Declined','已拒绝'):l('Undecided','未选择')),
    r.detail && h('p',{dir:'auto'},r.detail),policy(r.policy),
    r.optional && h('p',null,l('Optional. Helpers and fallbacks can skip this service.','可选服务。辅助任务和备用模型可以跳过该服务。')),
    !p && controls(!r.allowed && button(labels.allow,()=>review('allow',r.token),busy),
      r.optional && !r.allowed && !r.declined && button(labels.decline,()=>review('decline',r.token),busy),
      (r.allowed || r.declined) && button(labels.revoke,()=>review('revoke',r.token),busy)))
  return h('section',{className:'hv-account-panel hv-sharing'},
    p?h('h3',null,labels[p.action],' · ',a.label):
      h(SelectMenu,{className:'hv-space-picker',variant:'compact',value:a.space,options:a.choices,
        disabled:busy,'aria-label':l('Sharing space','共享空间'),onChange:id=>run('open',{spaceId:id})}),
    a.notice && h('p',{role:'status'},l('Sharing choices updated','已更新共享选择')),
    !p && !a.recipients.length && h('p',null,l('No recipients listed for this space.','此空间未列出接收方。')),
    Object.entries(topics).map(([use,[title,hint]])=>{
      const rows=a.recipients.filter((r,i)=>r.use===use && (!p || i===p.index))
      return rows.length?h('div',{key:use},h('h3',null,title),h('p',null,hint),rows.map(card)):null
    }),
    h('p',null,l('Privacy notice','隐私声明'),' · ',a.version),policy(a.privacy),
    p?h('div',null,
      h('p',null,({
        allow:l('Allow this recipient to process the data above in this space?','允许该接收方处理本空间的上述数据？'),
        decline:l('Skip this optional service in this space?','在本空间跳过此可选服务？'),
        revoke:l('Clear this choice for future requests? Previous transfers cannot be recalled.','撤销此选择会影响后续请求，无法收回已发送的数据。'),
        reset:l('Clear all your approvals and refusals in this space, including services not listed now. This cannot recall data already sent.',
          '清除你在此空间的所有允许和拒绝记录，含当前未列出的服务。已发送的数据无法收回。'),
      })[p.action]),
      controls(button(l('Cancel','取消'),refresh,busy),button(l('Confirm','确认'),()=>run('apply'),busy,true))):
      controls(back,reload,button(labels.reset,()=>review('reset'),busy)))
}
