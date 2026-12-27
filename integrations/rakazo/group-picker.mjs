// A room still sends DS-Bot's ordinary @Name text. The host owns routing.
const cjk = /[\p{Script=Han}\p{Script=Hangul}\p{Script=Katakana}\p{Script=Hiragana}ーｰ]/u
const endsInCjk = new RegExp(cjk.source + '$', 'u')
const nameRun = /^[\p{L}\p{M}\p{N}_\u200c\u200d・-]*/u

// Keep native slash commands, quoted paths and file completion. For CJK prose
// without a preceding space only suggest members, never files from the room.
export function roomTrigger(native, text, caret, bots, literals) {
  if (native && (native.kind !== 'mention' || native.quoted)) return native
  const at = text.lastIndexOf('@', caret - 1)
  if (at < 0 || at >= caret) return native
  const query = text.slice(at + 1, caret)
  if (query.match(nameRun)[0] !== query) return native
  if (!native && !endsInCjk.test(text.slice(Math.max(0, at - 2), at))) return null
  if (literals(text).some(span => span.start <= at && at < span.end)) return null

  const rest = text.slice(caret).match(nameRun)[0]
  const boundary = rest.search(cjk)
  if (native && boundary < 0) return native
  let end = caret + (boundary === -1 ? rest.length : boundary)
  if (boundary >= 0) {
    // Never eat a sentence to the right of the caret. A matching name can
    // extend past the boundary, including a partial name under correction.
    const typed = query + rest
    for (const bot of bots) {
      if (!bot) continue
      let offset = 0
      for (const ch of typed) {
        if (ch.toLowerCase() !== bot.name.slice(offset, offset + ch.length).toLowerCase()) break
        offset += ch.length
      }
      end = Math.max(end, at + 1 + offset)
    }
  }
  return {kind:'mention', start:at, end, query, membersOnly:true}
}

function words(value) {
  return value.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().match(/\S+/g) ?? []
}

// Match the pinned Rakazo picker: word beginnings before substrings, with
// stable ties. Folding affects discovery only; insertion uses the real name.
export function rankMembers(bots, query) {
  const tokens = words(query)
  if (!tokens.length) return bots.slice()
  const hits = []
  for (const bot of bots) {
    const parts = words(bot.name)
    if (!tokens.every(token => parts.some(part => part.includes(token)))) continue
    const starts = tokens.filter(token => parts.some(part => part.startsWith(token))).length
    hits.push({ bot, starts })
  }
  return hits.sort((a, b) => b.starts - a.starts).map(hit => hit.bot)
}
