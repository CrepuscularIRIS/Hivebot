// Only fetch a public revision number. The response never supplies a URL or a command.
const manifest = 'https://raw.githubusercontent.com/CrepuscularIRIS/Hivebot/main/integrations/rakazo/local-release.json'

export function releaseChecker(request = fetch, now = Date.now) {
  let pending, cached, expires = 0
  async function read() {
    const response = await request(manifest, {
      signal: AbortSignal.timeout(8000), redirect: 'error', credentials: 'omit', cache: 'no-store',
    })
    if (!response.ok || Number(response.headers.get('content-length')) > 1024) throw Error()
    const reader = response.body.getReader()
    let raw = ''
    try {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        if (raw.length + value.byteLength > 1024) throw Error()
        raw += new TextDecoder().decode(value)
      }
    } finally { await reader.cancel() }
    const { channel, revision } = JSON.parse(raw)
    if (channel !== 'hivebot-local' || !Number.isSafeInteger(revision) || revision < 1) throw Error()
    return revision
  }
  return () => {
    if (now() < expires) return Promise.resolve(cached)
    pending ??= read().then(revision => {
      cached = revision
      expires = now() + 60000
      return revision
    }).catch(() => null).finally(() => { pending = undefined })
    return pending
  }
}
