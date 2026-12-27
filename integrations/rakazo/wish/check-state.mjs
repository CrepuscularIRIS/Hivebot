// Compare offline migration with a private backup. Avoid dumping state on errors.
import {readFileSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {isDeepStrictEqual} from 'node:util'
import {createRequire} from 'node:module'
const [app,before,after] = process.argv.slice(2)
const {parse} = createRequire(resolve(app,'resources/app/package.json'))('yaml')
const read = (dir,path)=>readFileSync(join(dir,path),'utf8')
const check = (cond,label)=>{if (!cond) throw Error('Check failed: '+label)}
const [a,b] = [before,after].map(dir=>JSON.parse(read(dir,'bot/state.json')))
for (const k of ['mainBotIds','capabilities','plugins','approvalPolicies','computer'])
  check(isDeepStrictEqual(a[k],b[k]),k)
for (const k of ['bots','sessionModelSelections'])
  for (const [id,value] of Object.entries(a[k])) check(isDeepStrictEqual(value,b[k][id]),k)
const extra=Object.keys(b.bots).filter(id=>!a.bots[id])
check(extra.length===1 && b.bots[extra[0]].model==='opencode-go/hy4-flash','additional member')
check(Object.keys(a.rooms).length===Object.keys(b.rooms).length,'room count')
for (const [id,r] of Object.entries(a.rooms)) {
  const now=b.rooms[id]
  if (isDeepStrictEqual(r,now)) continue
  check(r.notice?.startsWith('[DS Bot Dev]\nPstack Flow v1 ·') &&
    now.notice.startsWith(r.notice+'\nDesktop · ') &&
    isDeepStrictEqual({...r,members:[...r.members,extra[0]],notice:now.notice},now),'room scope')
}
const [oldCfg,newCfg]=[before,after].map(dir=>parse(read(dir,'profiles/ds-bot/cordis.patch.yml')))
const routes=newCfg.find(e=>e.id==='llm-pi-ai').config.providers
check(routes['opencode-go']?.apiKeyEnv==='TEAM_DS_API_KEY','HY reference')
delete routes['opencode-go']
check(isDeepStrictEqual(oldCfg,newCfg),'existing providers and settings')
const [oldSecrets,newSecrets]=[before,after].map(dir=>read(dir,'.credentials.yaml'))
if (oldSecrets!==newSecrets && process.argv[5]==='--after-login') {
  const old=parse(oldSecrets), current=parse(newSecrets)
  const added=Object.keys(current.records).filter(k=>!Object.hasOwn(old.records,k))
  check(added.length===1 && /^host-authentication-token\/device-credentials-[0-9a-f]{64}$/.test(added[0]),'device login')
  const grant=current.records[added[0]]
  check(grant.kind==='grant' && grant.payload.version===1,'device grant')
  delete current.records[added[0]]
  check(isDeepStrictEqual(current,old),'original login and API credentials')
  console.log('DSH added its device login journal')
} else check(oldSecrets===newSecrets,'credentials')
console.log('PASS original members, sessions, scopes, skills, approvals, plugins, providers and API credentials unchanged')
