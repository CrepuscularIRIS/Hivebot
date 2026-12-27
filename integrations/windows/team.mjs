// Provision only the new, private WSL profile, with no user keys or greetings.
import {mkdirSync} from 'node:fs'
import {join} from 'node:path'
import {withBot} from './wish/dsbot/host.mjs'
import {compile} from './wish/dsbot/team.mjs'
import {managed} from '../rakazo/wish/pstack-policy.mjs'
const workspace=join(process.env.HOME,'DS Bot')
const name='Hive Lab', workDir=join(workspace,name)
const {bots,skills,pack,notice,templates}=compile()
const desktop={name:'Desktop',role:'电脑操作与界面复验',agentPreset:'ptc',model:'opencode-go/hy4-flash',
  permission:'workspace-write',instructions:'[DS Bot Dev]\n仅在用户授权后操作 Hive Desk，核对画面并回报结果。'}
bots.push({name:'Build 1', ...templates.build},desktop)
mkdirSync(workDir,{recursive:true})
await withBot(join(process.env.HOME,'.ds-bot'),workspace,async api=>{
  const s=await api('state',{locale:'zh-CN'})
  if (s.bots.length!==1 || s.rooms.length || s.computer.enabled) throw Error('Expected a fresh team')
  for (const item of [...skills,pack]) await api('capability-save',item)
  await api('set-prefs',{defaultBotPreset:'ptc'})
  const members=[]
  for(const spec of bots){
    const id=spec.name==='Lead'?s.mainBotId:(await api('create-bot',{...spec,hiveQuiet:true})).id
    await api('update-bot',{id,...spec})
    await api('bot-capability',{botId:id,name:pack.name,attached:true,mode:'always'})
    members.push(id)
  }
  const admin=s.mainBotId
  const room=await api('create-room',{name,members,admin,greet:false})
  await api('update-room',{id:room.id,mode:'admin',admin,workDir,permission:'workspace-write',
    notice:notice+'\nDesktop · opencode-go/hy4-flash · 电脑操作与界面复验，保留审批。'})
  const saved=await api('state')
  const r=saved.rooms.find(x=>x.id===room.id)
  if(!managed(r,id=>saved.bots.find(b=>b.id===id))||r.permission!=='workspace-write'||r.workDir!==workDir||
     saved.computer.enabled||Object.keys(saved.work.turns).length) throw Error('Unexpected project or access')
  for(const spec of bots){
    const b=saved.bots.find(b=>b.name===spec.name)
    if(!b || !r.members.includes(b.id) || !b.capabilities.includes(pack.name) || b.agentPreset!=='ptc' ||
       b.permission!=='workspace-write'||b.model!==spec.model||!saved.models.some(m=>m.ref===spec.model))
      throw Error('Role mismatch: '+spec.name)
  }
  console.log('PASS Hive Lab / Pstack, 7 members, 5 models, workspace-write, Computer Use off')
})
