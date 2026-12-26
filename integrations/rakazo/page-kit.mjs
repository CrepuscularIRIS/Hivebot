// The loopback listener serves the empty page shell and an isolated, immutable
// diagram renderer. Neither HTTP response contains conversation data.
import {fileURLToPath} from 'node:url'
import {createRequire} from 'node:module'
import {readFileSync} from 'node:fs'
import {createHash,randomBytes} from 'node:crypto'
import {createServer} from 'node:http'
import {plotDocument,preparePlot} from './chat-plot.mjs'
import {collections} from './collections.mjs'
import {buttonPage} from './page-buttons.mjs'
import {snapshot,maxBytes} from './page-content.mjs'

const assets=new URL('./upstream/page-kit/',import.meta.url)
const require=createRequire(import.meta.url)
const get=(base,name)=>readFileSync(new URL(name,base),'utf8')
export const isKit=page=>page.blocks?.length===1 && page.blocks[0]?.kit===true &&
  page.blocks[0].kind==='text'

export function mergeState(api,stored,values){
  const next=api.pageStateRequest({type:'rakazo-page:state',values})
  if(!next)throw Error('Page state is invalid or larger than 64 KB.')
  let prior=[]
  try{
    const entries=JSON.parse(stored)
    if(Array.isArray(entries) && api.PageStateSchema.safeParse(Object.fromEntries(entries)).success)
      prior=entries.filter(([key])=>!Object.hasOwn(next,key))
  }catch{} // A damaged local row cannot supply trusted values.
  const incoming=Object.entries(next)
  while(prior.length && (prior.length+incoming.length>100 ||
        api.pageStateBytes(Object.fromEntries([...prior,...incoming]))>65536))prior.shift()
  const merged=[...prior,...incoming]
  api.PageStateSchema.parse(Object.fromEntries(merged))
  return JSON.stringify(merged)
}

const select=(db,id)=>db.prepare('SELECT entries FROM kit_reader WHERE page=?').get(id)?.entries??'[]'
export const readerSchema='CREATE TABLE IF NOT EXISTS kit_reader (page TEXT PRIMARY KEY REFERENCES pages ON DELETE CASCADE, entries TEXT NOT NULL);'

