// The local MCP transport accepts one executable and an argv array. No shell evaluation.
export function splitConnectorCommand(input) {
  if (typeof input !== 'string' || /[\x00-\x08\x0a-\x1f\x7f]/.test(input)) return null
  const parts = []
  let quote = '', word = '', started = false
  for (let i = 0; i < input.length; i++) {
    const ch = input[i]
    if (!quote && /\s/.test(ch)) {
      if (started) parts.push(word)
      started = false
      word = ''
      continue
    }
    started = true
    if (ch === quote) {
      quote = ''
    } else if (!quote && (ch === '"' || ch === "'")) {
      quote = ch
    } else if (ch === '\\' && quote !== "'" &&
        (input[i+1] === '"' || (!quote && /['\s]/.test(input[i+1] || '')))) {
      word += input[++i]
    } else if (!quote && /[|;&<>`]/.test(ch)) {
      return null
    } else {
      word += ch
    }
  }
  if (quote) return null
  if (started) parts.push(word)
  const [command,...args] = parts
  if (!command?.trim() || command.startsWith('-') || /^[a-z_]\w*=/i.test(command)) return null
  return {command,args}
}
