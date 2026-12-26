// Public checks are an explicit desktop choice. Reuse Rakazo's checked
// dispatcher, response limits and stock parser. Never forward a URL or body.
import {createRequire} from 'node:module'
const require=createRequire(import.meta.url)
const failure=eventCode=>Object.assign(Error('Check the public web source.'),{eventCode})
const safe=s=>typeof s==='string'&&!/[\u0000-\u001f\u007f\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]/u.test(s)
export function webChecks(kit,{reader=require('./upstream/page-kit/web.cjs'),http,signal}={}){
  function config(input,clean){
    if(!input||!['http','restock'].includes(input.kind)||!Number.isInteger(input.everyMinutes)||
      !safe(input.url)||!/^https:\/\//i.test(input.url)||/[\\#]/.test(input.url)||
      Object.keys(input).some(k=>!['kind','url','variant','track','everyMinutes'].includes(k)))throw failure('web-input')
    const parsed=kit.RoutineWatchSchema.safeParse(input)
    if(!parsed.success)throw failure('web-input')
    const {kind,url,everyMinutes,track,variant}=parsed.data
    const address=new URL(url)
    if(reader.isBlockedHostname(address.hostname)||!reader.urlSite(address.href)||
      [...address.searchParams.keys()].some(k=>/(?:^|[_-])(?:access[_-]?token|api[_-]?key|password|secret|signature|token|auth|credential|key|sig)$/i.test(k))||
      [address.href,url,variant??'',...(track??[])].some(v=>!safe(v)||clean(v)!==v))throw failure('web-input')
    if(address.href.length>2000)throw failure('web-input')
    return {kind,url:address.href,everyMinutes,...(track?{track}:{}),...(variant?{variant}:{})}
  }
  async function inspect(event,previous,when,id,clean){
    const {kind,url}=config(event,clean)
    if(process.env.NODE_TLS_REJECT_UNAUTHORIZED==='0'||process.env.RAKAZO_PROXY_CONNECT_BY_HOSTNAME_HOSTS)throw failure('web-policy')
    signal?.throwIfAborted()
    const options={...http,signal}
    try{
      if(kind==='http'){
        const reading=await reader.readHttp({http:options},event,id)
        const out=kit.compareReading(previous,reading,when)
        return {...out,detail:out.changed?'HTTPS content changed.':null}
      }
      const observation=await reader.checkRestockPage(options,event,id)
      const out=reader.compareRestockObservation(previous,observation,when)
      // Only the bounded product fields in the original change note can
      // reach the chat, never HTML, endpoint URLs or response headers.
      const detail=out.changed?clean(out.state.detail.replaceAll(url,'[link]')):null
      const {availability,lastKnownAvailability,unknownChecks}=out.state.restock
      return {changed:out.changed,detail,state:{...out.state,detail:null,
        restock:{availability,lastKnownAvailability,unknownChecks}}}
    }catch(e){
      if(e instanceof reader.RoutineWatchRetry)throw failure('web-retry')
      if(e instanceof reader.RoutineWatchError){
        if(e.message.includes('availability'))throw failure('web-stock')
        if(e.message.includes('JSON'))throw failure('web-json')
        if(e.message.includes('too large'))throw failure('web-size')
        const status=Number(/status (\d{3})/.exec(e.message)?.[1])
        if(status>=300&&status<400)throw failure('web-redirect')
        if(status>=400)throw failure('web-status')
      }
      throw failure('web-denied')
    }
  }
  return {config,inspect,site:url=>reader.urlSite(url)}
}
