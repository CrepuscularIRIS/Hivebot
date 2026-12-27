import {Audit} from './team-audit.js'
import {Vault} from './team-vault.js'
import {createElement as h,useState} from 'react'
import {SelectMenu} from './ui/controls.js'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const money=cents=>cents===null?l('No limit','不限额'):'$'+(cents/100).toFixed(2)
const role=r=>({owner:l('Owner','所有者'),admin:l('Admin','管理员'),member:l('Member','成员'),guest:l('Guest','访客')})[r]
const controls=(...items)=>h('div',{className:'hv-team-controls'},...items)
function usageDetails(u){
  if(!u)return null
  const usd=new Intl.NumberFormat(language(),{currency:'USD',style:'currency',maximumFractionDigits:6})
  return h('details',{className:'hv-org-usage'},
    h('summary',null,l('Monthly usage','本月用量')),
    h('div',null,l('Calls · ','调用 · '),u.calls,' / ',
      u.missingTokens?l('Known tokens · ','已知 tokens · '):'Tokens · ',u.tokens.toLocaleString(language())),
    h('div',null,l('Measured · ','实测 · '),usd.format(u.measuredUsd),l(' / Estimated · ',' / 估算 · '),usd.format(u.estimatedUsd)),
    u.unpriced>0 && h('div',null,l('Unpriced calls · ','未计价调用 · '),u.unpriced),
    h('div',null,l('Credits spent · ','已结算额度 · '),usd.format(u.settledUsd),
      u.reservedUsd>0 && h('span',null,l(' / Held · ',' / 预留 · '),usd.format(u.reservedUsd))))
}
const policyLabel=key=>({
  allowGuests:l('Guests','访客'),
  allowPersonalMcp:l('Personal MCP servers','个人 MCP 服务'),
  allowCustomApis:l('Custom APIs','自定义 API'),
  allowPersonalPlugins:l('Personal plugins','个人插件'),
  allowPersonalModels:l('Personal models','个人模型'),
  allowNeverAsk:l('Never ask mode','免询问模式'),
  allowPermanentApprovals:l('Permanent approvals','永久审批'),
})[key]
const permission=value=>value?l('Allowed','允许'):l('Blocked','禁止')
const orgTitle=()=>l('Organizations','组织管理')

export function orgError(code){
  return ({
    auditSave:l('Choose a new, writable .jsonl file. Existing files cannot be replaced.','请选择可写的新 .jsonl 文件，不会覆盖已有文件。'),
    auditInput:l('Check the filters and time range.','请核对筛选条件和时间范围。'),
    auditUnknown:l('Check your destination and the service log before retrying the export.','请先核对目标文件和服务记录，避免重复导出。'),
    vaultSite:l('Use HTTPS on port 443 without embedded credentials. Sign in on the saved site only.','请使用无内嵌账号的 HTTPS 网址和默认端口，仅可在已登记的网站登录。'),
    vaultChanged:l('Login or access changed. Reload and review again.','登录项或授权已变化，请重新加载并核对。'),
    vaultBusy:l('Sign-in already in progress. Check the session before retrying.','登录正在进行，请先核对会话再决定是否重试。'),
    vaultInput:l('Check required fields and whether the bot list changed.','请核对必填项和 Bot 授权是否有变化。'),
    vaultDisabled:l('Protected sign-in unavailable. Check the service settings.','受保护登录不可用，请检查服务设置。'),
    vaultRejected:l('Request declined. Verify the site, fields and permissions.','请求被拒绝，请核对站点、输入内容与授权。'),
    vaultUnknown:l('Result uncertain. Reload shared logins before retrying.','操作结果未确认，请重新查看共享登录项后再决定是否重试。'),
    orgAccess:l('Organization unavailable or permission denied. Check your role.','组织不可用或权限不足，请核对角色。'),
    orgLink:l('Use a /join/ invitation from this server. Space links go under Spaces & members.','请使用本服务的 /join/ 组织邀请。空间链接请在「空间成员」中打开。'),
    orgEmail:l('Sign in with the account this invitation was sent to.','请退出并使用收到邀请的邮箱登录。'),
    orgVerify:l('Verify your email with the service before joining.','请先在该服务验证邮箱，再加入组织。'),
    orgDomain:l('The email domain is not on the allowed list. Subdomains must be listed separately.','邮箱域名不在允许列表中。子域名需要单独添加。'),
    orgGone:l('This invitation has expired, been used or been canceled. Request a new one.','邀请已过期、已使用或已撤销，请重新索取。'),
    orgExisting:l('Already a member. Check the roster.','已经是组织成员，请查看名单。'),
    orgChanged:l('The organization or invitation changed. Review it again.','组织或邀请已变更，请重新核对。'),
    orgRate:l('Invitation limit reached. Check pending links before retrying later.','已达邀请频率上限，请先核对待接受列表，稍后再试。'),
    orgInput:l('Review the format, limits and whether the value changed.','请核对格式、数量限制，以及新值是否与原值相同。'),
    orgRejected:l('Server declined this request. Check membership, limits and organization rules.','服务拒绝了请求，请核对成员状态、额度和组织规则。'),
    orgRead:l('Unable to check the organization. Reload to try again.','未能读取组织信息，请重新加载。'),
    deleteUnknown:l('Deletion unconfirmed. Check the organization list and service before trying again. Closing this window may not stop deletion.',
      '删除结果未确认。请核对组织列表及服务状态，避免重复操作。关闭窗口可能无法中止删除。'),
    orgUnknown:l('Result uncertain. Check the roster and pending invitations before retrying.','操作结果未确认。请先核对成员和待接受邀请，避免重复发送。'),
  })[code]
}

