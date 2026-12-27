import {createElement as h,Fragment,useEffect,useRef,useState} from 'react'
import {useOutput,outputTitle,outputSummary,disclosure,outputMessage} from './source-watch-ui.js'
import {language} from './i18n.js'
import {Segmented} from './motion.js'
import {Dialog} from './ui/dialog.js'

const l=(en,zh)=>language().startsWith('zh')?zh:en
const title=()=>l('Web watch','网页监听')
const stamp=time=>new Date(time).toLocaleString(language())
const message=key=>outputMessage(key)??({
  'web-input':l('Use a public HTTPS URL without keys, credentials, a custom port or fragment.','请使用公开 HTTPS 地址，不要包含密钥、凭据、自定义端口或片段。'),
  'web-policy':l('Secure connection settings required. Restore TLS verification and standard proxy settings.','请恢复 TLS 证书校验和标准代理设置。'),
  'web-json':l('Check the JSON format or clear the tracked fields.','请检查 JSON 格式，或清空跟踪字段。'),
  'web-stock':l('Stock unreadable three times. Check the product page and variant.','连续三次无法识别库存，请核对商品页和规格。'),
  'web-redirect':l('Enter the final HTTPS URL. Redirects are blocked.','请填写最终的 HTTPS 地址，不允许跳转。'),
  'web-status':l('The page returned an error. Check the public URL.','网页返回错误，请核对公开地址。'),
  'web-size':l('The response exceeds 1 MB. Choose a smaller endpoint.','响应超过 1 MB，请改用较小的数据源。'),
  'web-denied':l('Cannot access this address. Check the public host and redirect destination.','无法访问，请核对公开站点和跳转目标。'),
  'web-retry':l('Temporarily unavailable. Try later. Saved watches retry automatically.','暂时无法访问，请稍后重试。已保存的监听会自动重试。'),
  delivered:l('Delivered to chat','已投递到会话'),
  waiting:l('Watching for changes','正在监听变化'),
  changed:l('Task changed. Review the source again.','任务已变更，请重新确认来源。'),
  busy:l('Busy. Try again later.','正在处理，稍后重试。'),
  unknown:l('Delivery uncertain. Check the chat before restarting.','投递结果不明，重新启动前请先核对会话。'),
  paused:l('Paused. Resume to check again.','已暂停，恢复后才能检查。')
})[key]??l('Reopen the task and try again.','请重新打开任务后重试。')
function Panel({task,draft,bot,actions,onDone,close,output=false}){
  const heading=output?outputTitle():title()
  const [watch,save]=useState(null),[editing,edit]=useState(!!draft),[offer,review]=useState(null)
  const [url,address]=useState(''),[kind,mode]=useState('http'),[track,fields]=useState(''),[variant,size]=useState('')
  const [minutes,interval]=useState('15'),[busy,wait]=useState(false),[error,fail]=useState('')
  const lock=useRef(false)
  const call=(name,extra)=>actions.routine({id:task.id,action:'event-'+name,expected:watch?.version??null,
    ...(draft?{draft}:{sessionId:task.sessionId}),...extra})
  const run=async(name,extra,accept)=>{
    if(lock.current)return
    lock.current=true;wait(true);fail('')
    try{
      const result=await call(name,extra)
      if(result.error){fail(result.error);review(null)}
      else await accept(result)
    }catch{fail('unavailable');review(null)}
    finally{lock.current=false;wait(false)}
  }
  const source=useOutput(run,fail)
  const change=()=>{
    const value=watch.event
    if(output)source.edit(value)
    else{address(value.url);mode(value.kind)}
    fields(value.track?.join(', ')??'');size(value.variant??'')
    interval(String(value.everyMinutes));edit(true);review(null);fail('')
  }
  useEffect(()=>{if(!draft)void run('state',{},r=>save(r.watch))},[])
  useEffect(()=>{
    if(editing||!watch)return
    let live=true
    const timer=setInterval(()=>{
      if(!lock.current)call('state',{}).then(r=>{if(live&&!lock.current&&r.watch)save(r.watch)},()=>{})
    },3500)
    return ()=>{live=false;clearInterval(timer)}
  },[editing,watch?.version])
  const stock=kind==='restock'
  const keys=track.trim()?track.split(',').map(x=>x.trim()):[]
  const event=output?source.config(keys,+minutes):{kind,url:url.trim(),everyMinutes:+minutes,...(stock?variant.trim()?{variant:variant.trim()}:{}:keys.length?{track:keys}:{})}
  const valid=(output?event:event.url)&&Number.isInteger(+minutes)&&+minutes>=5&&+minutes<=1440&&
    (stock||keys.length<=5&&keys.every(key=>key&&key.length<=100))
  const start=()=>run(output?'output':'web',{event:offer.event,token:offer.token,confirm:true,updatedAt:watch?.updatedAt??task.updatedAt},
    async r=>{save(r.watch);onDone(await actions.schedules())})
  const button=(label,fn,primary=false,disabled=false)=>h('button',{type:'button',disabled:busy||disabled,
    className:'bt-soft bt-soft-sm'+(primary?' bt-sapp-primary':''),onClick:fn},label)
  const paused=task.status==='paused'||watch?.paused
  const footer=h('div',{className:'hv-routine-buttons'},
    offer?button(l('Back','返回'),()=>review(null)):button(l('Close','关闭'),close),
    editing?offer?button(l('Start watching','开始监听'),start,true):
      button(l('Review','核对'),()=>run(output?'output-review':'web-review',{event},review),true,!valid):
      watch?h(Fragment,null,button(l('Change','更改'),change),
        !paused&&watch.status!=='unknown'?button(l('Check now','立即检查'),()=>run('check',{},r=>save(r.watch)),true):null):null)
  const input=(label,value,set,attrs)=>h('label',{className:'hv-event-field'},label,h('input',{
    className:'bt-input',value,onChange:e=>set(e.target.value),autoComplete:'off',spellCheck:false,...attrs}))
  const summary=(event,site)=>h('div',{className:'hv-watch-detail'},
    h('strong',null,event.kind==='restock'?l('Product restock','商品补货'):l('HTTPS changes','HTTPS 变化'),' · ',l('Every ','每 '),event.everyMinutes,l(' min',' 分钟')),
    h('code',{dir:'ltr'},event.url),
    event.track?h('small',null,l('JSON fields: ','JSON 字段：'),event.track.join(', ')):null,
    event.variant?h('small',null,l('Variant: ','规格：'),event.variant):null,
    site?h('small',null,event.kind==='restock'?l('Redirects allowed only within ','仅允许同站跳转至 ')+site:l('No redirects.','不允许跳转。')):null)
  const status=watch?.status
  return h(Dialog,{variant:'modal',portal:true,focusTrap:true,onClose:close,label:heading,title:heading,
    width:'min(510px,100%)',className:'hv-pages',footer,busy},
    h('div',{className:'hv-page-body hv-event-form hv-watch-form'},
      h('strong',null,bot.name,' · ',task.title),h('small',null,task.prompt),
      error?h('div',{role:'alert'},message(error)):null,
      busy?h('small',{role:'status'},l('Checking…','正在检查…')):null,
      editing&&output?offer?h(Fragment,null,outputSummary(offer.event,offer.label),disclosure(offer.event)):
        source.controls({input,track,fields:value=>{fields(value);if(!value.trim())source.clear()},minutes,interval,busy}):
      editing?offer?h(Fragment,null,summary(offer.event,offer.site),
        h('p',null,l('Start sends one public request now, then checks while the desktop is open. The first check only records the current state.',
          '开始后立即发出公开请求，首次只记录现状。之后在桌面打开期间检查。')),
        h('small',null,stock?l('On restock the bot receives product details from the page.','补货时，Bot 会收到来自网页的商品信息。'):
          l('The bot receives a change notice only. No response body.','Bot 只会收到变化通知，不包含响应正文。'))):
        h('fieldset',{disabled:busy},
          h(Segmented,{label:l('Source','来源'),value:kind},
            [['http',l('HTTPS changes','HTTPS 变化')],['restock',l('Product restock','商品补货')]].map(([key,label])=>
              h('button',{key,type:'button','aria-pressed':kind===key,onClick:()=>{mode(key);fail('')}},label))),
          input(l('Public URL','公开地址'),url,address,{type:'url',maxLength:2000,placeholder:'https://example.com/…',dir:'ltr'}),
          stock?input(l('Variant','商品规格'),variant,size,{maxLength:200,placeholder:l('Optional, e.g. Blue / M','选填，如蓝色 / M')}):
            input(l('JSON fields','JSON 字段'),track,fields,{maxLength:510,placeholder:'id, status'}),
          h('small',null,stock?l('Only notify when an unavailable item returns to stock.','只在缺货转为有货时通知。'):
            l('Optional. Enter an ID field, then up to four fields separated by commas. Leave blank to compare the whole response.',
              '选填。先填标识字段，再填最多四个跟踪字段，以逗号分隔。留空比较整个响应。')),
          input(l('Check every (minutes)','检查间隔（分钟）'),minutes,interval,{type:'number',min:5,max:1440,step:1}),
          h('small',null,l('Public HTTPS only. The URL is saved locally. Do not include credentials or private links.','只使用公开 HTTPS。地址保存在本机，请勿填写凭据或私密链接。'))):
        watch?h(Fragment,null,output?outputSummary(watch.event,watch.source):summary(watch.event),
          paused?h('strong',null,message('paused')):null,
          !paused||output&&status!=='paused'||status?.startsWith('web-')?h('div',{role:['waiting','delivered'].includes(status)?'status':'alert'},message(status)):null,
          watch.stock?h('strong',null,({available:l('In stock','有货'),unavailable:l('Out of stock','缺货'),unknown:l('Stock unknown','库存未知')})[watch.stock]):null,
          h('small',null,l('Deliveries ','已投递 '),watch.count,' · ',l('Last check ','上次检查 '),stamp(watch.time)),
          watch.detail?h('div',{className:'hv-watch-detail'},h('small',null,l('Last change ','最近变化 '),stamp(watch.lastChange)),h('code',null,watch.detail)):null):null))
}
export function NewOutput({draft,bot,actions,onDone,close}){
  return h(Panel,{task:draft,draft,bot,actions,onDone,close,output:true})
}
export function OutputButton(props){return h(WebButton,{...props,output:true})}
export function NewWeb({draft,bot,actions,onDone,close}){
  return h(Panel,{task:draft,draft,bot,actions,onDone,close})
}
export function WebButton({task,bot,actions,onView,output=false}){
  const [open,show]=useState(false)
  // A failed check can pause the schedule while the dialog is open.
  const close=()=>{show(false);void actions.schedules().then(onView,()=>{})}
  return h(Fragment,null,h('button',{type:'button',className:'bt-soft bt-soft-sm',onClick:()=>show(true)},output?outputTitle():title()),
    open?h(Panel,{task,bot,actions,output,close,onDone:view=>{show(false);onView(view)}}):null)
}
