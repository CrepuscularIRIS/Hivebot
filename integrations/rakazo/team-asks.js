import {createElement as h, useEffect, useRef, useState} from 'react'
import {language} from './i18n.js'
import {QuestionView} from './questions.js'
import {SettingRow} from './ui/controls.js'
import {Dialog} from './ui/dialog.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const title=()=>l('Team questions','团队待答')
const send=req=>globalThis.dsBotApp.teamQuestions(req).catch(()=>({error:'network'}))
const button=(label,onClick,disabled=false,primary=false)=>h('button',{
  type:onClick?'button':'submit',className:primary?'bt-send':'bt-soft bt-soft-sm',disabled,onClick,
},label)

function problem(code){
  return ({
    server:l('Enter a trusted HTTPS server address without a path.','请填写可信的 HTTPS 服务地址，不含路径。'),
    link:l('Use a conversation link from this server with its space ID.','请粘贴当前服务的会话链接，需包含空间编号。'),
    auth:l('Sign-in failed or expired. Check the address and sign in again.','登录失败或已过期，请核对服务地址后重新登录。'),
    unavailable:l('Conversation unavailable. Check the account, space and link.','会话不可用，请核对账号、空间和链接。'),
    stale:l('That question changed. Refresh before answering.','问题已更新，请刷新后重新回答。'),
    invalid:l('Could not verify this request. Check the current questions.','无法核对此请求，请查看最新问题。'),
    revoke:l('Signed out locally. Server sign-out was not confirmed.','本机已退出，未能确认服务器会话已注销。'),
    uncertain:l('Answer not confirmed. Refresh before sending anything else.','未确认答复结果，请先刷新核对。'),
  })[code] || l('Could not connect. Check the server and try again.','无法连接，请检查服务后重试。')
}

function TeamDialog({onExit}){
  const active=useRef(null)
  const mounted=useRef(true)
  const lock=useRef(false)
  const revision=useRef(0)
  const [origin,setOrigin]=useState('')
  const [email,setEmail]=useState('')
  const [account,setAccount]=useState('')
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
    if(!silent)setBusy(true)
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
      setData(null)
      if(result.closed && op!=='login')setEmail('')
      if(result.closed || result.error==='closed')reset()
      setError(op==='answer' && result.error==='network'?'uncertain':result.error)
      return
    }
    setError('')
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
    }else{
      setData(result)
      setOpened(true)
    }
  }
  useEffect(()=>{
    if(!opened || error)return
    const refresh=()=>{if(document.visibilityState==='visible')void perform('refresh',{},true)}
    const timer=setInterval(refresh,15000)
    window.addEventListener('focus',refresh)
    return ()=>{clearInterval(timer);window.removeEventListener('focus',refresh)}
  },[opened,error])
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
    void perform('open',{link})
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
      : input(l('Conversation link','会话链接'),link,value=>{
          revision.current++
          setData(null);setOpened(false);setLink(value);setError('')
        },{ref:field,placeholder:origin+'/app/c/…?space=…'}),
    h('div',{className:'hv-team-controls'},
      ready && button(account?l('Sign out','退出登录'):l('Change server','更换服务'),()=>perform('close'),busy),
      opened && button(l('Refresh','刷新'),()=>perform('refresh'),busy),
      button(busy?l('Checking…','核对中…'):!ready?l('Continue','继续'):account?l('Open questions','查看问题'):l('Sign in','登录'),
        null,busy,true)))
  return h(Dialog,{variant:'modal',portal:true,title:title(),label:title(),onClose:onExit,
    className:'hv-team-dialog',width:'min(530px,94vw)',focusTrap:true,initialFocusRef:field},
    h('div',{className:'hv-team-body'},
      ready && h('div',{className:'hv-team-origin',dir:'ltr'},origin,account && h('div',null,account)),
      h('p',null,!ready?l('Verify the server address independently. HTTP is available only for local testing.',
        '请独立核对服务地址。仅本机回环地址可用 HTTP。'):
        account?l('Only the member who linked the conversation can answer. Closing signs you out.',
          '仅绑定该会话的成员可回答。关闭窗口会退出登录。'):
          l('Check the server above before entering your own Rakazo credentials. Closing signs you out.',
            '请先核对上方地址，再输入自己的 Rakazo 账号和密码。关闭窗口会退出登录。')),
      form,
      error && h('p',{role:'alert'},problem(error)),
      data && h('section',{'aria-label':data.title},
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
    hint:l('Answer questions from a linked Rakazo team conversation.','回答已关联的 Rakazo 团队会话中的问题。')},
    button(l('Open team questions','打开团队待答'),()=>setOpen(true),readOnly),
    open && h(TeamDialog,{onExit:()=>setOpen(false)}))
}
