import {mkdtempSync,mkdirSync,writeFileSync,rmSync} from 'node:fs'
import {join,dirname,sep} from 'node:path'
import {tmpdir} from 'node:os'

// Keep paths portable. A Windows device name or case alias must not acquire
// another meaning when a team is moved between Linux and Windows.
export function checkedFiles(files){
  const entries=Object.entries(files)
  const paths=new Set(['skill.md'])
  const dirs=new Set()
  let bytes=0
  if(entries.length>300)throw Error('Too many skill resources')
  for(const [path,text] of entries){
    const segments=path.split('/')
    const invalid=s=>!s||s.endsWith('.')||s.endsWith(' ')||
      /[\x00-\x1f<>:"\\|?*]/.test(s)||/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(\.|$)/i.test(s)||
      /^\.git$/i.test(s)||Buffer.byteLength(s)>255
    if(segments.some(invalid)||path.length>1024||typeof text!=='string'||text.includes('\0'))
      throw Error('Invalid skill resource')
    const normalized=path.normalize('NFC').toLowerCase()
    if(paths.has(normalized)||dirs.has(normalized))throw Error('Duplicate skill resource')
    const chain=normalized.split('/')
    while(chain.length>1){
      chain.pop()
      const parent=chain.join('/')
      if(paths.has(parent))throw Error('Invalid skill resource folder')
      dirs.add(parent)
    }
    paths.add(normalized)
    bytes+=Buffer.byteLength(text)
    if(bytes>8_000_000)throw Error('Skill resources too large')
  }
  return entries
}

// Make a fresh, private, non-executable copy only when DS-Bot mounts this
// capability for an assigned agent. The original bytes stay in the team store.
const live=new Set()
function clear(root){
  if(!live.has(root))return
  rmSync(root,{recursive:true,force:true,maxRetries:2})
  live.delete(root)
}
function shutdown(){
  for(const root of live)try{clear(root)}catch{}
}
export function registerSkill(skills,config,resources){
  const skill={name:config.name,description:config.description,source:'runtime',content:config.content}
  if(!resources)return skills.register(skill)
  const files=checkedFiles(resources.files)
  const root=mkdtempSync(join(tmpdir(),'hive-skill-'))
  if(!live.size)process.once('exit',shutdown)
  live.add(root)
  function dispose(){
    clear(root)
    if(!live.size)process.removeListener('exit',shutdown)
  }
  try{
    for(const [name,text] of [['SKILL.md',resources.document],...files]){
      const target=join(root,name)
      mkdirSync(dirname(target),{recursive:true,mode:0o700})
      writeFileSync(target,text,{flag:'wx',mode:0o400})
    }
    const unregister=skills.register({...skill,resourceBase:{kind:'directory',path:root.split(sep).join('/')}})
    return ()=>{try{return unregister()}finally{dispose()}}
  }catch(error){
    dispose()
    throw error
  }
}
