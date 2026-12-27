// Local desktop lifecycle. No renderer IPC, external URLs or model input.
import { closeSync, constants, fstatSync, lstatSync, openSync, readFileSync, realpathSync,
  renameSync, unlinkSync, writeFileSync } from 'node:fs'
import { createServer } from 'node:net'
import { release } from 'node:os'
import { basename, dirname, join } from 'node:path'
import { randomUUID } from 'node:crypto'

const unexpected = new Set(['crashed','oom','abnormal-exit','integrity-failure','launch-failed'])

function privateDirectory(dir) {
  const stat = lstatSync(dir)
  return stat.isDirectory() && realpathSync(dir) === dir &&
    stat.uid === process.getuid() && !(stat.mode & 0o022)
}

function matches(file, expected) {
  let fd
  try {
    fd = openSync(file, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK)
    const stat = fstatSync(fd)
    if (!stat.isFile() || stat.uid !== process.getuid() || stat.size > 1024 || stat.nlink !== 1) return false
    return readFileSync(fd,'utf8') === expected
  } catch { return false }
  finally { if (fd !== undefined) closeSync(fd) }
}

function record(file, data) {
  const tmp = file + '.' + randomUUID()
  let fd
  try {
    const prior = lstatSync(file,{throwIfNoEntry:false})
    if (prior && (!prior.isFile() || prior.uid !== process.getuid() || prior.nlink !== 1)) return false
    fd = openSync(tmp, 'wx', 0o600)
    writeFileSync(fd, data)
    renameSync(tmp, file)
    return true
  } catch { return false }
  finally {
    if (fd !== undefined) {
      closeSync(fd)
      try { unlinkSync(tmp) } catch {}
    }
  }
}

// A replacement of the WSL kit can retain the same upstream app version.
// The installed build directory changes on each activation of a fresh build.
export function guardGraphics(app, {now=()=>performance.now(), kernel=release(),
    build=basename(dirname(process.execPath)), fatal=process.env.HIVE_GPU_RECOVERED==='1'} = {}) {
  delete process.env.HIVE_GPU_RECOVERED
  const dir = app.getPath('userData')
  const file = join(dir,'hivebot-gpu.json')
  const stamp = JSON.stringify({version:app.getVersion(),electron:process.versions.electron,kernel,build})
  let trusted = false
  try { trusted = privateDirectory(dir) } catch { /* New profile. */ }
  if (fatal || (trusted && matches(file,stamp))) {
    app.disableHardwareAcceleration()
    console.warn('Hivebot: using software rendering after repeated GPU failures.')
    if (fatal && trusted) record(file,stamp)
    return true
  }
  let recent = []
  function gone(_event, details) {
    if (details?.type !== 'GPU' || !unexpected.has(details.reason)) return
    const time = now()
    recent = recent.slice(-2).filter(t=>time-t<=15000)
    recent.push(time)
    if (recent.length !== 3) return
    try {
      if (!privateDirectory(dir) || !record(file,stamp)) return
      app.off('child-process-gone',gone)
      console.warn('Hivebot: restarting this build will use software rendering.')
    } catch { /* Recovery metadata must never interrupt the current session. */ }
  }
  app.on('child-process-gone',gone)
  return false
}

// Only the managed primary, already holding the launcher lock, owns this endpoint.
// Window activation takes no data. A separate socket accepts bounded local navigation only.
export function listenForOpen(base, activate, link=false) {
  if (!base || !['team','preview'].includes(basename(base))) return
  const dir = join(dirname(base),'.hive-spaces-'+basename(base))
  const path = join(dir,link?'link.sock':'open.sock')
  try {
    if (Buffer.byteLength(path)>106 || !privateDirectory(dir) || (lstatSync(dir).mode & 0o077)) return
    const prior = lstatSync(path,{throwIfNoEntry:false})
    if (prior) {
      if (!prior.isSocket() || prior.uid !== process.getuid()) return
      unlinkSync(path)
    }
    const server = createServer({allowHalfOpen:true},socket=>{
      socket.on('error',()=>{})
      socket.setTimeout(1000,()=>socket.destroy())
      if(link){
        let input=''
        socket.setEncoding('utf8')
        const limit=setTimeout(()=>socket.destroy(),1500)
        socket.once('close',()=>clearTimeout(limit))
        socket.on('data',chunk=>{
          if(input.length+chunk.length>384)socket.destroy()
          else input+=chunk
        })
        socket.once('end',()=>{
          if(socket.destroyed || !input)return socket.destroy()
          try{socket.end(activate(input)?'shown':'busy')}catch{socket.destroy()}
        })
        return
      }
      try { socket.end(activate() ? 'shown' : 'closing') }
      catch { socket.destroy() }
    })
    server.on('error',()=>console.warn('Hivebot: could not register window activation.'))
    server.listen(path)
    server.unref()
    return server
  } catch { return undefined }
}
