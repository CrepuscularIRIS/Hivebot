import test from 'node:test'
import assert from 'node:assert/strict'
import { checkAgentModel } from './agent-probe.mjs'

const start = { type: 'block-start', index: 0, blockType: 'tool-call' }
const done = { type: 'finish', reason: { kind: 'tool-calls' } }
const call = (overrides = {}) => ({ type: 'block-end', index: 0, block: {
  type: 'tool-call', name: 'noop', id: 'a', arguments: '{"value":"ok"}', ...overrides,
} })
function probe(events, options = {}) {
  const llm = {
    async *stream(req) {
      assert.equal(req.provider, 'local')
      assert.equal(req.model, 'second')
      assert.equal(req.purpose, 'provider-test')
      assert.equal(req.messages.length, 1)
      assert.deepEqual(req.tools.map(t => t.name), ['noop'])
      assert.equal(req.maxTokens, 1024)
      yield *events
    },
  }
  return checkAgentModel({ llm, provider: 'local', model: 'second', statusOf: e => e?.status, signal: new AbortController().signal, ...options })
}
test('only a single complete noop with an ID and exact arguments confirms tool support', async () => {
  assert.deepEqual(await probe([start, call(), done]), { ok: true, capability: 'tool' })
  for (const override of [{ name: 'write' }, { arguments: 'invalid' }, { arguments: '{"value":"ok","extra":true}' }, { id: 'undefined' }, { id: '|item' }]) {
    assert.deepEqual(await probe([start, call(override), done], { api: 'openai-responses' }), { ok: true, capability: 'reply' })
  }
  assert.equal((await probe([start, call(), start, call(), done])).capability, 'reply')
  assert.equal((await probe([{ type: 'block-end', block: { type: 'text', text: 'OK' } }, done])).capability, 'reply')
})
test('partial, missing, truncated and malformed streams cannot pass', async () => {
  for (const stream of [[start, done], [start, call()], [done], [call(), done], [start, call(), { type: 'finish', reason: { kind: 'max-tokens' } }], [{type:'tool-call-delta'}, done]]) {
    assert.equal((await probe(stream)).code, 'INCOMPLETE')
  }
  assert.equal((await probe([start, call(), done], {signal: AbortSignal.abort()})).code, 'TIMEOUT')
})
test('never return raw errors, headers or secrets', async () => {
  for (const [status, code] of [[401, 'AUTH'], [403, 'AUTH'], [429, 'RATE_LIMIT'], [503, 'REJECTED'], [0, 'TRANSPORT']]) {
    const failure = { status, message: 'private' }
    for (const result of [
      await probe([{ type: 'finish', reason: { kind: 'error', failure } }]),
      await probe([], { llm: { stream() { throw failure } } }),
    ]) {
      assert.equal(result.code, code)
      assert.ok(!JSON.stringify(result).includes('private'))
    }
  }
})