export function Organizations({data,busy,perform,button}){
  const {org,invite,ticket,choices,review,notice,link}=data||{}
  const [pane,select]=useState(data?.pane||'people')
  const [query,search]=useState('')
  const [filter,setFilter]=useState('all')
  const [edit,setEdit]=useState(null)
  const [hidden,hide]=useState(false)
  const [typed,confirmName]=useState('')
  const back=(organizationId,tab=pane)=>perform('organizations',{organizationId,pane:tab})
  const stage=(action,extra={})=>perform('reviewOrg',{ticket,action,pane,...extra})
  const cancel=()=>button(l('Cancel','取消'),()=>back(data.organizationId),busy)
  const heading=(text)=>h('h3',null,text)
  if(data?.audit)return h(Audit,{data,perform,busy,button})
  if(data?.vault || data?.vaultReview)return h(Vault,{data,perform,busy,button})
  if(invite)return h('section',{className:'hv-space-review'},
    heading(invite.organizationName),h('p',null,l('Invited by ','邀请人 '),invite.inviterName),
    h('p',null,l('Join with the email above. This adds an organization membership, may count as a seat and may enroll you in shared spaces.',
      '将使用上方邮箱成为组织成员。加入可能占用组织席位，并自动加入该组织的共享空间。')),
    controls(cancel(),button(l('Join organization','加入组织'),()=>perform('joinOrg',{ticket}),busy,true)))
  if(review?.action==='deleteOrganization'){
    return h('section',{className:'hv-space-review hv-org-delete'},
      heading(l('Delete organization','删除组织')),
      h('strong',null,h('bdi',null,review.confirm)),
      h('div',{className:'hv-space-email',dir:'ltr'},data.organizationId),
      h('p',null,l('Permanently deletes this organization, all its spaces, bots, files and shared logins. This cannot be undone.',
        '将永久删除该组织、全部空间、Bot、文件和共享登录项。此操作无法撤销。')),
      h('div',null,l('Guests · ','访客 · '),review.guests),
      h('p',null,l('Guests will lose access. Check subscriptions separately, including app store billing.',
        '访客将失去访问权限。请另行核对订阅，尤其是应用商店扣费。')),
      h('label',null,l('Type the exact organization name','输入完整组织名称'),
        h('input',{className:'bt-input',autoComplete:'off',spellCheck:false,disabled:busy,value:typed,
          onChange:e=>confirmName(e.target.value)})),
      controls(cancel(),button(busy?l('Deleting…','正在删除…'):l('Delete permanently','永久删除'),
        ()=>perform('applyOrg',{ticket,confirm:typed,organizationId:data.organizationId}),busy||typed!==review.confirm)))
  }
  if(review){
    const detail={
      policy:l('Changes the policy across this organization. Allowing a feature can expand member access. Local Hivebot approvals stay unchanged.',
        '变更将影响整个组织。允许使用该功能可能扩大成员权限。Hivebot 本地审批保持不变。'),
      invite:l('Sends invitations through this service. Each link works only for the specified email.',
        '服务将向下列邮箱发送邀请。每条链接仅对应的邮箱可使用。'),
      cancel:l('The unused link will stop working.','未使用的链接将失效。'),
      allow:l('Only listed domains will be eligible for new invitations. Existing members stay.',
        '新邀请将仅限列表内的域名，现有成员保留。'),
      disallow:review.unrestricted?l('Removing the last domain allows any email domain.','移除最后一个域名后，将允许任意邮箱域名。'):
        l('Pending invites for this domain may stop working. Existing members stay.','该域名下待接受的邀请可能失效，现有成员保留。'),
      remove:l('Access to the organization ends. Content in shared spaces stays.','将终止此人的组织访问权限，共享空间中的内容保留。'),
      role:review.next==='admin'?l('Grant admin rights to manage members, invitations and access.','授予管理员权限，可以管理成员、邀请和访问。'):
        l('Remove admin rights and keep membership.','撤销管理员权限，保留成员身份。'),
      budget:l('Monthly credit budget in USD. This changes the spending limit, without buying credits.',
        '调整每月的美元额度上限，不会购买额度。'),
      create:l('Create a separate organization under this account.','使用当前账号创建独立组织。'),
      rename:l('Rename this organization for all members.','所有成员都将看到新的组织名称。'),
    }
    return h('section',{className:'hv-space-review'},heading(review.action==='create'?orgTitle():review.name),
      h('p',null,detail[review.action]),
      review.action==='policy' && h('p',null,policyLabel(review.key),' · ',permission(!review.allowed),' → ',permission(review.allowed)),
      review.email && h('strong',{dir:'ltr'},review.email),
      review.domain && h('strong',{dir:'ltr'},review.domain),
      review.action==='budget' && h('p',null,money(review.before),' → ',money(review.cents)),
      review.next && h('p',null,review.action==='role'?role(review.next):review.next),
      review.emails?.map(email=>h('div',{key:email,dir:'ltr'},email,
        review.renew.includes(email) && h('small',null,l(' · renewal may replace the old link',' · 重新邀请可能使旧链接失效')))),
      controls(cancel(),button(review.action==='invite'?l('Send invitations','发送邀请'):l('Confirm','确认'),
        ()=>perform('applyOrg',{ticket,pane}),busy,true)))
  }
  function form(label,submit,{value='',secret=false,placeholder='',max=300,empty=false,multi=false}={}){
    return h('form',{className:'hv-team-controls hv-org-form',autoComplete:'off',onSubmit:e=>{
      e.preventDefault()
      const field=e.currentTarget.elements.entry
      const raw=field.value
      if(secret)field.value=''
      submit(raw)
    }},h(multi?'textarea':'input',{className:'bt-input',type:multi?undefined:secret?'password':'text',
      name:'entry',defaultValue:value,disabled:busy,required:!empty,maxLength:max,placeholder,
      'aria-label':placeholder||label,autoComplete:'off',spellCheck:false}),button(label,null,busy))
  }
  const paste=form(l('Preview','预览'),value=>perform('previewOrg',{link:value.trim()}),
    {secret:true,placeholder:l('Organization invitation link','组织邀请链接'),max:2300})
  if(!org)return h('section',null,paste,!busy && controls(button(l('Reload organizations','重新加载组织'),()=>back(),busy)))
  if(edit){
    const budget=edit.action==='budget'
    return h('section',{className:'hv-space-review'},
      heading(budget?edit.email:edit.action==='rename'?l('Rename organization','重命名组织'):l('New organization','新建组织')),
      budget && h('p',null,l('Monthly USD limit. Enter 0 to block spending or leave blank for no limit.',
        '每月美元限额。输入 0 禁止消费，留空表示不限额。')),
      form(l('Review','核对'),value=>stage(edit.action,budget?{amount:value,userId:edit.userId}:{name:value}),
        {empty:budget,max:budget?20:60,placeholder:budget?l('Monthly budget','月度预算'):l('Organization name','组织名称'),
          value:budget?(edit.budget===null?'':(edit.budget/100).toFixed(2)):edit.action==='rename'?org.name:''}),
      controls(button(l('Cancel','取消'),()=>setEdit(null),busy)))
  }
  const term=query.trim().toLowerCase()
  const matches=x=>x.toLowerCase().includes(term)
  const people=org.members.filter(m=>(filter==='all'||filter===(m.guest?'guest':m.role)) &&
    (matches(m.email)||matches(m.name)))
  const invitations=org.invitations.filter(i=>matches(i.email))
  const find=label=>h('input',{type:'search',className:'bt-input',autoComplete:'off',spellCheck:false,
    value:query,placeholder:label,'aria-label':label,onChange:e=>{hide(true);search(e.target.value)}})
  const empty=h('p',{role:'status'},l('No matches','没有匹配项'))
  const person=m=>h('div',{className:'hv-space-person hv-org-person',key:m.userId},
    h('div',null,h('bdi',null,m.name||m.email),h('small',null,role(m.guest?'guest':m.role)),
      m.self && h('small',null,l('You','本人')),
      h('div',{className:'hv-space-email',dir:'ltr'},m.email),
      m.budget!==undefined && h('div',{className:'hv-space-email'},l('Monthly budget · ','月度预算 · '),money(m.budget)),usageDetails(m.usage)),
    (m.editBudget||m.editable) && controls(
      m.editBudget && button(l('Budget','预算'),()=>setEdit({...m,action:'budget'}),busy),
      m.changeRole && button(m.role==='admin'?l('Make member','改为成员'):l('Make admin','设为管理员'),()=>stage('role',{userId:m.userId}),busy),
      m.editable && button(l('Remove','移除'),()=>stage('remove',{userId:m.userId}),busy)))
  const pending=i=>h('div',{key:i.index,className:'hv-org-invite'},
    h('div',{className:'hv-space-person hv-org-person'},h('div',null,h('bdi',null,i.email),
      h('div',{className:'hv-space-email'},l('Expires ','到期 '),new Date(i.expiresAt).toLocaleString())),
      controls(link?.index===i.index && !hidden ? button(l('Hide link','隐藏链接'),()=>hide(true),busy):
        button(l('Show link','显示链接'),()=>{hide(false);void perform('orgLink',{ticket,index:i.index,pane})},busy),
        button(l('Revoke','撤销'),()=>stage('cancel',{index:i.index}),busy))),
    link?.index===i.index && !hidden && h('input',{className:'bt-input',value:link.url,
      readOnly:true,'aria-label':l('Private invitation','私密邀请'),onFocus:e=>e.target.select(),onClick:e=>e.target.select()}))
  const tab=(value,label)=>h('button',{className:'bt-soft bt-soft-sm',type:'button',disabled:busy,
    'aria-pressed':pane===value,onClick:()=>{hide(true);search('');setFilter('all');select(value)}},label)
  return h('section',{className:'hv-org'},
    controls(h(SelectMenu,{className:'hv-space-picker',variant:'compact',disabled:busy,
      value:org.organizationId,options:choices,'aria-label':l('Organization','组织'),onChange:id=>back(id,'people')}),
      button(l('Refresh','刷新'),()=>back(org.organizationId),busy)),
    paste,
    notice && h('div',{role:'status',className:'hv-space-review'},notice.deleted?l('Organization deleted','组织已删除'):notice.joined?
      l('Joined organization','已加入组织'):notice.saved?l('Changes saved','变更已保存'):
        h('div',null,l('Email sent by service · ','服务已发邮件 · '),notice.sent,
          notice.manual.length>0 && h('p',null,l('Share privately using Show link · ','请点「显示链接」私下分享 · '),notice.manual.join(', ')),
          notice.failed.length>0 && h('p',null,l('Not invited · ','未能邀请 · '),notice.failed.join(', ')))),
    h('div',{className:'hv-team-controls hv-org-tabs'},tab('people',l('Members','成员')+' · '+org.members.length),
      org.manage && tab('invites',l('Invitations','邀请')+' · '+org.invitations.length),tab('domains',l('Domains','域名')),
      org.policy && tab('policy',l('Policies','策略')),
      org.manage && button(l('Shared logins','共享登录'),()=>perform('openVault',{ticket}),busy),
      button(l('Audit log','审计记录'),()=>perform('openAudit',{ticket}),busy)),
    pane==='policy' && org.policy?h('div',null,
      h('p',null,l('These rules apply to the team service. Local approvals stay unchanged.','规则仅适用于团队服务。本地审批保持不变。')),
      Object.entries(org.policy).map(([key,allowed])=>h('div',{className:'hv-space-person',key},
        h('div',null,policyLabel(key),h('small',null,permission(allowed))),
        button(allowed?l('Block','禁止'):l('Allow','允许'),()=>stage('policy',{key}),busy))),
      heading(l('Integrations','集成')),
      h('p',null,l('Saved connections only. No provider will be contacted.','仅统计已保存的连接，不会访问服务商。')),
      controls(button(l('Load summary','读取统计'),()=>perform('organizations',{organizationId:org.organizationId,inventory:true,ticket,pane}),busy)),
      data.inventory?.length===0 && h('p',{role:'status'},l('No saved connections','暂无已保存的连接')),
      data.inventory?.map((v,i)=>h('div',{className:'hv-space-person',key:i},
        h('bdi',null,v.kind==='mcp'?'MCP':v.name??l('Other apps','其他应用')),
        h('div',null,l('Members · ','成员 · '),v.connectedMembers,l(' / Shared · ',' / 共享 · '),v.shared)))):

    pane==='people'?h('div',null,
      h('div',{className:'hv-team-controls hv-org-form'},
        find(l('Name or email','姓名或邮箱')),
        h(SelectMenu,{className:'hv-board-filter',variant:'compact',value:filter,
          'aria-label':l('Member role','成员角色'),onChange:setFilter,options:[
            {value:'all',label:l('Everyone','所有人')},
            ...(org.manage?['owner','admin','member','guest']:['owner','admin','member']).map(value=>({value,label:role(value)}))
          ]})),
      people.length?people.map(person):empty,
      controls(button(l('New organization','新建组织'),()=>setEdit({action:'create'}),busy),
        org.role==='owner' && button(l('Rename','重命名'),()=>setEdit({action:'rename'}),busy)),
      org.role==='owner' && h('details',{className:'hv-org-delete'},
        h('summary',null,l('Delete organization','删除组织')),
        org.deleteBlock?h('p',null,org.deleteBlock==='last'?
          l('Keep at least one organization you own.','至少保留一个你拥有的组织。'):
          l('There are other members in this organization.','该组织仍有其他正式成员，无法删除。')):
          controls(button(l('Review deletion','核对删除'),()=>stage('deleteOrganization'),busy)))):
    pane==='invites' && org.manage?h('div',null,
      form(l('Review','核对'),addresses=>stage('invite',{addresses}),{multi:true,placeholder:l('Up to 50 emails, separated by commas or lines','最多 50 个邮箱，用逗号或换行分隔'),max:14000}),
      heading(l('Pending invitations','待接受邀请')),
      org.invitations.length>0 && h('div',{className:'hv-team-controls hv-org-form'},find(l('Find email','查找邮箱'))),
      invitations.length?invitations.map(pending):term?empty:null):
    h('div',null,h('p',null,org.domains.length?l('New members must match a listed domain exactly.','新成员邮箱域名须完全匹配。'):
      l('All email domains are allowed.','当前允许所有邮箱域名。')),
      org.domains.map(domain=>h('div',{className:'hv-space-person',key:domain},domain,
        org.manage && button(l('Remove','移除'),()=>stage('disallow',{domain}),busy))),
      org.manage && form(l('Add domain','添加域名'),domain=>stage('allow',{domain}),{placeholder:'example.org'})))
}
