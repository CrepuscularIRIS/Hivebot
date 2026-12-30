import {createElement as h,useEffect,useRef,useState} from 'react'
import {language} from './i18n.js'
import {SlidersIcon,MicIcon} from './icons.js'
import {Dialog} from './ui/dialog.js'
import {SelectMenu} from './ui/controls.js'
import {openCapture,preparationStep,transcribeWave} from './speech.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const title=()=>l('Voice input','语音输入')
export const microphoneLost=()=>l('Microphone disconnected. Check the input device and try again.',
  '麦克风已断开，请检查输入设备后重试。')
export const dictationBackground=()=>l('Dictation canceled. Return to this window and try again.',
  '已取消听写，回到此窗口后请重试。')
export const inputChanged=()=>l('Voice input changed or could not be verified. Recheck settings before recording again.',
  '语音输入已更改或暂时无法核对。请先检查设置，再重新录音。')
const localId='sensevoice-local'
const local=c=>c?.providers?.find(p=>p.id===localId && p.location==='host-local')
const selected=c=>c?.selection?.providerId===localId && c.selection.mode!=='auto' && !!local(c)
const sameLocalInput=(current,original)=>selected(current)&&current.selection.language===original.selection.language&&preparationStep(current).state==='usable'
const langs={auto:['Automatic','自动识别'],zh:['Mandarin','普通话'],yue:['Cantonese','粤语'],en:['English','英语'],ja:['Japanese','日语'],ko:['Korean','韩语']}
const btn=(text,click,disabled=false,main=false)=>h('button',{type:'button',className:'bt-soft bt-soft-sm',
  disabled,onClick:click,'data-primary':main||undefined},text)

async function read(speech){
  const reply=await speech.catalog()
  if(!reply?.ok || !Array.isArray(reply.value?.providers))throw Error()
  return reply.value
}

export function VoiceInput({actions}){
  const [open,show]=useState(false)
  return h('div',{className:'hv-input-settings'},
    h('button',{type:'button',className:'bt-soft bt-soft-sm',title:title(),'aria-label':title(),
      onClick:()=>show(true)},h(SlidersIcon)),
    open&&h(Setup,{actions,close:()=>show(false)}))
}

function Setup({actions,close}){
  const speech=actions.speech?.()
  const [catalog,set]=useState()
  const [error,warn]=useState('')
  const [busy,lock]=useState(false)
  const [rev,reload]=useState(0)
  const [hint,choose]=useState(null)
  const [source,pick]=useState('')
  const live=useRef(false)
  const refresh=()=>reload(v=>v+1)
  const provider=local(catalog)
  const phase=provider?.preparation?.phase
  const active=selected(catalog)
  const step=active&&phase?preparationStep(catalog):null
  const lang=hint??(active?catalog.selection.language:'auto')
  const languages=(provider?.languages??[]).filter(code=>Object.hasOwn(langs,code))
  const sources=(provider?.downloadSources??[]).filter(s=>['https://huggingface.co','https://hf-mirror.com'].includes(s))
  const downloading=step?.state==='waiting'
  useEffect(()=>{
    live.current=true
    return ()=>{live.current=false}
  },[])
  useEffect(()=>{
    if(!speech || busy)return
    let gone=false,timer
    async function poll(){
      try{
        const value=await read(speech)
        if(gone)return
        set(value)
        if(selected(value)&&preparationStep(value).state==='waiting') timer=setTimeout(poll,650)
      }catch{if(!gone)set(null)}
    }
    void poll()
    return ()=>{gone=true;clearTimeout(timer)}
  },[speech,rev,busy])

  async function change(op){
    if(busy)return
    lock(true)
    warn('')
    try{
      const current=await read(speech)
      if(!live.current)return
      if(!local(current)||current.selection?.providerId!==catalog.selection?.providerId||
        current.selection?.language!==catalog.selection?.language)throw Error()
      const answer=op==='configure'?await speech.configure({providerId:localId,language:lang})
        :op==='cancel'?await speech.cancelPreparation(localId)
        :await speech.prepare(localId,source?{downloadSource:source}:undefined)
      if(!answer?.ok)throw Error()
      if(live.current)choose(null)
    }catch{
      if(live.current)warn(l('Check the current settings and try again.','请核对当前设置后重试。'))
    }finally{if(live.current){lock(false);refresh()}}
  }

  return h(Dialog,{title:title(),variant:'modal',portal:true,focusTrap:true,width:'min(460px,94vw)',onClose:close},
    h('section',{className:'hv-input-body','data-speech-phase':phase},
      !speech||catalog!==undefined&&!provider?h('p',null,l('Local voice input is unavailable. Check Voice Input in Engine plugins.',
        '本机语音不可用，请检查引擎插件中的语音输入。')):
      !catalog?h('p',null,l('Checking voice input…','正在检查语音输入…')):
      h('div',null,
        h('strong',null,provider.name),
        active&&h('p',null,l('Speech is recognized on this PC. Voice chats send the transcript to the chat model.',
          '语音在这台电脑上识别。语音通话会把转写文字发给聊天模型。')),
        !active&&h('p',null,l('A different recognizer is selected. Switching affects future calls and dictation for this team.',
          '当前使用其他识别服务。切换后，本团队后续通话和听写将使用本机识别。')),
        h('div',{className:'hv-paper-actions'},
          h(SelectMenu,{value:lang,onChange:choose,disabled:busy||downloading,'aria-label':l('Spoken language','口语语言'),
            options:languages.map(value=>({value,label:l(...langs[value])}))}),
          (!active||lang!==catalog.selection.language)&&btn(l('Apply to team','应用到本团队'),()=>change('configure'),busy||downloading||!languages.includes(lang),true)),
        active&&lang===catalog.selection.language&&step?.state==='usable'&&h(Trial,{key:catalog.selection.language,speech,catalog}),
        active&&downloading&&h('div',null,
          h('p',{role:'status'},phase==='downloading'?l('Downloading a voice file','正在下载语音文件')+
            (Number.isFinite(step.pct)?' · '+step.pct+'%':''):l('Checking and loading…','正在校验并加载…')),
          h('progress',{value:step.pct,max:100}),
          h('p',null,l('Closing this panel leaves preparation running.','关闭此面板后仍会继续准备。')),
          btn(l('Cancel preparation','取消准备'),()=>change('cancel'),busy)),
        active&&lang===catalog.selection.language&&step?.state==='done'&&h('div',null,
          h('p',null,l('The first setup downloads about 241 MB for this team. Allow 1 GB of free space. No microphone access.',
            '首次准备将为本团队下载约 241 MB 文件，请预留 1 GB 空间。准备时不开麦。')),
          phase==='failed'&&h('p',{role:'alert'},provider.preparation?.download?.reason==='storage'?
            l('Check disk space and folder permissions.','请检查磁盘空间和目录权限。'):
            l('Preparation failed. Check the network and retry or change source.','准备失败。请检查网络，重试或更换下载源。')),
          h('div',{className:'hv-paper-actions'},sources.length>1&&h(SelectMenu,{value:source,onChange:pick,disabled:busy,
            'aria-label':l('Model source','模型下载源'),options:[{value:'',label:l('Automatic source','自动选源')},
              ...sources.map(value=>({value,label:new URL(value).hostname}))]}),
            btn(l('Prepare local speech','准备本机语音'),()=>change('prepare'),busy,true)))),
      error&&h('p',{role:'alert'},error),
      h('div',{className:'hv-paper-actions'},
        !speech||catalog!==undefined&&!provider?btn(l('Engine plugins','引擎插件'),()=>{close();actions.openSettings('plugins','dsh')}):null,
        catalog===null&&btn(l('Refresh','刷新'),refresh),
        btn(l('Close','关闭'),close))))
}

