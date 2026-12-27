import {createElement as h, useEffect, useRef, useState} from 'react'
import {language} from './i18n.js'
import {QuestionView} from './questions.js'
import {SettingRow,SelectMenu} from './ui/controls.js'
import {Organizations,orgError} from './team-organization.js'
import {ServerTemplates,templateError} from './team-templates.js'
import {Members} from './team-members.js'
import {Dialog} from './ui/dialog.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const title=()=>l('Team questions','团队待答')
const send=req=>globalThis.dsBotApp.teamQuestions(req).catch(()=>({error:'network'}))
const button=(label,onClick,disabled=false,primary=false)=>h('button',{
  type:onClick?'button':'submit',className:primary?'bt-send':'bt-soft bt-soft-sm',disabled,onClick,
},label)

function problem(code){
  return templateError(code) || orgError(code) || ({
    inviteLink:l('Paste an exact invitation link from this server.','请粘贴当前服务的完整空间邀请链接。'),
    inviteGone:l('Link invalid, expired or already used. Ask the owner for a new link.','链接无效、已过期或已被使用，请向所有者索取新链接。'),
    spaceAccess:l('Space unavailable or permission denied. Check membership and email verification.','空间不可用或权限不足，请核对成员身份和邮箱验证状态。'),
    spaceChanged:l('Membership or invitation changed. Review again.','成员或邀请已变更，请重新核对。'),
    spaceUnknown:l('Change not confirmed. Reload and check before retrying.','变更结果未确认。请先重新加载并核对，再决定是否重试。'),
    spaceRead:l('Cannot verify the space. Reload or check the server.','暂时无法核对空间，请重新加载或检查服务。'),
    inviteLimit:l('This space already has 20 unused links.','此空间已有 20 个未使用链接。'),
    server:l('Enter a trusted HTTPS server address without a path.','请填写可信的 HTTPS 服务地址，不含路径。'),
    link:l('Use a link from this server with its space ID.','请粘贴当前服务的链接，需包含空间编号。'),
    auth:l('Sign-in failed or expired. Check the address and sign in again.','登录失败或已过期，请核对服务地址后重新登录。'),
    unavailable:l('Conversation unavailable. Check the account, space and link.','会话不可用，请核对账号、空间和链接。'),
    stale:l('That question changed. Refresh before answering.','问题已更新，请刷新后重新回答。'),
    invalid:l('Could not verify this request. Check the current questions.','无法核对此请求，请查看最新问题。'),
    revoke:l('Signed out locally. Server sign-out was not confirmed.','本机已退出，未能确认服务器会话已注销。'),
    uncertain:l('Answer not confirmed. Refresh before sending anything else.','未确认答复结果，请先刷新核对。'),
  })[code] || l('Could not connect. Check the server and try again.','无法连接，请检查服务后重试。')
}

const kindLabel=kind=>({
  ask:l('Question','提问'),choice:l('Choice','选择'),mcp_approval:l('Tool approval','工具审批'),
  app_connect:l('App connection','连接应用'),tool_question:l('Tool question','工具提问'),
})[kind]

function Board({data,perform,busy,link}){
  const {items,bots,botId,status,pendingCount,page}=data
  const filter=(next,bot)=>perform('dashboard',{link,status:next,botId:bot})
  const selected=items.find(item=>item.token===page?.token)
  if(selected)return h('section',{className:'hv-board'},
    h('div',{className:'hv-team-controls'},
      button(l('Back to list','返回列表'),()=>filter(status,botId),busy),
      page.more && button(l('Load older','更早消息'),()=>perform('replies',{token:selected.token,older:true}),busy)),
    h('h3',{dir:'auto'},selected.title || kindLabel(selected.kind)),
    h('p',null,selected.bot,' · ',l('Reply chain','回复链')),
    !page.messages.length && h('p',{role:'status'},l('No messages available','没有可见消息')),
    page.messages.map(m=>h('div',{className:'hv-board-msg',key:m.seq},
      h('small',null,m.role,' · #',m.seq),
      h('div',{dir:'auto'},m.text || l('Open the original card in Rakazo','请在 Rakazo 查看原卡片')))))
  return h('section',{className:'hv-board'},
    h('div',{className:'hv-team-controls'},
      h('button',{className:'bt-soft bt-soft-sm',type:'button',disabled:busy,'aria-pressed':status==='pending',
        onClick:()=>filter('pending')},l('Pending','待处理'),' · ',pendingCount),
      h('button',{className:'bt-soft bt-soft-sm',type:'button',disabled:busy,'aria-pressed':status==='resolved',
        onClick:()=>filter('resolved')},l('Resolved','已处理')),
      h(SelectMenu,{className:'hv-board-filter',variant:'compact',disabled:busy,value:botId||'',
        'aria-label':l('Filter by Bot','按 Bot 筛选'),onChange:value=>filter(status,value||undefined),
        options:[{value:'',label:l('All Bots','全部 Bot')},...bots.map(b=>({value:b.id,label:b.name}))]})),
    !items.length && h('p',{role:'status'},l('No matching cards','没有符合条件的卡片')),
    items.map(item=>h('button',{type:'button',key:item.token,className:'hv-board-item',disabled:busy,
        onClick:()=>perform('replies',{token:item.token})},
      h('small',{dir:'auto'},[item.bot,item.group,kindLabel(item.kind)].filter(Boolean).join(' · ')),
      h('span',{dir:'auto'},item.title || l('Review protected request in Rakazo','请在 Rakazo 查看受保护请求')),
      h('small',null,l('Reply chain','回复链'),' →'))))
}

