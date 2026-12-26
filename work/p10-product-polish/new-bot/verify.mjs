import assert from 'node:assert/strict'
import { copyFileSync, mkdirSync, mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const kit = resolve(process.argv[2], 'new-bot.mjs')
const { avatarFileBase, pickLeastUsed } = await import(pathToFileURL(kit))
const dir = mkdtempSync(resolve(tmpdir(), 'new-bot-'))
try {
  mkdirSync(resolve(dir,'upstream'))
  copyFileSync(kit, resolve(dir,'upstream/new-bot.mjs'))
  copyFileSync(new URL('../../../integrations/rakazo/new-bot-look.mjs',import.meta.url), resolve(dir,'new-bot-look.mjs'))
  const { suggestedLook } = await import(pathToFileURL(resolve(dir,'new-bot-look.mjs')))
  const shapes = ['star','cloud','moon']
  const colors = ['red','green','blue']
  const team = [
    {shape:'star',color:'red'}, {shape:'moon',color:'blue'}, {shape:'cloud',color:'green'},
    {shape:'star',color:'blue',image:'private'}
  ]
  const pick = (roster, previous, dice=0) => suggestedLook(shapes, colors, roster, previous, () => dice)
  assert.deepEqual(pick([]),team[0])
  assert.deepEqual(pick(team.slice(0,2)),team[2])
  assert.deepEqual(pick(team),{shape:'star',color:'green'})
  assert.deepEqual(pick(team,team[0]),{shape:'cloud',color:'blue'})
  assert.deepEqual(pick([],undefined,.999),team[1])
  assert.deepEqual(suggestedLook(['star'],['red'],team,team[0]),team[0])
  for(let n=0;n<100;n++){
    const roster = team.concat(Array.from({length:n},(_,i)=>team[(7*i+1)%3]))
    const random = () => n/100
    const shape = pickLeastUsed(shapes,roster.filter(x=>!x.image).map(x=>x.shape),random)
    const color = pickLeastUsed(colors,roster.filter(x=>!x.image).map(x=>x.color),random,
      roster.filter(x=>!x.image && x.shape===shape).map(x=>x.color))
    assert.deepEqual(pick(roster,undefined,n/100),{shape,color})
  }
  assert.equal(avatarFileBase('  A / B. '),'a-b-avatar')
  assert.equal(avatarFileBase('../测试'),'avatar')
  console.log('PASS pinned Rakazo picker and avatar file names, 100 rosters, exhausted palette, photo exclusion and shuffle')
} finally {
  rmSync(dir,{recursive:true,force:true})
}