function Trial({speech,catalog}){
  const [stage,show]=useState('idle')
  const [text,result]=useState('')
  const session=useRef(null)
  const stop=()=>{
    const job=session.current
    session.current=null
    if(!job)return
    clearTimeout(job.timer)
    job.controller.abort()
    job.audio?.cancel()
  }
  useEffect(()=>{
    const hide=()=>{if(document.hidden){stop();show('idle');result('')}}
    document.addEventListener('visibilitychange',hide)
    return ()=>{document.removeEventListener('visibilitychange',hide);stop()}
  },[])
  async function finish(job){
    if(!job||job!==session.current||job.ending)return
    job.ending=true
    clearTimeout(job.timer)
    show('working')
    const signal=job.controller.signal
    try{
      const wav=await job.audio.finish(10)
      if(signal.aborted)return
      if(!wav)throw Error()
      const current=await read(speech)
      if(!sameLocalInput(current,catalog))throw Error()
      if(signal.aborted)return
      const heard=await transcribeWave(speech,current,wav,signal,{allowDeepseekAsr:false})
      if(!signal.aborted)result(heard||l('No words recognized. Try a short sentence.','没有识别到文字，请再说一句。'))
    }catch{if(!signal.aborted)result(l('Could not transcribe. Reopen settings and retry.','转写失败，请重新打开设置后重试。'))}
    finally{if(!signal.aborted){stop();show('idle')}}
  }
  async function start(){
    if(session.current||document.hidden)return
    const job={controller:new AbortController()}
    session.current=job
    show('opening')
    result('')
    try{
      const current=await read(speech).catch(()=>null)
      if(job!==session.current)return
      if(!sameLocalInput(current,catalog)){
        stop()
        show('idle')
        result(l('Voice settings changed. Reopen this panel to check them.','语音设置已更改，请重新打开面板核对。'))
        return
      }
      const audio=await openCapture(()=>{
        if(job!==session.current)return
        stop()
        show('idle')
        result(microphoneLost())
      })
      if(job!==session.current){audio.cancel();return}
      job.audio=audio
      show('recording')
      job.timer=setTimeout(()=>finish(job),9500)
    }catch(error){
      if(job!==session.current)return
      stop()
      show('idle')
      result(error?.kind==='disconnected'?microphoneLost():
        l('Microphone unavailable. Check app and system permissions.','麦克风不可用，请检查应用和系统权限。'))
    }
  }
  return h('div',{className:'hv-input-trial','data-trial':stage},
    h('strong',null,h(MicIcon),' ',l('Ready on this PC','本机已就绪')),
    h('p',null,l('Try up to 10 seconds. The transcript stays here until you close. Nothing is sent to chat.',
      '最多试说 10 秒。关闭后清空文字，不发到聊天。')),
    stage==='idle'?btn(l('Test microphone','本机试说'),start,false,true):
      stage==='recording'?btn(l('Stop and transcribe','停止并转写'),()=>finish(session.current)):
      h('span',null,stage==='opening'?l('Opening microphone…','正在打开麦克风…'):l('Transcribing…','正在转写…')),
    text&&h('p',{role:'status'},text))
}