function TeamDialog({onExit}){
  const active=useRef(null)
  const mounted=useRef(true)
  const lock=useRef(false)
  const revision=useRef(0)
  const [origin,setOrigin]=useState('')
  const [email,setEmail]=useState('')
  const [account,setAccount]=useState('')
  const [members,setMembers]=useState(false)
  const libraryMode=members==='templates'
  const orgMode=members==='org'
  const [board,setBoard]=useState(false)
  const [link,setLink]=useState('')
  const [data,setData]=useState(null)
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const [ready,setReady]=useState(false)
  const [opened,setOpened]=useState(false)
  const field=useRef(null)
  useEffect(()=>{
    mounted.current=true
    return ()=>{
      mounted.current=false
      if(active.current)void send({op:'close',id:active.current})
      active.current=null
    }
  },[])
  useEffect(()=>{field.current?.focus()},[ready,account])
  function reset(){
    active.current=null
    setMembers(false)
    setBoard(false)
    setReady(false)
    setOpened(false)
    setAccount('')
    setLink('')
    setData(null)
  }
  async function perform(op,extra={},silent=false){
    if(lock.current){
      if(silent || lock.current.foreground)return
      await lock.current
      if(!mounted.current || !active.current || lock.current)return
    }
    const turn=revision.current
    if(!silent){
      setBusy(true)
      if(op==='orgLink')setData(prev=>prev && {...prev,link:undefined})
      if(op==='organizations' && extra.organizationId!==data?.org?.organizationId)setData(null)
      if(op==='spaces' && extra.spaceId!==data?.roster?.spaceId)setData(null)
    }
    const request=send({id:active.current,op,...extra})
    request.foreground=!silent
    lock.current=request
    const result=await request
    lock.current=false
    if(!mounted.current){
      if(result.id)void send({op:'close',id:result.id})
      return
    }
    setBusy(false)
    if(silent && revision.current!==turn && !result.closed)return
    if(result.error){
      if(op==='templates' && !result.closed){
        setData(null)
        setError(['invalid','network','stale'].includes(result.error)?(extra.mode==='apply'?'tplUnknown':'tplRead'):result.error)
        return
      }
      if(result.keepDraft){setError(result.error);return}
      setData(null)
      if(result.closed && op!=='login')setEmail('')
      if(result.closed || result.error==='closed')reset()
      if(['openAudit','moreAudit','filterAudit','exportAudit','openVault','refreshVault','reviewVault','applyVault','organizations','joinOrg','reviewOrg','applyOrg','orgLink','previewOrg'].includes(op) &&
          ['invalid','network','stale'].includes(result.error)){
        if(op==='exportAudit'){setError('auditUnknown');return}
        if(op==='applyOrg' && data?.review?.action==='deleteOrganization'){
          setError('deleteUnknown')
          return
        }
        setError(op==='applyVault'?'vaultUnknown':['joinOrg','applyOrg'].includes(op)?'orgUnknown':'orgRead')
        return
      }
      if(['spaces','previewInvite','joinSpace','manageSpace'].includes(op) &&
          ['invalid','network','stale'].includes(result.error)){
        setError(['joinSpace','manageSpace'].includes(op)?'spaceUnknown':'spaceRead')
        return
      }
      setError(op==='answer' && result.error==='network'?'uncertain':result.error)
      return
    }
    if(!silent || !orgMode || data?.ticket!==result.ticket)setError('')
    if(op==='prepare'){
      active.current=result.id
      setOrigin(result.origin)
      setReady(true)
    }else if(op==='login'){
      setAccount(result.email)
    }else if(op==='close'){
      reset()
      setEmail('')
      if(!result.revoked)setError('revoke')
    }else if(op==='exitSpaces'){
      setData(null)
      setMembers(false)
      setOpened(false)
    }else if(['openAudit','moreAudit','filterAudit','exportAudit','openVault','refreshVault','reviewVault','applyVault','organizations','joinOrg','reviewOrg','applyOrg','orgLink','previewOrg'].includes(op)){
      setData(prev=>silent && prev?.ticket===result.ticket ? {...prev,...result,notice:prev.notice} :
        {...result,pane:extra.pane})
      setOpened(true)
    }else if(silent && op==='spaces'){
      setData(prev=>prev?.ticket===result.ticket ? {...result,created:prev.created} : result)
    }else{
      if(op==='replies'){
        setData(prev=>{
          if(!prev?.items?.some(item=>item.token===extra.token))return prev
          const rest=extra.older && prev.page?.token===extra.token ? prev.page.messages : []
          return {...prev,page:{token:extra.token,more:result.more,messages:[...result.messages,...rest]}}
        })
      }else setData(result)
      setOpened(true)
    }
  }
  useEffect(()=>{
    if(!opened || error && !orgMode)return
    if(data?.audit){
      const check=()=>void perform('openAudit',{ticket:data.ticket,poll:true},true)
      window.addEventListener('focus',check)
      return ()=>window.removeEventListener('focus',check)
    }
    if(members && !(orgMode ? data?.org || data?.vault : data?.roster))return
    if(board && !members){
      const update=()=>void perform('dashboard',{link,status:data?.status,botId:data?.botId},true)
      window.addEventListener('focus',update)
      return ()=>window.removeEventListener('focus',update)
    }
    const refresh=()=>{
      if(document.visibilityState!=='visible')return
      if(data?.vault)void perform('refreshVault',{ticket:data.ticket,poll:true},true)
      else if(orgMode)void perform('organizations',{organizationId:data.org.organizationId},true)
      else if(members)void perform('spaces',{spaceId:data.roster.spaceId,rules:!!data.rules,poll:true},true)
      else void perform('refresh',{},true)
    }
    const timer=setInterval(refresh,15000)
    window.addEventListener('focus',refresh)
    return ()=>{clearInterval(timer);window.removeEventListener('focus',refresh)}
  },[opened,error,board,link,data?.status,data?.botId,members,data?.vault||data?.audit?data.ticket:null,data?.org?.organizationId,data?.roster?.spaceId,!!data?.rules])
  function submit(e){
    e.preventDefault()
    if(!ready)return void perform('prepare',{origin})
    if(!account){
      const password=e.currentTarget.elements.secret
      const value=password.value
      password.value=''
      return void perform('login',{email,password:value})
    }
    setOpened(false)
    setData(null)
    void perform(board?'dashboard':'open',{link})
  }
  function input(label,value,change,options){
    return h('label',null,label,h('input',{
      className:'bt-input',value,onChange:change?e=>change(e.target.value):undefined,
      required:true,disabled:busy,autoComplete:'off',spellCheck:false,...options,
    }))
  }
  const form=h('form',{onSubmit:submit,autoComplete:'off'},
    !ready ? input(l('Rakazo server','Rakazo 服务地址'),origin,setOrigin,{ref:field,placeholder:'https://team.example.org'})
      : !account ? [
        h('div',{key:'email'},input(l('Email','邮箱'),email,setEmail,{ref:field,type:'email'})),
        h('div',{key:'pass'},input(l('Password','密码'),undefined,null,{name:'secret',type:'password'}))]
      : input(board?l('Dashboard link','工作台链接'):l('Conversation link','会话链接'),link,value=>{
          revision.current++
          setData(null);setOpened(false);setLink(value);setError('')
        },{ref:field,placeholder:origin+(board?'/app/dashboard?space=…':'/app/c/…?space=…')}),
    h('div',{className:'hv-team-controls'},
      ready && button(account?l('Sign out','退出登录'):l('Change server','更换服务'),()=>perform('close'),busy),
      account && button(l('Server templates','服务端模板'),()=>{
        revision.current++
        setOpened(false);setData(null);setError('');setLink('');setMembers('templates')
        void perform('templates',{mode:'open'})
      },busy),
      account && button(l('Organizations','组织管理'),()=>{
        revision.current++
        setOpened(false);setData(null);setError('');setLink('');setMembers('org')
        void perform('organizations')
      },busy),
      account && button(l('Spaces & members','空间成员'),()=>{
        revision.current++
        setOpened(false);setData(null);setError('');setLink('');setMembers(true)
        void perform('spaces')
      },busy),
      account && button(board?l('Conversation','会话'):l('Dashboard','工作台'),()=>{
        revision.current++
        setOpened(false);setData(null);setError('');setLink('');setBoard(!board)
      },busy),
      opened && !board && button(l('Refresh','刷新'),()=>perform('refresh'),busy),
      button(busy?l('Checking…','核对中…'):!ready?l('Continue','继续'):board?l('Open dashboard','打开工作台'):account?l('Open questions','查看问题'):l('Sign in','登录'),
        null,busy,true)))
  const heading=libraryMode?l('Server templates','服务端模板'):orgMode?l('Organizations','组织管理'):members?l('Spaces & members','空间成员'):title()
  return h(Dialog,{variant:'modal',portal:true,title:heading,label:heading,onClose:onExit,
    className:'hv-team-dialog',width:'min(530px,94vw)',focusTrap:true,initialFocusRef:field},
    h('div',{className:'hv-team-body'},
      ready && h('div',{className:'hv-team-origin',dir:'ltr'},origin,account && h('div',null,account)),
      h('p',null,!ready?l('Verify the server address independently. HTTP is available only for local testing.',
        '请独立核对服务地址。仅本机回环地址可用 HTTP。'):
        libraryMode?l('Templates and bots here belong to this server. Local bots stay on this device.',
          '这里管理服务端的模板与 Bot。本机 Bot 不会上传。'):
        orgMode?l('Organization changes affect this service. Check your account and organization before confirming.',
          '组织变更在此服务生效。确认前请核对账号和组织。'):
        members?l('Shared on this server. Your local team folder stays private.','只管理此服务的共享空间。本机团队文件夹不会共享。'):
        board?l('Read only. Use a dashboard link from this server with its space ID. Handle approvals in Rakazo.',
          '只读查看。粘贴此服务带空间编号的工作台链接。审批请回到 Rakazo 处理。'):
        account?l('Only the member who linked the conversation can answer. Closing signs you out.',
          '仅绑定该会话的成员可回答。关闭窗口会退出登录。'):
          l('Check the server above before entering your own Rakazo credentials. Closing signs you out.',
            '请先核对上方地址，再输入自己的 Rakazo 账号和密码。关闭窗口会退出登录。')),
      members?h('div',{className:'hv-team-controls'},
        button(l('Sign out','退出登录'),()=>perform('close'),busy),
        button(l('Back to team','返回团队'),()=>perform('exitSpaces'),busy)):form,
      error && h('p',{role:'alert'},problem(error)),
      members && h(libraryMode?ServerTemplates:orgMode?Organizations:Members,{key:data?.ticket||'empty',data,perform,busy,button}),
      data?.items && h(Board,{data,perform,busy,link}),
      data?.cards && h('section',{'aria-label':data.title},
        h('h3',{dir:'auto'},data.title),
        !data.cards.length && h('p',{role:'status'},l('Nothing is waiting on you here.','当前没有待答问题。')),
        data.cards.map(card=>h('div',{key:card.token,className:'hv-team-card'},
          card.kind==='question'?h(QuestionView,{
            question:card,ownAnswer:true,allowOther:card.options.length>0,busy,
            onAnswer:answer=>perform('answer',{token:card.token,answer}),
          }):h('p',null,l('Review this protected request in Rakazo. Do not enter secrets here.',
            '请在 Rakazo 中查看受保护的请求。不要在此输入密钥。')),
          card.kind==='secret' && button(l('Decline secret request','拒绝凭据请求'),
            ()=>perform('answer',{token:card.token,dismiss:true}),busy))))))
}

export function TeamQuestionsSetting({readOnly}){
  const [open,setOpen]=useState(false)
  return h(SettingRow,{label:title(),settingId:'hive-team-asks',
    hint:l('Review questions, dashboard cards and space membership on Rakazo.','查看 Rakazo 团队待答、工作台卡片和空间成员。')},
    button(l('Open team questions','打开团队待答'),()=>setOpen(true),readOnly),
    open && h(TeamDialog,{onExit:()=>setOpen(false)}))
}
