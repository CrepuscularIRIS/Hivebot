// Runs only during local provisioning, before collecting credentials.
import { join } from 'node:path'
import { realpathSync, readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { parse, stringify } from 'yaml'
import { compile } from './team.mjs'
import { withBot } from './host.mjs'
import { managed } from '../node_modules/ds-bot/src/host/pstack-policy.mjs'
import check from './models.cjs'

if (process.env.HIVE_PROVISION !== '1') throw Error('Use the native installer.')
const home = process.env.DS_BOT_HOME
const workspace = process.env.DS_BOT_WORKSPACE
const config = parse(readFileSync(new URL('./providers.yml', import.meta.url),'utf8'))
const providers = config.find(p => p.id === 'llm-pi-ai').config.providers
const ds = providers['team-ds']
providers['opencode-go'] = {
  apiKeyEnv: ds.apiKeyEnv, api: ds.api, baseURL: ds.baseURL, headers: {...ds.headers},
  displayName: 'OpenCode Go · HY', models: [{id:'hy4-flash', name:'HY 4.1 Flash',
    input:['text','image'],contextWindow:1048576,maxTokens:65536}]
}
if (!check(Object.values(providers)).every(([,match])=>match)) throw Error('Check provider template.')
const profile = join(home,'profiles/ds-bot')
mkdirSync(profile,{recursive:true})
writeFileSync(join(profile,'cordis.patch.yml'),stringify(config),{flag:'wx',mode:0o600})
const name='Hive Lab', workDir=join(workspace,name)
const {bots,skills,pack,notice,templates}=compile()
const desktop={name:'Desktop',role:'电脑操作与界面复验',agentPreset:'ptc',model:'opencode-go/hy4-flash',
  permission:'workspace-write',instructions:'[DS Bot Dev]\n仅在用户授权后操作 Windows 测试窗口，核对画面并回报结果。'}
bots.push({name:'Build 1', ...templates.build},desktop)
mkdirSync(workDir,{recursive:true})
await withBot(home,workspace,async api=>{
  const s=await api('state',{locale:'zh-CN'})
  if (s.bots.length!==1 || s.rooms.length || s.computer.enabled) throw Error('Expected a fresh team')
  for (const item of [...skills,pack]) await api('capability-save',item)
  await api('set-prefs',{defaultBotPreset:'ptc'})
  const members=[]
  for(const spec of bots){
    const id=spec.name==='Lead'?s.mainBotId:(await api('create-bot',{...spec,greet:false})).id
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
  if(!r||!managed(r,id=>saved.bots.find(b=>b.id===id)))throw Error('Unexpected project roster')
  if(!r.workDir || realpathSync.native(r.workDir)!==realpathSync.native(workDir))throw Error('Unexpected project folder')
  if(r.permission!=='workspace-write')throw Error('Unexpected project permission')
  if(saved.computer.enabled||Object.keys(saved.work.turns).length)throw Error('Unexpected access or active turns')
  for(const spec of bots){
    const b=saved.bots.find(b=>b.name===spec.name)
    if(!b || !r.members.includes(b.id) || !b.capabilities.includes(pack.name) || b.agentPreset!=='ptc' ||
       b.permission!=='workspace-write'||b.model!==spec.model||!saved.models.some(m=>m.ref===spec.model))
      throw Error('Role mismatch: '+spec.name)
  }
  console.log('PASS Hive Lab / Pstack, 7 members, 5 models, workspace-write, Computer Use off')
})
