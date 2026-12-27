// Only the disposable preview created by our Playwright runner is eligible.
import { DatabaseSync } from 'node:sqlite'
import { realpathSync, mkdirSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
import { join, basename, dirname } from 'node:path'
import assert from 'node:assert/strict'

const [app, home] = process.argv.slice(2).map(x=>realpathSync(x))
assert.equal(basename(home),'preview')
assert.match(basename(dirname(home)),/^hive-nav-/)
const dir = join(home,'.ds-bot','bot')
mkdirSync(dir, {recursive:true})
assert.equal(realpathSync(dir),dir)
const path = join(dir,'usage.sqlite')
const { openSync, closeSync } = await import('node:fs')
closeSync(openSync(path,'wx',0o600))
const { sqliteLedger } = await import(pathToFileURL(join(app,'resources/app/node_modules/ds-bot/src/host/usage.js')))
const ledger = sqliteLedger(DatabaseSync,path)
const now = Date.now()
let id=0
function record(name,provider,model,days,input,cacheRead,cacheWrite,output,calls) {
  const session = 'fixture-'+name
  ledger.setOwner(session,{owner:session,name})
  ledger.add({session,key:'sample-'+(++id),time:now-days*86400000,kind:'chat',provider,model,input,cacheRead,cacheWrite,output,calls})
}
record('Expert','team-m4','MiniMax-M4',0,90,50,10,50,2)
record('Expert','opencode-go','MiniMax-M4',2,100,0,0,200,3)
record('Lead','team-ds','deepseek-v4.1-flash',1,150,0,0,250,4)
record('Lead','team-m4','MiniMax-M4',16,50,0,0,50,1)
record('Build','team-glm','glm-5.4',64,100,0,0,50,1)
ledger.close()
