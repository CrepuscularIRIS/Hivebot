// NODE_PATH=<directory containing typescript> node contracts.cjs <Rakazo checkout>
const fs = require('node:fs'), path = require('node:path'), ts = require('typescript')
const root = path.resolve(process.argv[2], 'packages/contracts/src')
const cache = new Map(), rows = []
function load(file) {
  if (cache.has(file)) return cache.get(file)
  const src = ts.createSourceFile(file, fs.readFileSync(file,'utf8'), ts.ScriptTarget.Latest,true)
  const refs = new Map()
  cache.set(file,refs)
  for (const stmt of src.statements) {
    if (ts.isVariableStatement(stmt)) {
      for (const d of stmt.declarationList.declarations) refs.set(d.name.text,()=>d.initializer)
    }
    if(ts.isImportDeclaration(stmt) && stmt.moduleSpecifier.text.startsWith('.')) {
      for(const e of stmt.importClause?.namedBindings?.elements ?? []) refs.set(e.name.text,()=>
        load(path.resolve(path.dirname(file),stmt.moduleSpecifier.text.replace(/\.js$/,'.ts'))).get((e.propertyName??e.name).text)())
    }
  }
  return refs
}
function visit(node, names=[]) {
  const file=node.getSourceFile()
  if(ts.isIdentifier(node)) return visit(load(file.fileName).get(node.text)(),names)
  if(ts.isAsExpression(node)||ts.isSatisfiesExpression(node)) return visit(node.expression,names)
  if(ts.isObjectLiteralExpression(node)) {
    for(const p of node.properties) {
      if(ts.isSpreadAssignment(p)) visit(p.expression,names)
      else visit(p.initializer??p.name,[...names,p.name.text])
    }
    return
  }
  if(!ts.isCallExpression(node)) throw Error(names.join('.'))
  rows.push([names.join('.'),path.relative(root,file.fileName)+':'+(file.getLineAndCharacterOfPosition(node.getStart()).line+1)])
}
visit(load(path.join(root,'rpc/app-contract.ts')).get('appContract')())
if(new Set(rows.map(r=>r[0])).size!==rows.length) throw Error('duplicate operation')
fs.writeFileSync(path.join(__dirname,'rpc.tsv'),'operation\tpackages/contracts/src\n'+rows.sort().map(r=>r.join('\t')+'\n').join(''))
console.log(rows.length,'declared procedures')
