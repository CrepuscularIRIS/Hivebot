// Run on the same pinned compiled helpers that ship in the desktop bundle.
import assert from 'node:assert/strict'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'

const k=await import(pathToFileURL(resolve(process.argv[2],'table-utils.mjs')))
const {extractTable,nextSort,sortRows,columnSortLabel,tableToCsv,tableToTsv}=k
const row=(tag,cells)=>({tagName:'tr',children:cells.map(value=>({
  tagName:tag,children:typeof value==='string'?[{type:'text',value}]:value,
}))})
const table=(cols,rows)=>extractTable({tagName:'table',children:[
  {tagName:'thead',children:[row('th',cols)]},{tagName:'tbody',children:rows.map(r=>row('td',r))},
]})
assert.equal(extractTable({}),null)
const data=Array.from({length:12},(_,i)=>['item-'+String(i+1).padStart(2,'0'),String(i*7%13)])
const src=table(['Item','Qty'],data)
const asc=nextSort(null,1),desc=nextSort(asc,1)
const sorted=sortRows(src.rows,desc.column,desc.direction,'en')
assert.equal(sortRows(src.rows,1,asc.direction)[0][0],'item-01')
assert.equal(sorted[0][0],'item-12')
assert.deepEqual(sorted.map(r=>Number(r[1])),[12,11,10,9,8,7,5,4,3,2,1,0])
assert.equal(nextSort(desc,1),null)
assert.equal(nextSort(desc,0).direction,'asc')
assert.deepEqual(src.rows,data)
assert.deepEqual([...src.numericColumns],[1])
const extra=table(src.columns,[...data,['item-13','6']])
assert.equal(extra.schemaKey,src.schemaKey)
assert.notEqual(extra.dataSignature,src.dataSignature)
assert.notEqual(table(['Item','Score'],data).schemaKey,src.schemaKey)
assert.equal(extra.rowKeys.get(extra.rows[0]),src.rowKeys.get(sorted.at(-1)))
console.log('PASS Rakazo 12-row fixture, sort cycle, switch, schema and streamed row keys')

const labels=['','Qty','Qty','column 1']
assert.equal(new Set(labels.map((_,i)=>columnSortLabel(labels,i))).size,4)
const rtl=table(['שם','כמות'],[['תפוח','5'],['תפוח','5']])
assert.equal(rtl.direction,'rtl')
assert.equal(new Set(rtl.rowKeys.values()).size,2)
const html=table(['A'],[[[{tagName:'img',properties:{alt:'abc'}},{tagName:'br'},{type:'raw',value:'<img alt="xyz">'}]]])
assert.deepEqual(html.rows,[['abc xyz']])
const mixed=[['$1,200.00'],[''],['(9)'],['−3'],['10%'],['amount2'],['amount1']]
assert.deepEqual(sortRows(mixed,0,'asc').flat(),['(9)','−3','10%','$1,200.00','amount1','amount2',''])
console.log('PASS duplicate titles and rows, RTL, text alternatives, numeric, natural and blank ordering')
const raw=['=3+4','+A','−5','  @abc','-2.5%','-','a,b','a"b','a\tb','c\nd']
const csv=tableToCsv(raw,[raw]).split('\n')
assert.equal(csv[0],"'=3+4,'+A,−5,'  @abc,-2.5%,-,\"a,b\",\"a\"\"b\",a\tb,\"c")
assert.equal(csv[1],'d"')
assert.deepEqual(csv.slice(2),csv.slice(0,2))
assert.equal(tableToTsv(['a','b'],[['=4','z\td\nb']]),"a\tb\n'=4\tz d b")
console.log('PASS spreadsheet quoting, formula protection in headers and rows, TSV single-line cells')
