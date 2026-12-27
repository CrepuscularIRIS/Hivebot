import { createElement as h, useState } from 'react'
import { language, t } from './i18n.js'
import release from './local-release.json'

const label = (en, zh) => language().startsWith('zh') ? zh : en

export function LocalUpdates({ Row }) {
  const [result, setResult] = useState('idle')
  const shell = globalThis.dsBotApp
  if (!shell?.hiveRevision) return null
  const check = async () => {
    setResult('checking')
    try { setResult(await shell.hiveRevision() ?? 'failed') }
    catch { setResult('failed') }
  }
  const busy = result === 'checking'
  const newer = typeof result === 'number' && result > release.revision
  const hint = result === 'idle' ? label('Check GitHub for a new desktop kit.', '手动检查 GitHub 上的桌面安装包。')
    : busy ? t('Checking…')
    : result === 'failed' ? label('Cannot reach the update feed. Check your connection and retry.', '未能读取版本信息，请检查网络后重试。')
    : newer ? label('Local ' + result + ' available. Quit before upgrading. Your team stays in place.', 'Local ' + result + ' 可用。退出后再升级，保留已有团队。')
    : result < release.revision ? label('Ahead of the published kit.', '本机版本比已发布版本新。')
    : label('Up to date', '已是最新版本')
  return h(Row, { label: 'Hivebot Local ' + release.revision, hint: h('span', { role: 'status', 'data-hive-release': result }, hint) },
    newer ? h('a', { className: 'bt-soft bt-soft-sm bt-about-link', target: '_blank', rel: 'noopener noreferrer',
      href: 'https://github.com/CrepuscularIRIS/Hivebot/blob/main/work/p10-product-polish/windows-local/START-HERE.md' },
      label('Upgrade guide', '升级指南')) : null,
    h('button', { type: 'button', disabled: busy, className: 'bt-soft bt-soft-sm', onClick: check },
      busy ? t('Checking…') : result === 'failed' ? t('Try again') : t('Check for updates')))
}
