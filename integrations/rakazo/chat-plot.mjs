// The reply itself stores the chart. No side database, path access or remote artifacts.
const object=x=>x!==null && typeof x==='object' && !Array.isArray(x)
export const plotSpec={
  name:'render_plot',
  description:'Prepare a local interactive chart for this conversation. Use charts to find examples, or supply a JSON spec (marks, title, optional data) and inline data. Include the returned markdown verbatim in your final answer to display it. No file or URL inputs, no PNG writes.',
  parameters:{
    charts:{type:'string',description:'Search the chart catalog, e.g. scatter or bar'},
    help:{type:'boolean',description:'Show supported marks and transforms'},
    spec:{type:'object',additionalProperties:true,description:'Observable Plot JSON, e.g. {"title":"Sales","marks":[{"type":"barY","options":{"x":"day","y":"sales"}}]}'},
    data:{type:'array',items:{type:'object',additionalProperties:true},description:'Rows for the chart, e.g. [{"day":"Mon","sales":20}]'},
  }
}

export function parsePlot(lib,raw){
  if(typeof raw!=='string'||raw.length>200000)throw Error('Chart exceeds 200,000 characters.')
  const {spec,data}=JSON.parse(raw)
  if(!object(spec)||!Array.isArray(spec.marks)||!spec.marks.length||spec.marks.length>40)
    throw Error('Supply 1–40 marks.')
  if(spec.title!==undefined&&(typeof spec.title!=='string'||spec.title.length>240))
    throw Error('Use a short chart title.')
  const {marks,transforms}=lib.supportedPlotNames()
  for(const m of spec.marks){
    if(!marks.includes(m?.type)||(m.transform&&!transforms.includes(m.transform.name)))
      throw Error('Unknown mark or transform. See help.')
  }
  for(const rows of [data,spec.data,...spec.marks.map(m=>m.data)])
    if(rows!==undefined&&!Array.isArray(rows))throw Error('Expected an array of rows.')
  lib.assertPlotDataWithinLimits(spec,data)
  return {spec,data}
}

export function preparePlot(lib,args,mask){
  if(Object.keys(args).some(key=>!Object.hasOwn(plotSpec.parameters,key)))throw Error('Inline plots only.')
  if(typeof args.charts==='string')return {charts:lib.searchChartCatalog(args.charts).slice(0,4)}
  if(args.help===true||!args.spec)return {...lib.supportedPlotNames(),usage:plotSpec.description}
  const raw=JSON.stringify({spec:args.spec,data:args.data},(_,v)=>typeof v==='string'?mask(v):v)
  parsePlot(lib,raw)
  return {markdown:'\x60\x60\x60chart\n'+raw+'\n\x60\x60\x60'}
}

// Report only success or failure via the upstream viewer's numeric height channel.
// All plot code stays inside the frame. JSON escaping and CSP come from Rakazo.
export function plotDocument(lib,source,raw,theme){
  const payload=parsePlot(lib,raw)
  const runtime=source+'\n;(()=>{const el=document.getElementById("plot");let last;'+
    'const check=()=>{const ready=el.hasAttribute("role")?0:el.querySelector("svg")?1:null;'+
    'if(ready!==null&&last!==ready){last=ready;parent.postMessage({type:"rakazo-page:height",height:ready},"*")}};'+
    'new MutationObserver(check).observe(el,{childList:true,attributes:true});check()})();'
  return lib.chartViewerDocument(runtime,payload,theme==='dark'?'dark':'light')
}
