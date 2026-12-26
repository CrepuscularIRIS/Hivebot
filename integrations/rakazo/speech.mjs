// The DS composer already owns the quote itself. Reserve the desktop chord
// only while a real transcript selection can be quoted.
export function quoteKey(e,apple=false) {
  return !e.defaultPrevented && !e.isComposing && e.keyCode !== 229 && !e.repeat &&
    !e.altKey && !e.shiftKey && (apple ? e.metaKey && !e.ctrlKey : e.ctrlKey && !e.metaKey) &&
    e.key?.toLowerCase()==='l' && !e.target?.closest?.('input,textarea,select,[contenteditable]:not([contenteditable=false])')
}

const languages = new Map(Object.entries({
  js:'JavaScript',jsx:'JavaScript',ts:'TypeScript',tsx:'TypeScript',py:'Python',sh:'shell',
  bash:'shell',zsh:'shell',json:'JSON',yaml:'YAML',yml:'YAML',go:'Go',rs:'Rust',swift:'Swift',sql:'SQL',diff:'diff'
}))
export function speechText(input,zh=false) {
  if (typeof input!=='string') return ''
  const text = input
    .replace(/(`{3}|[\x7e]{3})([^\n]*)\n[\s\S]*?(?:\1|$)/gu,(_,fence,info)=>{
      const name = languages.get(info.trim().split(/\s+/)[0].toLowerCase())
      if (zh) return '。'+(name || '')+'代码块 '
      return '. (a '+(name ? name+' ' : '')+'code block) '
    })
    .replace(/!\[([^\]]*)\]\([^)]*\)/g,(_,alt)=>zh ? '。图片 '+alt+' ' : '. ('+(alt?'image: '+alt:'an image')+') ')
    .replace(/\[([^\]]+)\]\([^)]*\)/g,'$1')
    .replace(/<https?:\/\/[^>\s]+>|https?:\/\/[^\s<>\x60，。！？、]+/gi,link=>{
      const tail = link.match(/[.,!?:;]+$/)?.[0] ?? ''
      return (zh?' 链接':' a link')+tail+' '
    })
    .replace(/^\s*\|([^\n]*)\|[ \t]*$/gm,(_,cells)=>{
      if (/^[| :\t-]+$/.test(cells)) return ''
      return cells.split('|').map(s=>s.trim()).filter(Boolean).join(', ')
    })
    .replace(/^[ \t]*#{1,6}\s+([^\n]+)/gm,(_,title)=>/[.!?。！？]$/.test(title)?title:title+'.')
    .replace(/^[ \t]*(?:[*>+-]|\d+[.)])\s+|\[[ xX]\]\s*/gm,'')
    .replace(/\x60([^\x60\n]+)\x60/g,(_,code)=>code.length>40 ? (zh?' 代码片段 ':' that snippet ') : code)
    .replace(/(?:\*\*|__|\x7e\x7e)|(?<![\p{L}\p{N}])[*_]|[*_](?![\p{L}\p{N}])/gu,'')
    .replace(/[\w@./-]+/g,word=>{
      const i=word.lastIndexOf('/')
      if (i<1 || !/^[\w.-]+\.[a-z]{1,6}$/i.test(word.slice(i+1))) return word
      return (word.startsWith('/')?'/':'')+word.slice(i+1)
    })
    .replace(/[\p{Extended_Pictographic}\ufe0f]/gu,'')
    .replace(/\n+/g,'. ').replace(/\s+/g,' ').replace(/\s+([.,!?:;])/g,'$1').replace(/(?:\.\s*){2,}/g,'. ').trim()
  return /[\p{L}\p{N}]/u.test(text) ? text : ''
}

// A manual read supersedes earlier work. A cancelled request cannot report a
// failure for its successor or release the successor's stop control.
export function channel() {
  let active=null,held=false
  const listeners=new Set()
  const notify=()=>listeners.forEach(fn=>fn())
  function stop() {
    const old=active
    active=null
    if (old) {old.abort();notify()}
  }
  return {
    key:()=>active?.key ?? null,
    busy:()=>held,
    subscribe:fn=>{listeners.add(fn);return ()=>listeners.delete(fn)},
    hold(value) {held=value; if (held) stop(); notify()},
    stop,
    async start(key,run,fail) {
      if (held) return
      stop()
      const ctl=new AbortController()
      const task={key,abort:()=>ctl.abort()}
      active=task
      notify()
      let ok=false
      try {ok=await run(ctl.signal)==='done'} catch {}
      if (active!==task) return
      active=null
      notify()
      if (!ok) fail()
    },
  }
}

// Start from the current transcript watermark, never backfill past answers.
export function newReply(cursor, sessionId, facts, enabled, visible, now) {
  const first = cursor.session!==sessionId || cursor.enabled!==enabled
  if (first) Object.assign(cursor,{session:sessionId,enabled,after:now,seq:-1})
  let last
  for (const turn of facts.turns.values()) {
    if (turn.end && Number.isSafeInteger(turn.end.seq) && turn.end.seq>cursor.seq) {
      cursor.seq=turn.end.seq
      last=turn
    }
  }
  if (!first && enabled && visible && last && last.end.time>=cursor.after && facts.openTurn==null) {
    const text=facts.closingReplies.get(last.turn)
    if (text) return {turn:last.turn,text}
  }
}
