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
