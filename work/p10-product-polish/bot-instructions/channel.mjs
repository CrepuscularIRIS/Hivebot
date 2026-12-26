// Installed DS-Bot dispatcher with in-memory services. Never loads a user profile.
import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const { install, INLINE_CHANNEL_ROUTES } = await import(pathToFileURL(resolve(process.argv[2], 'channel.js')))
const endpoint = 'bot-instructions'
function fixture(desktop) {
  process.env.DS_BOT_APP = desktop ? '1' : '0'
  let phone
  const calls = []
  const rt = {
    ctx: { on() {}, effect() {} }, state: { bots: {}, rooms: {}, agents: {} }, refresh: async () => {}, load: async () => {},
    phoneServe(fn) { phone = fn }, readOnly: () => undefined,
    async reviseInstructions(body) { calls.push(body); return { versions: [] } },
  }
  install(rt)
  return { rt, phone, calls }
}
const { rt, phone, calls } = fixture(true)
for (const action of ['read', 'edit', 'restore', 'undo']) {
  const body = { id: 'nova', action }
  assert.equal((await phone(endpoint, body)).error.code, 'bot/refused')
  assert.equal((await rt.channelCall(endpoint, body, null, { validatePageAsk() {} })).error.code, 'bot/refused')
  assert.equal((await fixture(false).rt.channelCall(endpoint, body)).error.code, 'bot/refused')
}
assert.equal((await phone('update-bot', { id: 'nova', description: 'profile' })).error.code, 'bot/refused')
rt.readOnly = () => 'Read only'
assert.equal((await rt.channelCall(endpoint, { action: 'edit' })).error.code, 'bot/read-only')
assert.equal(calls.length, 0)
rt.readOnly = () => undefined
assert.ok((await rt.channelCall(endpoint, { action: 'read' })).ok)
assert.equal(calls.length, 1)
console.log('PASS installed dispatcher: phone, page, non-desktop, read-only rejected; desktop reached service')
assert.ok(INLINE_CHANNEL_ROUTES.includes(endpoint))
assert.throws(() => rt.registerChannelRoutes('other', { [endpoint]: { handler() {} } }), /inline channel/)
console.log('PASS instruction route reserved against duplicate registration')
