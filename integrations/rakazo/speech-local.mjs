// Only the app's validated desktop renderer can request a single local clip.
// Use stdin, a fixed system executable, no shell, no SSML or file arguments.
import {spawn} from 'node:child_process'
import {readFile} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'

const jobs = new WeakMap()
const optional = fileURLToPath(new URL('../../../hive-deps/bin/espeak-ng', import.meta.url))
async function binary() {
  // The isolated Ubuntu 24.04 x64 classroom replay uses the verified executable
  // extracted from the user's Ubuntu package. It isn't in the distribution.
  try {
    const bytes = await readFile(optional)
    if (createHash('sha256').update(bytes).digest('hex') ===
        '34191438b1e0f8f5aac5d4fdc5df574762b6fbb3c7a219a8c6f14feceb1bd076') return optional
  } catch {}
  return '/usr/bin/espeak-ng'
}

export async function localClip(sender,req) {
  if (process.platform !== 'linux' || !Number.isSafeInteger(req?.id)) return null
  const current = jobs.get(sender)
  if (req.stop === true) {
    if (current?.id === req.id) current.cancel()
    return null
  }
  const {text,id} = req
  if (typeof text !== 'string' || !text.trim() || text.length > 1600 || text.includes('\0')) return null
  current?.cancel()
  let child, cancelled = false
  const job = {id,cancel:()=>{cancelled=true; child?.kill()}}
  jobs.set(sender,job)
  sender.once('destroyed',job.cancel)
  try {
    const exe = await binary()
    if (cancelled) return null
    const lang = /\p{Script=Han}/u.test(text) ? 'cmn' : 'en-us'
    return await new Promise(resolve=>{
      child = spawn(exe,['--stdin','--stdout','-v',lang],{
        timeout:10000,env:{PATH:'/usr/bin:/bin',LANG:'C.UTF-8'},stdio:['pipe','pipe','ignore'],
      })
      const chunks = []
      let length = 0
      child.stdout.on('data',chunk=>{
        length += chunk.length
        if (length>16*1024*1024) job.cancel()
        if (!cancelled) chunks.push(chunk)
      })
      child.stdin.on('error',job.cancel)
      child.stdout.on('error',job.cancel)
      child.once('error',()=>resolve(null))
      child.once('close',code=>{
        if (cancelled || code || length<=44) return resolve(null)
        const wave = Buffer.concat(chunks)
        if (wave.toString('ascii',0,4)!=='RIFF' || wave.toString('ascii',36,40)!=='data') return resolve(null)
        // eSpeak streams a provisional length to non-seekable stdout.
        wave.writeUInt32LE(length-8,4)
        wave.writeUInt32LE(length-44,40)
        resolve({audioBase64:wave.toString('base64'),mediaType:'audio/wav'})
      })
      child.stdin.end(text.replaceAll('[[',' ').replaceAll(']]',' '))
    })
  } finally {
    sender.removeListener('destroyed',job.cancel)
    if (jobs.get(sender)===job) jobs.delete(sender)
  }
}
