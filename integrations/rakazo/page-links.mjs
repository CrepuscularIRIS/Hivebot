// Local shares live only in this DS host. Nothing is published on startup.
import {createServer} from 'node:http'
import {randomBytes} from 'node:crypto'
import {buttonPage} from './page-buttons.mjs'
import {fraction} from './page-content.mjs'

const escape=value=>String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
function documentOf(page){
  const {title,blocks}=page
  const parts=buttonPage(page)
  const body=parts?parts.map(p=>'<p>'+escape(p.label??p.text)+'</p>').join(''):blocks.map(b=>{
    if(b.kind==='text')return '<p>'+escape(b.text)+'</p>'
    const ratio=fraction(b.values)
    return '<section><h2>'+escape(b.title)+'</h2>'+b.values.map(([x,y])=>
      '<div>'+escape(x)+' <b>'+escape(y)+'</b></div><meter min="0" max="100" value="'+ratio(y)+'"></meter>').join('')+'</section>'
  }).join('')
  return '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'+
    '<title>'+escape(title)+'</title><style>:root{color-scheme:light dark}body{font:17px/1.65 system-ui;max-width:44rem;margin:8vh auto;padding:0 6vw;overflow-wrap:anywhere}p{white-space:pre-wrap}b{float:right}meter{width:100%}small{opacity:.66}</style>'+
    '<main><small>DS Bot · Hivebot</small><h1>'+escape(title)+'</h1>'+body+'</main>'
}

export function localLinks(check=()=>{}){
  const links=new Map()
  let server, authority, opening, disposed=false
  const url=id=>links.has(id)?'http://'+authority+links.get(id).path:null
  function serve(req,res){
    res.setHeader('Cache-Control','no-store')
    res.setHeader('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
    res.setHeader('Referrer-Policy','no-referrer')
    res.setHeader('X-Content-Type-Options','nosniff')
    res.setHeader('X-Robots-Tag','noindex, nofollow')
    res.setHeader('Content-Type','text/html; charset=utf-8')
    if(!disposed && req.method==='GET' && req.headers.host===authority && !req.headers.origin){
      for (const link of links.values()) if(req.url===link.path){
        try { check(link.lease) } catch { break }
        return res.end(link.html)
      }
    }
    res.writeHead(404).end()
  }
  return {
    url,
    revoke:id=>links.delete(id),
    async publish(page,lease){
      if(disposed)throw Error('Host closed')
      check(lease)
      if(!opening)opening=new Promise((resolve,reject)=>{
        server=createServer(serve)
        server.once('error',reject)
        server.listen(0,'127.0.0.1',()=>{
          if(disposed){server.close();return reject(Error('Host closed'))}
          authority='127.0.0.1:'+server.address().port
          server.unref()
          resolve()
        })
      }).catch(err=>{opening=null;throw err})
      await opening
      check(lease)
      if(disposed)throw Error('Host closed')
      if(!links.has(page.id)) links.set(page.id,{lease,path:'/p/'+randomBytes(32).toString('base64url'),html:documentOf(page)})
      return url(page.id)
    },
    dispose(){
      disposed=true
      links.clear()
      server?.close()
      server?.closeAllConnections()
    },
  }
}
