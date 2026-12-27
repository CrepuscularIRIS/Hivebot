import { execFile } from 'node:child_process'
import { randomUUID } from 'node:crypto'
import { writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { probeServer } from './local-server.mjs'
import { listenForOpen } from './desktop-recovery.mjs'

const session = process.env.HIVE_SPACE_SESSION
const id = process.env.HIVE_SPACE_ID
const base = process.env.HIVE_SPACE_BASE
// The Host, model tools and external apps do not need the launcher's handoff paths.
for (const key of ['HIVE_SPACE_ID','HIVE_SPACE_BASE','HIVE_SPACE_SESSION']) delete process.env[key]
export const managedSpace = /^\/tmp\/hive-switch-[\w-]+$/.test(session || '') &&
  /^(main|[0-9a-f]{16})$/.test(id || '')

export function registerSpaceOpen(app, activate) {
  if (!managedSpace) return
  const server = listenForOpen(base, activate)
  if (server) app.once('quit',()=>server.close())
}

export function spaceReady() {
  if (managedSpace) {
    try { writeFileSync(join(session,'ready'),id,{flag:'wx',mode:0o600}) } catch (e) {
      if (e.code !== 'EEXIST') console.warn('Hivebot could not record space readiness')
    }
  }
}

function registry(request) {
  return new Promise(resolve => {
    const child = execFile('/usr/bin/python3',
      ['-IB',fileURLToPath(new URL('./hive_spaces.py',import.meta.url))],
      {timeout:6000,maxBuffer:512*1024,env:{
        PATH:'/usr/bin:/bin',HOME:process.env.HOME,HIVE_SPACE_ID:id,HIVE_SPACE_BASE:base,
      }},(error,stdout)=>{
        try { if (!error) return resolve(JSON.parse(stdout)) } catch {}
        resolve({error:'storage'})
      })
    child.stdin.on('error',()=>{})
    child.stdin.end(JSON.stringify(request))
  })
}

// The parent will only restart after Electron has drained its Host and exited cleanly.
export function switchOnQuit(app,next) {
  app.once('quit',(_event,code)=>{
    if (code !== 0) return
    try { writeFileSync(join(session,'next'),next,{flag:'wx',mode:0o600}) }
    catch { console.warn('Hivebot could not queue a space switch') }
  })
  app.quit()
}

export function spaceControls({current,restart,mayList,read=registry,probe=probeServer,now=Date.now}) {
  let busy=false,approval
  const same=(a,b)=>a && b && a.host===b.host && a.frame===b.frame && a.attempt===b.attempt
  return async (event,req)=>{
    // The sidebar mounts before the first frame is revealed. Its label belongs to
    // the running process even while the parent is committing the new active ID.
    if (req?.op==='list' && mayList?.(event)) {
      const state=await read({op:'list'})
      return state.error ? state : {...state,active:id}
    }
    const context=current(event)
    if (!context || busy) return {error:'unavailable'}
    const {op,id:key,name,confirmation}=req??{}
    if (!['list','create','rename','archive','restore','prepare','switch'].includes(op) ||
      (key!==undefined && (typeof key!=='string' || !/^(main|[0-9a-f]{16})$/.test(key))) ||
      (name!==undefined && (typeof name!=='string' || name.length>128))) return {error:'unknown'}
    busy=true
    let quitting=false
    try {
      if (op==='list') return await read({op})
      const previous=approval
      approval=undefined
      if (op==='switch' && (!same(previous,context) || previous.until<=now() ||
          previous.key!==key || confirmation!==previous.token)) return {error:'expired'}
      if (op==='prepare' || op==='switch') {
        const state=await read({op:'check',id:key})
        if (state.error) return state
        if (state.active===key) return {error:'current'}
        const status=await probe(context.host)
        if (!same(context,current(event))) return {error:'unavailable'}
        if (status!=='idle') return {error:status}
        if (op==='prepare') {
          approval={...context,key,until:now()+30000,token:randomUUID()}
          return {confirmation:approval.token}
        }
        if (previous.until<=now()) return {error:'expired'}
        restart(key)
        quitting=true
        return {switching:true}
      }
      return await read({op,id:key,name})
    } finally { busy=quitting }
  }
}
