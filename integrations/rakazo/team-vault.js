import {createElement as h,useState} from 'react'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
const title=()=>l('Shared logins','共享登录')
const label=a=>({
  create:l('Add login','添加登录项'),setAgents:l('Bot access','Bot 授权'),
  remove:l('Delete login','删除登录项'),revokeSession:l('Revoke session','撤销会话'),
  signIn:l('Protected sign-in','受保护登录'),
})[a]

export function Vault({data,perform,busy,button}){
  const [edit,select]=useState(null)
  const {vault:v,vaultReview:r,ticket}=data
  const {organizationId,organization,agents}=v||r
  const back=()=>perform('organizations',{organizationId})
  const cancel=()=>button(l('Cancel','取消'),()=>r?perform('openVault',{ticket}):select(null),busy)
  const review=(action,item,extra)=>perform('reviewVault',{action,loginId:item?.id,...extra,ticket})
  const apply=extra=>perform('applyVault',{...extra,ticket})
  const names=ids=>agents.filter(a=>ids.includes(a.id)).map(a=>a.name+' · '+a.id).join(', ')||l('No bots','未授权 Bot')
  const field=(name,text,initial='',max=300,type='text')=>h('label',{className:'hv-vault-field'},text,
    h('input',{className:'bt-input',type,name,defaultValue:initial,required:true,maxLength:max,disabled:busy,
      spellCheck:false,autoCapitalize:'none',autoComplete:type==='password'?'new-password':'off',
      'data-1p-ignore':true,'data-lpignore':'true'}))
  function loginForm(){
    return h('form',{autoComplete:'off',onSubmit:e=>{
      e.preventDefault()
      if(busy)return
      const form=e.currentTarget
      const args=Object.fromEntries(new FormData(form))
      form.elements.username.value=''
      form.elements.password.value=''
      void apply(args)
    }},
    h('p',null,l('The team server shown above receives these credentials. Its protected browser signs in and saves a shared session. Only continue if you trust that server.',
      '上方团队服务将收到账号和密码，通过受保护浏览器登录并保存共享会话。仅在信任该服务时继续。')),
    field('url',l('Sign-in page','登录页面'),r.item.origin,2048,'url'),
    h('p',null,l('Use the exact labels and heading on that site.','请填写该网站上的实际控件标签和登录成功后的标题。')),
    h('div',{className:'hv-vault-grid'},
      field('usernameLabel',l('Username field label','账号框标签')),
      field('passwordLabel',l('Password field label','密码框标签')),
      field('submitLabel',l('Button label','登录按钮文字')),
      field('successHeading',l('Success heading','成功页标题')),
      field('username',l('Site username','网站账号'),'',4096,'password'),
      field('password',l('Site password','网站密码'),'',4096,'password')),
    controls(cancel(),button(busy?l('Signing in…','正在登录…'):l('Sign in and share','登录并共享'),null,busy,true)))
  }
  function editor(){
    const {action,item}=edit
    return h('form',{className:'hv-space-review',autoComplete:'off',onSubmit:e=>{
      e.preventDefault()
      const fields=new FormData(e.currentTarget)
      if(!busy)void review(action,item,{name:fields.get('name'),site:fields.get('site'),botIds:fields.getAll('bot')})
    }},
    h('h3',null,label(action)),
    item?h('p',null,item.name,' · ',item.origin):h('div',null,
      field('name',l('Login name','登录项名称'),'',100),
      field('site',l('HTTPS website','HTTPS 网站'),'',2048,'url')),
    h('p',null,l('Only selected bots can use this session. Leave all unchecked for no access.',
      '仅勾选的 Bot 可使用此会话。不勾选则不授权。')),
    agents.map(a=>h('label',{className:'hv-vault-agent',key:a.id},
      h('input',{type:'checkbox',name:'bot',value:a.id,disabled:busy,defaultChecked:item?.botIds.includes(a.id)||false}),
      h('span',null,h('bdi',null,a.name),h('small',null,a.id)))),
    controls(cancel(),button(l('Review','核对'),null,busy,true)))
  }
  function confirm(){
    const {action,item}=r
    return h('section',{className:'hv-space-review'},
      h('h3',null,label(action)),
      h('strong',null,item?.name||r.name),h('div',{dir:'ltr'},item?.origin||r.origin),
      item && h('p',null,l('Current access · ','当前授权 · '),names(item.botIds)),
      r.botIds && h('p',null,l('New access · ','变更后授权 · '),names(r.botIds)),
      action==='create' && h('p',null,l('Only the website origin is saved. Sign in separately.','仅保存网站来源地址，添加后另行登录。')),
      action==='remove' && h('p',null,l('This permanently deletes the shared login, its saved session and grants.',
        '将永久删除此共享登录项、已保存会话和授权。')),
      action==='revokeSession' && h('p',null,l('Clears the saved session and invalidates pending sign-ins. Bot grants remain. To end other sessions, visit the website.',
        '清除已保存会话并使进行中的登录失效。保留 Bot 授权。其他会话请在原网站退出。')),
      action==='signIn'?loginForm():controls(cancel(),button(l('Confirm','确认'),()=>apply({}),busy,true)))
  }
  function row(item){
    const action=name=>button(label(name),()=>name==='setAgents'?select({action:name,item}):review(name,item),busy)
    return h('div',{className:'hv-vault-item',key:item.id},
      h('strong',null,h('bdi',null,item.name)),
      h('span',null,item.hasSession?l('Session saved','会话已保存'):l('Signed out','未登录')),
      h('div',{dir:'ltr'},item.origin),
      h('div',{className:'hv-space-email'},names(item.botIds)),
      controls(v.signInAvailable && action('signIn'),action('setAgents'),action('revokeSession'),action('remove')))
  }
  return h('section',{className:'hv-vault'},
    h('h3',null,title(),' · ',h('bdi',null,organization)),
    h('div',{className:'hv-space-email'},organizationId),
    r?confirm():edit?editor():h('div',null,
      controls(button(l('Back to organization','返回组织'),back,busy),
        button(l('Refresh','刷新'),()=>perform('refreshVault',{ticket}),busy)),
      v.saved && h('p',{role:'status'},l('Changes verified','已核对变更')),
      !v.signInAvailable && h('p',null,l('Protected sign-in is unavailable on this server.','此服务未启用受保护登录。')),
      v.logins.length===0 && h('p',null,l('No shared logins yet','暂无共享登录项')),
      v.logins.map(row),
      v.signInAvailable && controls(button(label('create'),()=>select({action:'create'}),busy,true))))
}
