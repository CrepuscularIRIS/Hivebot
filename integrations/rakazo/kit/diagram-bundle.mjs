// Build a local, immutable measuring frame. No user source enters its HTML.
import {build} from 'esbuild'
import {createHash} from 'node:crypto'
import {readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const hash=text=>createHash('sha256').update(text).digest('base64')
const read=name=>readFileSync('packages/chat-ui/src/'+name,'utf8')

export async function diagramBundle(common,file,extract){
  const mermaid=JSON.parse(readFileSync('node_modules/mermaid/package.json','utf8'))
  assert.equal(mermaid.version,'11.17.2')
  // Reuse the upstream serial queue, config, cleanup, timeout and bounded LRU.
  // Appearance is a JSON snapshot of DS-Bot colours, also part of the cache key.
  const renderer=extract(read('mermaid.web.ts'),'type Mermaid =','function readAppearance()')
  const configure='chatMermaidConfig(webTokensForAppearance(appearance), appearance)'
  assert.equal(renderer.split(configure).length,2)
  const result=await build({...common,write:false,format:'iife',platform:'browser',target:'es2022',
    stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
      "import {chatMermaidConfig} from './packages/chat-ui/src/mermaid.ts'",
      renderer.replace(configure,'chatMermaidConfig(JSON.parse(appearance).colors, JSON.parse(appearance).mode)'),
      `window.addEventListener('message', event=>{
        if(event.source!==window.parent||!event.ports[0])return
        const port=event.ports[0]
        const {source,theme}=event.data
        renderMermaidSvg(source,JSON.stringify(theme))
          .then(svg=>port.postMessage(svg),()=>port.postMessage(null))
          .finally(()=>port.close())
      })
      window.parent.postMessage('hivebot:diagram-ready','*')`
    ].join('\n')}})
  const script=result.outputFiles[0].text
  assert.doesNotMatch(script,/<\/script/i)
  const policy="default-src 'none'; base-uri 'none'; form-action 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'sha256-"+hash(script)+"'"
  const frame='<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="'+policy+'"><body><script>'+script+'</script>'
  writeFileSync(file('renderer.html'),frame)

  // DS-Bot shows each link label as written. Count the same visible text and
  // skip Rakazo's URL shortening before running its block direction pass.
  const web=read('markdown.web.tsx')
  const walk=extract(web,'function directionText(', 'function CopyButton(')
  const loop='for (const child of node.children ?? []) walk(child, tag);'
  assert.equal(walk.split(loop).length,2)
  const link=extract(walk,'  if (node.tagName === "a") {','  return (node.children')
  const prose=read('markdown.ts')
  assert.ok(prose.includes('export function isProseFence('))
  const closure=extract(web,'    const start = node?.position?.start?.offset;', '  }\n  return <MermaidDiagram')
  assert.equal(closure.split('return codeBlock;').length,2)
  await build({...common,format:'esm',platform:'browser',target:'es2020',outfile:file('markdown-flow.mjs'),
    stdin:{resolveDir:process.cwd(),loader:'ts',contents:[
      "import {majorityDirection,isRtlText} from './packages/chat-ui/src/text-direction.ts'",
      "export {majorityDirection}",
      "export * from './packages/chat-ui/src/mermaid.ts'",
      'export const diagramIntegrity="sha256-'+hash(frame)+'"',
      prose.slice(prose.indexOf('export function isProseFence(')),
      // Vite rewrites :dir into :lang in this client. Compute the direction
      // of the opening block from its actual text, not the interface locale.
      walk.replace(link,'').replace(loop,`for (const child of node.children ?? []) {
        walk(child, tag);
        if(child.properties?.['data-direction-source']==='text'){
          child.properties['data-flow']=child.properties.dir==='rtl'||isRtlText(directionText(child))?'rtl':'ltr'
        }
      }`),
      'export const applyDirections=setMarkdownDirection()',
      'export function closedFence(node,streamingSource){',
      closure.replace('return codeBlock;','return false;'),
      'return true;}'
    ].join('\n')}})
  return result
}
