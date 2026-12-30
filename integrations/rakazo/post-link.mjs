// Only decorate an entire, plain link paragraph after DS Bot sanitizes Markdown.
// A handle in a URL is a path segment, never proof of the post's author.
export function postLink(paragraph) {
  if (paragraph.tagName !== 'p' || paragraph.children?.length !== 1) return
  const [a] = paragraph.children
  if (a.tagName !== 'a' || a.children?.length !== 1 || a.children[0].type !== 'text') return
  const href = a.properties?.href
  if (typeof href !== 'string' || /[\s\\\u0000-\u001f\u007f]/.test(href)) return
  const match = /^https:\/\/((?:www\.|mobile\.)?(?:x|twitter)\.com)\/(?:([a-z0-9_]{1,15})\/status|i\/web\/status)\/([1-9]\d{0,18})\/?(?:[?#].*)?$/i.exec(href)
  if (!match) return
  const [,host,user,id] = match
  const label = a.children[0].value.trim()
  return { href, host:host.toLowerCase(), id, user:user?.toLowerCase()==='i' ? undefined : user,
    label:label === href ? '' : label, title:a.properties.title }
}

// A URL describes the target, never its current status, title or author.
function github(path, hash) {
  const match = /^\/([\w-]+)\/([\w.-]+)(?:\/(.*))?$/.exec(path)
  if (!match || /^\.+$/.test(match[2])) return
  const [,owner,repo,route] = match
  const project = owner + '/' + repo
  if (!route && !/^(orgs|users|settings|topics|features|marketplace|search|login|notifications|enterprise|security|collections|sponsors|apps|site|about|actions|explore)$/i.test(owner)) {
    return {kind:'repo', name:project}
  }
  const ticket = /^(pull|issues)\/([1-9]\d*)\/?$/.exec(route)
  if (ticket) return {kind:ticket[1], name:project, detail:'#' + ticket[2]}
  const commit = /^commit\/([a-f\d]{7,40})$/i.exec(route)
  if (commit) return {kind:'commit', name:project, detail:commit[1].slice(0,10)}
  const run = /^actions\/runs\/([1-9]\d*)$/.exec(route)
  if (run) return {kind:'run', name:project, detail:'#' + run[1]}
  const file = /^blob\/([^/]+)\/(.+)$/.exec(route)
  if (file) {
    const lines = /^#L([1-9]\d*)(?:-L([1-9]\d*))?$/.exec(hash)
    if (lines?.[2] && Number(lines[2]) < Number(lines[1])) return
    const range = lines ? ' · L' + lines[1] + (lines[2] ? '–L' + lines[2] : '') : ''
    // A branch name may itself contain slashes. Keep the full repository path.
    return {kind:'file',name:project,detail:file[1] + '/' + file[2] + range}
  }
}

export function sourceLink(a) {
  if (a?.tagName!=='a' || a.children?.length!==1 || a.children[0].type!=='text') return
  const href = a.properties?.href
  if (typeof href!=='string' || href.length>2048 || !/^https:\/\//i.test(href) ||
      /[\s\\\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069]/u.test(href)) return
  const post = postLink({tagName:'p',children:[a]})
  if (post) return {...post,kind:'x',name:post.user ? '@'+post.user : 'X',detail:post.id}
  // Don't let URL normalization turn a different path or authority into a card.
  const target = /^https:\/\/([a-z0-9.-]+)(\/[^?#]*)(?:\?[^#]*)?(#.*)?$/i.exec(href)
  if (!target || /(?:^|\/)\.{1,2}(?:\/|$)|%|\/\//.test(target[2])) return
  const host = target[1].toLowerCase(), path = target[2]
  let info
  if (host==='github.com') info = github(path,target[3])
  if (['youtu.be','www.youtube.com','youtube.com'].includes(host)) {
    const id = host==='youtu.be' ? path.slice(1) : path==='/watch'
      ? new URL(href).searchParams.get('v') : /^\/shorts\/([^/]+)$/.exec(path)?.[1]
    if (id && /^[\w-]{11}$/.test(id)) info = {kind:'video',name:'YouTube',detail:id}
  }
  if (host==='www.bilibili.com' || host==='bilibili.com') {
    const m = /^\/video\/(BV[a-zA-Z0-9]{10}|av[1-9]\d*)\/?$/.exec(path)
    if (m) info = {kind:'video',name:'哔哩哔哩',detail:m[1]}
  }
  if (host==='arxiv.org') {
    const m = /^\/(abs|pdf)\/(\d{4}\.\d{4,5}(?:v\d+)?)(?:\.pdf)?$/.exec(path)
    if (m) info = {kind:'paper',name:'arXiv',detail:m[2]}
  }
  if (/^[a-z0-9-]+\.(feishu\.cn|larksuite\.com)$/.test(host)) {
    const m = /^\/(docx|docs|wiki|sheets|base)\/[a-zA-Z0-9]+\/?$/.exec(path)
    if (m) info = {kind:'doc',name:host,detail:m[1]}
  }
  if (host==='www.figma.com' || host==='figma.com') {
    const m = /^\/(design|file|board|slides)\/[a-zA-Z0-9]+(?:\/[\w-]*)?$/.exec(path)
    if (m) info = {kind:'design',name:'Figma',detail:m[1]}
  }
  if (!info) return
  const label = a.children[0].value.trim()
  return {...info,host,href,label:label===href?'':label,title:a.properties.title}
}

// Run on sanitized top-level paragraphs only. Preserve the original anchors
// for inline references, repeated links, and non-desktop clients.
export function decorateSources(tree, openTail = false) {
  const expanded = new Set()
  // An incomplete URL can already be a different, valid URL (e.g. pull/1
  // before pull/168). Do not make the last paragraph grow on each token.
  const tail = openTail && tree.children.findLast(node=>node.type!=='text')
  for (const block of tree.children) {
    if (block===tail) continue
    if (block.tagName!=='p' || !block.children?.length) continue
    const post = block.children.length===1 && sourceLink(block.children[0])
    if (post && !expanded.has(post.href)) {
      expanded.add(post.href)
      block.tagName = 'hive-post-link'
      block.data = {...block.data, post}
      continue
    }
    for (const child of block.children) {
      const source = sourceLink(child)
      if (source) child.data = {...child.data, source}
    }
  }
}
