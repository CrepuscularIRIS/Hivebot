// Dispatch tests exercise the installed channel without a browser, account or real team.
import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const { install, INLINE_CHANNEL_ROUTES } = await import(pathToFileURL(resolve(process.argv[2], 'channel.js')))
const endpoint = 'bot-lifecycle'
function fixture(desktop) {
  process.env.DS_BOT_APP = desktop ? '1' : '0'
  let phone
  const rt = {
    ctx:{on(){},effect(){}}, state:{bots:{nova:{name:'Nova'}},rooms:{},agents:{}},
    refresh:async()=>{},load:async()=>{}, chatOf:id=>id,workView:()=>({}), isMain:()=>false,
    teamWriteLease:()=>1,assertTeamWriteLease:()=>{},
    scheduleEndpoint:async()=>({tasks:[],available:true,canPause:true}),
    phoneServe(fn){phone=fn}, readOnly:()=>undefined,
  }
  install(rt)
  return {rt,phone}
}
const {rt,phone}=fixture(true)
for(const action of ['preview','commit']){
  for(const intent of ['archive','restore','delete']){
    const body={id:'nova',action,intent}
    assert.equal((await phone(endpoint,body)).error.code,'bot/refused')
    assert.equal((await rt.channelCall(endpoint,body,null,{validatePageAsk(){}})).error.code,'bot/refused')
    assert.equal((await fixture(false).rt.channelCall(endpoint,body)).error.code,'bot/refused')
    rt.readOnly=()=>'read only'
    assert.equal((await rt.channelCall(endpoint,body)).error.code,'bot/read-only')
    rt.readOnly=()=>undefined
  }
}
assert.ok((await rt.channelCall(endpoint,{id:'nova',action:'preview',intent:'archive'})).ok)
assert.ok(INLINE_CHANNEL_ROUTES.includes(endpoint))
assert.throws(()=>rt.registerChannelRoutes('other',{[endpoint]:{handler(){}}}),/inline channel/)
console.log('PASS installed lifecycle channel: desktop allowed, phone, page, non-desktop, read-only and duplicate registration refused')
