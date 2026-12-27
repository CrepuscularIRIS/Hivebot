// Run with the owner's trusted Poteto checkout against an offline profile.
import { join, resolve } from 'node:path'
import { lstatSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
import { isDeepStrictEqual } from 'node:util'
const [wish,profile,workspace,mode] = process.argv.slice(2)
if (!['check','apply','verify'].includes(mode)) throw Error('Choose check, apply, or verify')
if (!process.env.DSBOT_APP || process.env.DS_BOT_APP !== '1') throw Error('Choose the prepared desktop')
if (lstatSync(join(profile,'bot/state.lock'),{throwIfNoEntry:false})) throw Error('Profile is running')
const {withBot} = await import(pathToFileURL(resolve(wish,'dsbot/host.mjs')))
const ref = 'opencode-go/hy4-flash'
const desk = {name:'Desktop',role:'电脑操作与界面复验',agentPreset:'ptc',model:ref,
  instructions:'[DS Bot Dev]\n仅在用户授权后操作 Hive Desk，核对画面并回报结果。'}
const line = 'Desktop · '+ref+' · 电脑操作与界面复验，保留审批。'
const check = (ok,message) => {if (!ok) throw Error(message)}
const same = (actual,expected) => Object.entries(expected).every(([k,v])=>isDeepStrictEqual(actual[k],v))
await withBot(profile,workspace,async api => {
  const s = await api('state',{locale:'zh-CN'})
  check(!Object.keys(s.work.turns).length && !s.work.activeRooms.length, 'Team busy')
  const lead = s.bots.find(b=>b.id===s.mainBotId)
  check(lead?.name==='Lead' && lead.instructions?.startsWith('[DS Bot Dev]'), 'Expected managed Lead')
  const rooms = s.rooms.filter(r=>r.notice?.startsWith('[DS Bot Dev]\nPstack Flow v1 ·') && r.admin===lead.id)
  check(rooms.length && rooms.every(r=>r.mode==='admin' && r.permission==='workspace-write' && r.workDir), 'Unexpected room scope')
  const required = ['team-ds/deepseek-v4.1-flash','team-ds-scout/deepseek-v4.1-flash',
    'team-kimi/k3.1-pro','team-glm/glm-5.4','team-m4/MiniMax-M4',ref]
  for (const model of required) {
    const m = s.models.find(m=>m.ref===model)
    console.log(model, m ? (m.needsKey?'missing-key':'registered') : 'absent', m?.input?.includes('image')?'vision':'text')
    check(m && !m.needsKey && (model!==ref || m.input?.includes('image')), 'Unavailable '+model)
    if (model!==ref) check(s.bots.some(b=>b.model===model), 'Expected existing role '+model)
  }
  const {presets} = await api('presets')
  check(presets.some(p=>p.id==='ptc' && !p.broken),'Missing ptc preset')
  let bot = s.bots.find(b=>b.name===desk.name)
  if (bot) check(same(bot,desk),'Unmanaged Desktop')
  console.log('Managed rooms',rooms.length,'members',s.bots.length,'CU enabled',s.computer?.enabled===true)
  if (mode==='check') return
  if (mode==='apply') {
    if (!bot) bot=await api('create-bot',{...desk,hiveQuiet:true})
    if (bot.permission!=='workspace-write') await api('update-bot',{id:bot.id,permission:'workspace-write'})
    if (!bot.capabilities?.includes('pstack-dev'))
      await api('bot-capability',{botId:bot.id,name:'pstack-dev',attached:true,mode:'always'})
    for (const room of rooms) {
      const add = room.members.includes(bot.id) ? [] : [bot.id]
      const notice = room.notice.split('\n').includes(line) ? room.notice : room.notice+'\n'+line
      if (add.length || notice!==room.notice) await api('update-room',{id:room.id,add,notice})
    }
  }
  const after=await api('state')
  const d=after.bots.find(b=>b.id===bot?.id)
  check(d && same(d,desk) && d.permission==='workspace-write' && d.capabilities.includes('pstack-dev'), 'Desktop settings mismatch')
  for (const b of s.bots.filter(b=>b.id!==d.id)) {
    const current=after.bots.find(v=>v.id===b.id)
    check(current && ['name','role','model','effort','instructions','agentPreset','permission','capabilities','packs','workDir'].every(k=>isDeepStrictEqual(current[k],b[k])), 'Existing Bot changed')
  }
  for (const room of rooms) {
    const current=after.rooms.find(r=>r.id===room.id)
    check(current && current.members.includes(d.id) && room.members.every(id=>current.members.includes(id)) &&
      current.notice.startsWith(room.notice) && current.notice.endsWith(line) &&
      same(current,{admin:room.admin,mode:room.mode,workDir:room.workDir,permission:room.permission}), 'Room settings mismatch')
  }
  check(after.mainBotId===s.mainBotId && after.computer.enabled===s.computer.enabled,'Unexpected privilege change')
  console.log('PASS Desktop, ptc, pstack-dev, existing member bindings and project access')
})
