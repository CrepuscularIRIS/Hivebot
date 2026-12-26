// Execute the audited upstream divider, author and receipt checks for local chat shapes.
import assert from 'node:assert/strict'
import {stripTypeScriptTypes, createRequire} from 'node:module'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import {resolve} from 'node:path'
import {boundary} from '../../../integrations/rakazo/unread-from.mjs'
const ref=resolve(process.argv[2])
const git=(...args)=>execFileSync('git',['-C',ref,...args],{encoding:'utf8'}).trim()
assert.equal(git('rev-parse','HEAD'),'ed5775f18219387c9f31d97cae4e241a1c96ea2e')
assert.equal(git('status','--porcelain'),'')
const z=createRequire(resolve(process.argv[3],'resources/app/package.json'))('zod')
const read=path=>readFileSync(resolve(ref,'packages/'+path+'.ts'),'utf8')
const replies=read('core/src/messages/message-replies')
const blocks=read('contracts/src/threads/message-blocks')
const divider=read('core/src/messages/unread-divider')
function extract(source,name){
  const start=source.indexOf('export function '+name+'(')
  const end=source.indexOf('\n}',start)
  assert.ok(start>0 && end>start)
  return source.slice(start,end+2)
}
const code=[
  read('contracts/src/ids').split('export const IsoDate')[0].split('\n').slice(1).join('\n'),
  read('contracts/src/threads/thread-message').split('\n').find(s=>s.startsWith('export const MessageAuthorSchema =')),
  extract(blocks,'peerReceiptMarksUnread'),
  ...['payloadAuthor','otherAuthor','messageUnreadFor'].map(n=>extract(replies,n)),
  extract(divider,'unreadDividerMessageId')
].join('\n')
const upstream=Function('z',stripTypeScriptTypes(code.replaceAll('export ',''))+'\nreturn unreadDividerMessageId')(z)
for (const group of [false,true]) {
  let count=0
  for(let mask=0;mask<64;mask++) {
    const messages=Array.from({length:6},(_,i)=>({
      id:String(i+1),seq:i+1,role:(mask>>i)&1?'bot':'user'
    }))
    const rows=messages.map(({role,seq})=>role==='user'?{kind:'user',seq}:
      group?{kind:'post',messageId:'line:'+seq}:{kind:'assistant',seq,texts:['same']})
    for (const {seq,role} of messages) for(const older of [false,true]) {
      const from={role:role==='user'?'prompt':'response',messageId:
        (group && role==='bot'?'line:':'event:')+seq,sessionId:'here'}
      const expected=upstream(messages,seq-1,older?1:null,'me')
      const {divider}=boundary(rows,'here',{from},older)
      assert.equal(divider ? messages[rows.indexOf(divider)].id : null,expected)
      count++
    }
  }
  console.log('PASS',group?'group':'private',count,'Rakazo vs DS-Bot New divider placements')
}
