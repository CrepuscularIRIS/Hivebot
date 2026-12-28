// Execute only against the reviewed upstream parser from both pinned checkouts.
import {execFileSync} from 'node:child_process'
import {pathToFileURL} from 'node:url'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
import {recipientList} from '../../../integrations/rakazo/mail-addresses.mjs'

const inputs=[
  'Jane Doe <jane@example.com>, "Smith, Bo" <bo@example.com>',
  'sam@example.com ana@example.com',
  String.raw`"Team \"East, West\"" <team@example.com>, next@example.com`,
  '读者 <hello@example.test>;one@example.test two@example.test',
  'first@example.test ; second@example.test',
]
for(const [i,commit] of ['ed5775f18219387c9f31d97cae4e241a1c96ea2e','e1279b9c01873a980600914832028f3fe4a47850'].entries()){
  const cwd=process.argv[i+2]
  assert.equal(execFileSync('git',['rev-parse','HEAD'],{cwd,encoding:'utf8'}).trim(),commit)
  const path='apps/web/src/pages/space/mail/recipient-input.ts'
  execFileSync('git',['diff','--exit-code','HEAD','--',path],{cwd})
  const {parseRecipientInput}=await import(pathToFileURL(resolve(cwd,path)))
  for(const input of inputs)assert.deepEqual(recipientList(input,'').to,parseRecipientInput(input))
  console.log('PASS',commit,inputs.length,'recipient examples')
  const ambiguous='first@example.test Name <second@example.test>'
  assert.deepEqual(parseRecipientInput(ambiguous),['second@example.test'])
  assert.deepEqual(recipientList(ambiguous,''),{error:'address'})
  console.log('PASS ambiguous mixed entry requires correction instead of dropping a recipient')
}
