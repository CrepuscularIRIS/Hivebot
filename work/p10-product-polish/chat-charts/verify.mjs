import {createRequire} from 'node:module'
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import {readFileSync} from 'node:fs'
import {parsePlot,preparePlot,plotDocument} from '../../../integrations/rakazo/chat-plot.mjs'
import {pageKit} from '../../../integrations/rakazo/page-kit.mjs'

const dir=resolve(process.argv[2])
const api=createRequire(import.meta.url)(resolve(dir,'compiler.cjs'))
const runtime=readFileSync(resolve(dir,'chart.js'),'utf8')
const kit=pageKit(pathToFileURL(dir+'/'))
const charts=api.searchChartCatalog()
assert.ok(charts.length>10)
for(const {spec} of charts)assert.deepEqual(parsePlot(api,JSON.stringify({spec})).spec,JSON.parse(JSON.stringify(spec)))
const catalog=preparePlot(api,{charts:'bar'})
const {spec}=catalog.charts.find(c=>c.spec.title==='Sales by quarter')
assert.deepEqual(spec.data.map(d=>d.sales),[120,185,143,210])
const unsafe='</script><img src="https://chart.invalid/">'
const raw=JSON.stringify({spec:{...spec,title:unsafe}})
const html=plotDocument(api,runtime,raw,'dark')
assert.ok(!html.includes(unsafe))
assert.match(html,/color-scheme:dark/)
assert.match(html,/Content-Security-Policy/i)
assert.match(html,/default-src 'none'/)
assert.match(html,/rakazo-page:height/)
assert.throws(()=>parsePlot(api,JSON.stringify({spec,data:Array(4997).fill(0)})),/5,000/)
assert.throws(()=>parsePlot(api,JSON.stringify({spec:{marks:[{type:'barY',data:Array(5001).fill(1)}]}})),/5,000/)
try{
  const view=await kit.chart(raw,'dark')
  assert.equal(view.document,html)
  const response=await fetch(view.url)
  assert.match(response.headers.get('Content-Security-Policy'),/connect-src 'none'/)
  assert.ok(!(await response.text()).includes(unsafe))
}finally{kit.dispose()}
console.log('PASS chart catalog',charts.length,'examples, nested + mark limits, CSP, inert embedded data, offline viewer')