function themeCss(palette){
  // Only opaque hex values from the host theme. Never interpolate page CSS.
  const rules=[]
  for(const name of ['background','foreground','rk-accent','rk-fill','rk-secondary','rk-line','rk-primary','rk-primary-ink']){
    const value=palette?.[name]
    if(typeof value==='string'&&/^#[0-9a-f]{6}$/i.test(value))rules.push('--'+name+':'+value)
  }
  return '<style>:root[data-theme]{'+rules.join(';')+';--rk-primary-hover:color-mix(in srgb,var(--rk-primary) 90%,var(--background));--rk-font:system-ui,sans-serif;font-size:14px;scrollbar-width:thin}'+
    'body .rk-header:has(>.rk-title:empty:only-child){display:none}body .rk-page{padding:18px;gap:14px}body .rk-button{border-radius:10px}'+
    '@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}</style>'
}

export function pageKit(base=assets){
  let api,runtime,records,server,opening,closed=false
  const lib=()=>api??=require(fileURLToPath(new URL('compiler.cjs',base)))
  const lists=collections(lib)
  const path='/viewer/'+randomBytes(24).toString('base64url')
  const diagramPath=path+'/diagram'
  let renderer
  async function diagram(){
    if(!renderer){
      const {diagramIntegrity}=await import(new URL('markdown-flow.mjs',base))
      const html=get(base,'renderer.html')
      if('sha256-'+createHash('sha256').update(html).digest('base64')!==diagramIntegrity)
        throw Error('Invalid diagram bundle')
      const hash=html.match(/script-src '(sha256-[a-zA-Z0-9+/]{43}=)'/)?.[1]
      if(!hash)throw Error('Missing diagram script hash')
      renderer={html,hash}
    }
    return {url:await shell()+'/diagram'}
  }
  async function shell(){
    if(closed)throw Error('Host closed')
    if(!opening)opening=new Promise((resolve,reject)=>{
      const html=get(base,'html-viewer.html')
      let authority
      server=createServer((req,res)=>{
        res.setHeader('Cache-Control','no-store')
        res.setHeader('Referrer-Policy','no-referrer')
        res.setHeader('X-Content-Type-Options','nosniff')
        res.setHeader('X-DNS-Prefetch-Control','off')
        res.setHeader('Content-Security-Policy',"sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-src about:; img-src data:; media-src data: blob:; font-src data:; connect-src 'none'; worker-src 'none'; form-action 'none'; base-uri 'none'")
        const drawing=renderer&&req.url===diagramPath
        if(closed||req.method!=='GET'||req.headers.host!==authority||(!drawing&&req.url!==path)||req.headers['sec-fetch-dest']!=='iframe'){
          res.writeHead(404).end()
          return
        }
        res.setHeader('Content-Type','text/html; charset=utf-8')
        if(drawing){
          res.setHeader('Content-Security-Policy',"sandbox allow-scripts; default-src 'none'; script-src '"+renderer.hash+"'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; worker-src 'none'; form-action 'none'; base-uri 'none'")
          res.end(renderer.html)
        }else res.end(html)
      })
      server.once('error',reject)
      server.listen(0,'127.0.0.1',()=>{
        if(closed){server.close();reject(Error('Host closed'));return}
        server.unref()
        authority='127.0.0.1:'+server.address().port
        resolve('http://'+authority+path)
      })
    }).catch(err=>{opening=null;throw err})
    return opening
  }
  return {
    lists,
    // Same isolated, opaque-origin viewer for an explicitly enabled HTML attachment.
    attachmentViewer:shell,
    diagram,
    preparePlot:(args,mask)=>preparePlot(lib(),args,mask),
    async chart(raw,theme){
      const document=plotDocument(lib(),get(base,'chart.js'),raw,theme)
      return {url:await shell(),document}
    },
    parse(text){
      if(typeof text!=='string'||!/\bexport\s+default\b/.test(text) ||
         !/^\s*(?:\/\*|\/\/|import\b|export\b|const\b|function\b|let\b)/.test(text))return snapshot(text)
      if(Buffer.byteLength(text)>maxBytes)throw Error('Page is too large.')
      const blocks=[{kind:'text',text:text.trim()}]
      if(buttonPage({botId:'native',blocks}))return {blocks}
      const result=lib().checkPageSource(text)
      if(!result.ok)throw Error('Page Kit: '+result.errors.slice(0,3).join(' ').slice(0,640))
      blocks[0].kit=true
      return {blocks}
    },
    routineId:id=>lib().pageRoutineActionRequest({type:'rakazo-page:run-routine',id}),
    canAsk(page,req){
      if(!page.botId||!isKit(page)||page.selected!==page.version)return false
      const validated=lib().checkPageSource(page.text)
      return validated.ok&&validated.abilities.includes('ask')&&
        !!lib().pageAskRequest({type:'rakazo-page:ask',id:req.frameQuestion,text:req.text})
    },
    async frame(db,page,req){
      if(!isKit(page)||page.version!==req.expected)throw Error('Page changed. Reopen it.')
      const checked=lib().checkPageSource(page.text)
      if(!checked.ok)throw Error('Cannot display this version of the page.')
      const latest=page.version===page.selected
      const ask=!!page.botId && latest && checked.abilities.includes('ask')
      const runRoutine=!!page.botId&&!page.groupId&&!page.shared&&!page.managed&&latest
      const theme=req.theme==='dark'?'dark':'light'
      let state
      const access=lists.prepare(db,page)
      if(latest && !page.managed){
        state={}
        try{
          const saved=Object.fromEntries(JSON.parse(select(db,page.id)))
          if(lib().PageStateSchema.safeParse(saved).success)state=saved
        }catch{}
      }
      const script=page.managed?(records??=get(base,'records.js')):(runtime??=get(base,'runtime.js'))
      const html=lib().pageViewerDocument({runtime:script,code:checked.code,theme,state,ask,runRoutine,lists:!!access.ticket,reply:latest&&!!page.botId,
        lang:req.lang==='zh'?'zh':'en',errorTitle:req.lang==='zh'?'页面无法运行':'Page could not run'})
      const guard='<meta name="referrer" content="no-referrer">'+
        '<script>addEventListener("submit",e=>e.preventDefault(),true);addEventListener("click",e=>{const a=e.target.closest?.("a[href]");if(a&&!a.getAttribute("href").startsWith("#"))e.preventDefault()},true)</script>'
      return {...access,url:await shell(),ask,runRoutine,document:guard+html.replace('<html','<html lang="'+(req.lang==='zh'?'zh':'en')+'"').replace('</head>',()=>themeCss(req.palette)+'</head>')}
    },
    save(db,page,req,check){
      if(!isKit(page)||page.version!==req.expected||page.selected!==page.version)
        throw Error('Page changed. Reopen it.')
      db.exec('BEGIN IMMEDIATE')
      try{
        if(db.prepare('SELECT version FROM pages WHERE id=?').get(page.id)?.version!==req.expected)
          throw Error('Page changed. Reopen it.')
        const entries=mergeState(lib(),select(db,page.id),req.values)
        db.prepare('INSERT OR REPLACE INTO kit_reader VALUES (?,?)').run(page.id,entries)
        check()
        db.exec('COMMIT')
        return true
      }catch(error){db.exec('ROLLBACK');throw error}
    },
    dispose(){closed=true;lists.dispose();server?.close();server?.closeAllConnections()}
  }
}
