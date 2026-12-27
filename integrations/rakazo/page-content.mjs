// Private page snapshots are data, never executable HTML, JSX or renderer callbacks.
export const maxBytes=256*1024
export function pageTitle(value) {
  if (typeof value!=='string') throw Error('Invalid page title')
  const title=value.replace(/[\p{Cc}\u2028\u2029\s]+/gu,' ').trim()
  if (!title || Array.from(title).length>200) throw Error('Use a title of 1–200 characters.')
  return title
}

function plain(text){
  return text.replace(/!?\[([^\]\n]{0,2048})\]\([^\n)]*\)/g,'$1')
    .replace(/^\s{0,3}#{1,6}\s+/,'').replace(/(\x60+|\*\*|__|\x7e\x7e)(.+?)\1/g,'$2')
}

function chart(raw){
  // A portable bar chart. Keep only the columns the plotted marks actually use.
  try {
    const {spec,data}=JSON.parse(raw)
    const [mark]=spec.marks
    if (spec.marks.length!==1 || mark.type!=='barY' || !Array.isArray(data) || !data.length || data.length>500) return
    const {x,y}=mark.options
    if (typeof x!=='string'||typeof y!=='string') return
    const values=data.map(row=>{
      if (!Object.hasOwn(row,x)||!Object.hasOwn(row,y)||!['string','number'].includes(typeof row[x])
          ||!Number.isFinite(row[y])) throw Error()
      return [String(row[x]),row[y]]
    })
    return {kind:'chart',title:typeof spec.title==='string'?spec.title:'',values}
  } catch {return}
}

export function snapshot(input){
  if(typeof input!=='string'||!input.trim()) throw Error('No text or chart in this reply.')
  if(Buffer.byteLength(input)>maxBytes) throw Error('Page is too large.')
  const blocks=[]
  let offset=0
  const add=text=>{
    if(!text.trim()) return
    // A snapshot gives no access to the linked private pages or workspace.
    blocks.push({kind:'text',text:text.replace(/!?\[([^\]\n]{0,2048})\]\((?:page:|file:|workspace:|attachment:|\/)[^)\n]*\)/gi,'$1').trim()})
  }
  for(const m of input.matchAll(/^\x60{3}chart[ \t]*\r?\n([\s\S]*?)^\x60{3}[ \t]*\r?$/gm)){
    const plot=chart(m[1])
    if (!plot) continue
    add(input.slice(offset,m.index))
    blocks.push(plot)
    offset=m.index+m[0].length
  }
  add(input.slice(offset))
  if(!blocks.length || Buffer.byteLength(JSON.stringify(blocks))>maxBytes) throw Error('Page is too large.')
  const label=blocks.find(b=>b.kind==='chart')?.title || blocks.find(b=>b.kind==='text')?.text.split('\n')[0] || ''
  return {title:pageTitle(Array.from(plain(label)).slice(0,80).join('').trim()||'Reply'),blocks}
}

export function editable(blocks){
  return blocks.map(b=>b.kind==='text'?b.text:
    '\x60\x60\x60chart\n'+JSON.stringify({spec:{title:b.title,marks:[{type:'barY',options:{x:'label',y:'value'}}]},
      data:b.values.map(([label,value])=>({label,value}))},null,2)+'\n\x60\x60\x60').join('\n\n')
}

export const fraction=(values)=> {
  const max=Math.max(1,...values.map(x=>Math.abs(x[1])))
  return value=>100*Math.abs(value)/max
}
