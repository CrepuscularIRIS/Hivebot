#!/usr/bin/env bash
# Characterize DS Bot 0.4.15's provider test, not the quality of a reply.
set -euo pipefail
cd "$(dirname "$0")/../../.."
src=$(realpath "$1")
node=$(realpath "$(command -v node)")
home=$(mktemp -d)
trap 'rmdir "$home"' EXIT
env -i PATH=/usr/bin:/bin HOME="$home" TMPDIR="$home" LANG=C.UTF-8 HOST="$src/app/node_modules/ds-bot/src/host" "$node" --input-type=module <<'JS'
import {routes,runCheck,protocol} from './integrations/windows-native/route-check.mjs'
import assert from 'node:assert/strict'
const {probeStreamModel,probeHttpModel}=await import(process.env.HOST+'/provider-probe.js')
globalThis.fetch=()=>assert.fail('network not allowed')
const route=routes[1],[,provider,model,baseURL,ref]=route,api=protocol(baseURL)
const signal=new AbortController().signal
console.log('Upstream probe and Hivebot runCheck, mock llm.stream and mock fetch only. No network or model.')
const check=async(name,probe)=>{
 const result=await runCheck({
  providerDetail:async()=>({id:provider,baseURL:{value:baseURL},key:{configured:true,ref},api:{value:api},models:{served:[{ref:provider+'/'+model}]}}),
  testProvider:async()=>({...await probe(),mode:'model',model,latencyMs:1})
 },route,baseURL)
 console.log(name,JSON.stringify(result))
 return result.ok
}
for(const kind of ['stop','refusal','max-tokens','error',null]){
 const ok=await check('No text, finish '+kind,()=>probeStreamModel({provider,model,signal,llm:{async *stream(){if(kind)yield {type:'finish',reason:{kind,failure:{code:'RATE_LIMIT'}}}}}}))
 assert.equal(ok,['stop','refusal','max-tokens'].includes(kind))
}
for(const [body,type] of [['{}','application/json'],['','text/event-stream'],['{"error":{"message":"Unavailable"}}','application/json']]){
 const ok=await check('HTTP 200 '+type+' '+JSON.stringify(body),()=>probeHttpModel({baseURL,api,apiKey:'fixture',model,signal,
   fetchImpl:async()=>new Response(body,{status:200,headers:{'content-type':type}})}))
 assert.equal(ok,!body.includes('error'))
}
JS
