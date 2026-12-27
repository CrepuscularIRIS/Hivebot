import {test} from 'node:test'
import assert from 'node:assert/strict'
import {splitConnectorCommand as split} from './connector-command.mjs'

test('displayed MCP example uses an argv array',()=>{
  assert.deepEqual(split('  npx -y some-mcp  '),{command:'npx',args:['-y','some-mcp']})
  assert.deepEqual(split('"/opt/Field Notes/bin" --name="Spring study" ""'),{
    command:'/opt/Field Notes/bin',args:['--name=Spring study','']})
})
test('Windows path, quoted literals and no expansion',()=>{
  assert.deepEqual(split(String.raw`"C:\Program Files\Example" '$HOME' "a&b" 数据\ 目录`),{
    command:'C:\\Program Files\\Example',args:['$HOME','a&b','数据 目录']})
})
test('reject incomplete commands, shell operators, redirects and line breaks',()=>{
  for (const input of ['','"" arg','x "bad','x | y','x && y','x; y','x > a','x\ny','A=b x','-h'])
    assert.equal(split(input),null)
})
