import test from 'node:test'
import assert from 'node:assert/strict'
import {parsePlot,preparePlot} from './chat-plot.mjs'

const lib={supportedPlotNames:()=>({marks:['barY'],transforms:['binX']}),assertPlotDataWithinLimits(){}}
const spec={marks:[{type:'barY',options:{x:'day',y:'sales'}}]}

test('local plot permits data only and keeps DS masks inside valid JSON',()=>{
  const {markdown}=preparePlot(lib,{spec,data:[{day:'secret',sales:12}]},s=>s.replace('secret','[masked]'))
  const [start,raw,end]=markdown.split('\n')
  assert.equal(start,'\x60\x60\x60chart')
  assert.equal(end,'\x60\x60\x60')
  assert.deepEqual(parsePlot(lib,raw),{spec,data:[{day:'[masked]',sales:12}]})
  for(const key of ['path','attach','data_path','userId','home','script'])
    assert.throws(()=>preparePlot(lib,{spec,[key]:true}),/Inline plots only/)
})
test('rejects missing data shape, unbounded strings, unknown marks and transforms',()=>{
  for(const value of [null,{}, {spec,data:1}, {spec:{marks:[]}},
    {spec:{marks:Array(41).fill(spec.marks[0])}}, {spec:{marks:[{type:'constructor'}]}},
    {spec:{marks:[{type:'barY',transform:{name:'bad'}}]}}])
    assert.throws(()=>parsePlot(lib,JSON.stringify(value)))
  assert.throws(()=>parsePlot(lib,' '.repeat(200001)),/200,000/)
})
