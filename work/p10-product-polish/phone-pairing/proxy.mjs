// Terminate TLS only in the disposable network namespace. No external route.
import {createServer} from 'node:tls'
import {connect} from 'node:net'
import {readFileSync} from 'node:fs'

const server=createServer({cert:readFileSync(process.argv[2]),key:readFileSync(process.argv[3])},socket=>{
  const local=connect({host:'127.0.0.1',port:8789})
  socket.on('error',()=>local.destroy())
  local.on('error',()=>socket.destroy())
  socket.pipe(local).pipe(socket)
})
server.listen(0,'127.0.0.1',()=>console.log(server.address().port))
