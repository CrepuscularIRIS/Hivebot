import assert from 'node:assert/strict'
import {resolve,join} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFileSync,existsSync,statSync} from 'node:fs'

process.env.DS_BOT_APP='1'
const host=resolve(process.argv[2])
const file=name=>pathToFileURL(resolve(host,name)).href
const {registerSkill,checkedFiles}=await import(file('skill-resources.mjs'))
for(const path of ['../x','/tmp/x','a//b','c:\\t','a/./b','con.md','d/file:stream','x./y','a/..','SKILL.MD','.git/config','dir/NUL','a\0b'])
  assert.throws(()=>checkedFiles({[path]:'text'}))
for(const files of [{'a':'x','a/b':'y'},{'a/b':'x',A:'y'},{'a/b':'x','A/B':'y'},{x:'\0'}])
  assert.throws(()=>checkedFiles(files))
const config={name:'example',content:'Read references/guide.md',description:'Documentation'}
const resources={document:'---\nname: example\n---\n'+config.content,
  files:{'references/guide.md':'alpha','scripts/example.sh':'#!/bin/sh\nexit 1'}}
const dirs=[]
function register(skill){
  assert.equal(skill.resourceBase.kind,'directory')
  const path=skill.resourceBase.path
  dirs.push(path)
  assert.equal(readFileSync(join(path,'SKILL.md'),'utf8'),resources.document)
  for(const [file,text] of Object.entries(resources.files)){
    assert.equal(readFileSync(join(path,file),'utf8'),text)
    if(process.platform!=='win32')assert.equal(statSync(join(path,file)).mode&0o777,0o400)
  }
  return ()=>{}
}
const a=registerSkill({register},config,resources)
const b=registerSkill({register},config,resources)
assert.notEqual(dirs[0],dirs[1])
a()
assert.ok(!existsSync(dirs[0])&&existsSync(dirs[1]))
b()
assert.throws(()=>registerSkill({register(skill){register(skill);throw Error('registration failed')}},config,resources))
assert.ok(dirs.every(dir=>!existsSync(dir)))
console.log('PASS relative paths, device and alias rejection, no executable bit, per-mount isolation, cleanup and failed registration')
