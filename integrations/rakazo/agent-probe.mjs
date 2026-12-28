// This probe only reads the stream. It has no tool executor or conversation.
const incomplete = { ok: false, code: 'INCOMPLETE', error: 'Incomplete model response' }
const interrupted = { ok: false, code: 'TIMEOUT', error: 'Connection timed out' }

function validCall(block, api) {
  if (block.name !== 'noop' || typeof block.id !== 'string') return false
  const id = (api === 'openai-responses' ? block.id.split('|')[0] : block.id).trim()
  if (!id || id === 'null' || id === 'undefined') return false
  try {
    const args = JSON.parse(block.arguments)
    return args?.value === 'ok' && Object.keys(args).length === 1
  } catch {
    return false
  }
}

export async function checkAgentModel({ llm, provider, model, api, signal, statusOf }) {
  const failure = err => {
    if (signal.aborted) return interrupted
    const status = statusOf(err)
    // Do not copy vendor output, URL, key or request headers into diagnostics.
    if (status === 401 || status === 403) return { ok: false, status, code: 'AUTH', error: 'Check the API key and model access' }
    if (status === 429) return { ok: false, status, code: 'RATE_LIMIT', error: 'Rate limit reached' }
    if (status >= 400 && status <= 599) return { ok: false, status, code: 'REJECTED', error: 'Model request rejected' }
    return { ok: false, code: 'TRANSPORT', error: 'Could not complete the model test' }
  }
  let reply = false
  let count = 0
  let valid = false
  const open = new Set()
  try {
    const stream = llm.stream({
      provider, model, purpose: 'provider-test', signal, maxTokens: 1024,
      messages: [{ role: 'user', content: [{ type: 'text', text: 'Call noop exactly once with value "ok". Do not answer with text.' }] }],
      tools: [{
        name: 'noop', description: 'Check tool call support without taking action.',
        parameters: { type: 'object', properties: { value: { type: 'string' } }, required: ['value'], additionalProperties: false },
      }],
    })
    for await (const part of stream) {
      if (signal.aborted) return interrupted
      if (part.type === 'block-start' && part.blockType === 'tool-call') {
        if (open.has(part.index)) return incomplete
        open.add(part.index)
      }
      if (part.type === 'tool-call-delta' && !open.has(part.index)) return incomplete
      if (part.type === 'block-end' && part.block?.type === 'tool-call') {
        if (!open.delete(part.index)) return incomplete
        count++
        valid = validCall(part.block, api)
      }
      if (part.type === 'block-end' && part.block?.type === 'text' && part.block.text?.trim()) reply = true
      if (part.type !== 'finish') continue
      if (part.reason?.kind === 'error') return failure(part.reason.failure)
      if (open.size || !['tool-calls', 'stop'].includes(part.reason?.kind)) return incomplete
      if (count === 1 && valid) return { ok: true, capability: 'tool' }
      return count || reply ? { ok: true, capability: 'reply' } : incomplete
    }
  } catch (err) {
    return failure(err)
  }
  return signal.aborted ? interrupted : incomplete
}
