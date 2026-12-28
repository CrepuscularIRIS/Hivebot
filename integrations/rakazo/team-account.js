import {createElement as h,useState} from 'react'
import {language} from './i18n.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const date=value=>new Date(value).toLocaleString(language())
const controls=(...children)=>h('div',{className:'hv-team-controls'},...children)
export function profileError(code){
  return ({
    profileRead:l('Could not read the account. Check the server and refresh.','无法读取账号，请核对服务后刷新。'),
    profileInput:l('Check the fields and enter a different value.','请核对字段并输入不同的新值。'),
    profileChanged:l('Account or session changed. Reopen and check the details.','账号或会话已变化，请重新打开核对。'),
    profileUnknown:l('Result uncertain. Check the server before trying again.','未能确认操作结果。再次尝试前请在服务端核实。'),
    profileRejected:l('The server declined the change. Check your password and account permissions.','服务拒绝了该操作，请核对当前密码及账号权限。'),
    profileArchive:l('Could not verify or save the ZIP. Use a writable folder and a new .zip name.','无法核实或保存压缩包，请在可写目录选择新的 .zip 文件名。'),
    profileExists:l('File already exists. Choose a different name.','文件已存在，请换一个名称。'),
  })[code]
}
export function ServerAccount({data,perform,busy,button,openSharing,openReferral,openFeedback}){
  const [error,warn]=useState('')
  const a=data?.profile
  const run=(mode,extra={})=>perform('profile',{mode,ticket:data?.ticket,...extra})
  const open=page=>run('open',{page})
  const review=(action,extra={})=>run('review',{action,...extra})
  const refresh=()=>button(l('Refresh','刷新'),()=>open(a?.page),busy)
  if(!a)return busy?null:controls(refresh())
  const {page,notice,review:r}=a
  const back=()=>button(l('Account overview','账号概览'),()=>open('summary'),busy)
  const field=(label,name,type='text',value,options={})=>h('label',{className:'hv-vault-field'},label,
    h('input',{name,type,className:'bt-input',defaultValue:value,disabled:busy,autoComplete:'off',
      maxLength:type==='password'?4096:80,required:true,spellCheck:false,...options}))
  const labels={
    rename:l('Change display name','修改显示名称'),change:l('Change password','修改密码'),
    erase:l('Delete server account','删除服务端账号'),save:l('Export account data','导出账号数据'),
    revoke:l('Sign out other sessions','退出其他会话'),renameKey:l('Rename passkey','重命名通行密钥'),
    removeKey:l('Remove passkey','移除通行密钥'),
  }
  const notices={
    rename:l('Display name updated','显示名称已更新'),change:l('Password changed. Sign in again on other devices.','密码已更改，其他设备需重新登录。'),
    revoke:l('Other sessions signed out','其他会话已退出'),save:l('Account ZIP saved','账号压缩包已保存'),
    canceled:l('Export canceled','已取消导出'),renameKey:l('Passkey renamed','已重命名通行密钥'),
    removeKey:l('Passkey removed','已移除通行密钥'),
  }
  const rename=(action,original,token)=>h('form',{className:'hv-space-review',onSubmit:e=>{
    e.preventDefault()
    const name=new FormData(e.currentTarget).get('name').trim()
    if(!name||name===original)return warn(profileError('profileInput'))
    void review(action,{name,token})
  }},field(token?l('Passkey name','通行密钥名称'):l('Display name','显示名称'),'name','text',original),
  controls(button(labels[action],null,busy)))
  function confirm(e){
    e.preventDefault()
    if(busy)return
    const fields=new FormData(e.currentTarget)
    for(const input of e.currentTarget.querySelectorAll('input[type=password]'))input.value=''
    const password=fields.get('current')
    const next=fields.get('next')
    if(r.action==='change' && (!next||next!==fields.get('again')||next===password))
      return warn(l('Choose a different password and enter it twice.','请选择新密码，并确保两次输入一致。'))
    if(r.action==='erase' && fields.get('email')!==a.email)return warn(l('Type the account email exactly.','请输入上方完整邮箱。'))
    void run('apply',{password,next,email:fields.get('email'),ack:fields.has('ack')})
  }
  function confirmation(action){
    return h('form',{className:'hv-space-review',onSubmit:confirm,autoComplete:'off'},
      h('h3',null,labels[action]),
      r.created && h('p',null,r.keyName||l('Passkey','通行密钥'),' · ',date(r.created)),
      r.name && h('strong',null,r.name),
      h('p',null,({
        change:l('Other sessions will be signed out.','其他会话将退出登录。'),
        erase:l('Permanently delete this account and its server data. Export first. This cannot be undone.','将永久删除此账号及服务端数据，无法撤销。请先导出。'),
        revoke:l('Keep only this login. Other devices must sign in again.','仅保留本次登录，其他设备需重新登录。'),
        removeKey:l('You will no longer be able to sign in with this passkey.','此通行密钥将无法再用于登录。'),
        save:l('The unencrypted ZIP can include chats, artifacts and workspace files across spaces. Save it privately. Existing files are never overwritten.','未加密的 ZIP 可能含多个空间的对话、交付物和工作区文件。请保存至私人目录。不会覆盖已有文件。'),
      })[action]),
      action==='erase' && field(l('Type account email','输入账号邮箱'),'email','email',undefined,{maxLength:320}),
      ['change','erase','removeKey','save'].includes(action) && field(l('Current password','当前密码'),'current','password'),
      action==='change' && field(l('New password','新密码'),'next','password',undefined,{minLength:8,maxLength:128,autoComplete:'new-password'}),
      action==='change' && field(l('Repeat password','再次输入密码'),'again','password',undefined,{maxLength:128,autoComplete:'new-password'}),
      action==='erase' && h('label',null,h('input',{type:'checkbox',name:'ack',required:true,disabled:busy,style:{width:'auto'}}),
        l('I understand this is permanent','我理解此操作不可撤销')),
      error && h('p',{role:'alert'},error),
      controls(button(l('Cancel','取消'),()=>open('summary'),busy),
        button(action==='save'?l('Choose file','选择文件'):action==='erase'?l('Permanently delete','永久删除'):l('Confirm','确认'),null,busy,true)))
  }
  if(r)return h('div',{className:'hv-account-panel'},confirmation(r.action))
  return h('section',{className:'hv-account-panel'},
    notice && h('p',{role:'status'},notices[notice]),
    error && h('p',{role:'alert'},error),
    page==='summary' && h('div',null,
      h('h3',null,a.name),h('p',null,a.verified?l('Email verified','邮箱已验证'):l('Email not verified','邮箱未验证')),
      rename('rename',a.name),
      controls(button(l('Sessions','登录会话'),()=>open('sessions'),busy),
        button(l('Passkeys','通行密钥'),()=>open('keys'),busy),refresh()),
      controls(button(l('AI data sharing','AI 数据共享'),openSharing,busy),button(l('Referrals','推荐链接'),openReferral,busy),
        button(l('Send feedback','发送反馈'),openFeedback,busy)),
      controls(a.passwordChange && button(labels.change,()=>review('change'),busy),
        a.hasPassword && button(labels.save,()=>review('save'),busy)),
      h('hr'),controls(button(labels.erase,()=>open('delete'),busy))),
    page==='delete' && h('div',null,h('h3',null,labels.erase),
      h('p',null,a.storeCancel?l('Cancel your store subscription first.','请先取消商店订阅。'):
        !a.hasPassword?l('Use the server website to verify your identity.','请到服务网站核验身份。'):
        l('Local bots will stay on this device. Server account data will be lost.','本地 Bot 保留在此设备上。服务端账号数据将丢失。')),
      !a.storeCancel && a.hasPassword && controls(button(l('Review deletion','核对删除范围'),()=>review('erase'),busy))),
    page==='sessions' && h('div',null,h('h3',null,l('Sessions','登录会话'),' · ',a.sessions.length),
      a.sessions.map((s,i)=>h('div',{className:'hv-space-review',key:i},
        h('strong',null,s.current?l('This session','本次登录'):l('Other session','其他会话')),
        h('p',null,date(s.created),' → ',date(s.expires)))),
      a.sessions.length>1 && controls(button(labels.revoke,()=>review('revoke'),busy))),
    page==='keys' && h('div',null,h('h3',null,l('Passkeys','通行密钥')),
      !a.items?h('p',null,l('Passkeys unavailable on this server.','此服务未启用通行密钥。')):
        !a.items.length?h('p',null,l('No passkeys registered.','尚未注册通行密钥。')):
          a.items.map(k=>h('div',{key:k.token},h('p',null,date(k.created)),rename('renameKey',k.name,k.token),
            a.hasPassword && controls(button(labels.removeKey,()=>review('removeKey',{token:k.token}),busy))))),
    page!=='summary' && controls(back(),refresh()))
}
