// Enumerate the pinned Exact client's direct rpc(...) calls, including multiline
// and generic TypeScript invocations. No upstream code is evaluated.
import {createRequire} from 'node:module'
import {execFileSync} from 'node:child_process'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

const ts=createRequire(import.meta.url)('typescript')
const pin='ed5775f18219387c9f31d97cae4e241a1c96ea2e'
const git=(...args)=>execFileSync('git',['-C',process.argv[2],...args],{encoding:'utf8',maxBuffer:8<<20})
assert.equal(git('rev-parse','HEAD').trim(),pin)
const contract=new Set(readFileSync(new URL('../rakazo/rpc.tsv',import.meta.url),'utf8')
  .trim().split(/\r?\n/).slice(1).map(row=>row.split('\t')[0].replaceAll('.','/')))
assert.equal(contract.size,550)
const paths=git('ls-tree','-r','--name-only',pin,'apps/exact/logic').split('\n').filter(p=>p.endsWith('.ts'))
const uses=new Map()
let calls=0,branches=0
for(const path of paths){
  const src=ts.createSourceFile(path,git('show',pin+':'+path),ts.ScriptTarget.Latest,true)
  assert.equal(src.parseDiagnostics.length,0,path)
  function visit(n){
    if(ts.isCallExpression(n)&&ts.isIdentifier(n.expression)&&n.expression.text==='rpc'){
      const name=n.arguments[1]
      calls++
      let keys
      if(ts.isStringLiteralLike(name))keys=[name.text]
      else if(ts.isConditionalExpression(name)&&ts.isStringLiteralLike(name.whenTrue)&&ts.isStringLiteralLike(name.whenFalse))
        keys=[name.whenTrue.text,name.whenFalse.text]
      else {
        // The only interpolated path at this pin follows an explicit three-way guard.
        assert(path.endsWith('/billing/wallet.ts') && ts.isTemplateExpression(name) &&
          name.head.text==='paymentWallet/' && name.templateSpans.length===1 &&
          name.templateSpans[0].expression.getText()==='action' && !name.templateSpans[0].literal.text)
        assert(src.text.includes('action !== "connect" && action !== "disconnect" && action !== "status"'))
        keys=['connect','disconnect','status'].map(k=>'paymentWallet/'+k)
      }
      if(keys.length>1)branches++
      const pos=src.getLineAndCharacterOfPosition(n.getStart())
      for(const key of keys){
        if(!uses.has(key))uses.set(key,[])
        uses.get(key).push(path.slice('apps/exact/logic/'.length)+':'+(pos.line+1))
      }
    }
    ts.forEachChild(n,visit)
  }
  visit(src)
}
console.log('operation\tpublic contract\tuses\tapps/exact/logic')
for(const key of [...uses.keys()].sort()){
  const found=uses.get(key)
  console.log([key,contract.has(key)?'yes':'no',found.length,found.join(', ')].join('\t'))
}
console.error(paths.length,'TypeScript sources,',uses.size,'entries,',
  calls,'direct calls,',branches,'branched')
