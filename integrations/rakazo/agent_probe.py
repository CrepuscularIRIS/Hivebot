"""Use DS-Bot's model test UI and DSH's saved provider, never an extra gateway."""
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def client(root, change):
    change(root / 'providers-page.js',
           ("  const canTest = typeof actions.testProvider === 'function'", """  const canTest = typeof actions.testProvider === 'function'
  const probeTools = !dirty && !isPlan && !customFields && ['openai-completions', 'openai-responses'].includes(api)"""),
           ("probePayload(targetModel ? { model: targetModel } : {})",
            "probePayload(targetModel ? { model: targetModel, ...(probeTools && !asConnection ? { probeTools: true } : {}) } : {})"),
           ("            latencyMs: result.latencyMs,", """            latencyMs: result.latencyMs,
            capability: result.capability,"""),
           ("          isCustom: customFields,", """          isCustom: customFields,
          probeTools,"""))
    change(root / 'model-editor.js',
           ("  if (entry.status === 'ok') return formatLatency", """  if (entry.capability === 'tool') return t('Tool call')
  if (entry.capability === 'reply') return t('Reply only')
  if (entry.status === 'ok') return formatLatency"""),
           ("'data-state': rowTest.status,", """'data-state': rowTest.capability === 'reply' ? 'error' : rowTest.status,"""),
           ("rowTest.status === 'ok' ? h(CheckIcon)", "rowTest.status === 'ok' && rowTest.capability !== 'reply' ? h(CheckIcon)"),
           ("(rowTest.message || badge) : t('Connected · {latency}', { latency: badge })",
            "(rowTest.message || badge) : rowTest.capability === 'reply' ? t('Tool call not confirmed') : t('Connected · {latency}', { latency: formatLatency(rowTest.latencyMs) || badge })"),
           ("title: testing ? t('Testing…') : t('Test model'),",
            "title: testing ? t('Testing…') : detail.probeTools ? t('Test tool calling') : t('Test model'),"),
           ("testing ? t('Testing…') : t('Test model')) : null,",
            "testing ? t('Testing…') : detail.probeTools ? t('Test tool calling') : t('Test model')) : null,"))
    change(root / 'locales/zh.js', ('  "Test model": "测试模型",', '''  "Test model": "测试模型",
  "Test tool calling": "测试工具调用",
  "Tool call not confirmed": "已回复，未验证工具调用",
  "Reply only": "仅回复",'''))


def host(root, change):
    dest = root / 'hive-agent-probe.mjs'
    if dest.is_symlink() or dest.exists():
        raise ValueError('Unexpected probe module in base')
    shutil.copyfile(HERE / 'agent-probe.mjs', dest)
    change(root / 'providers.js',
           ("      if (canUseStream) {", """      if (body.probeTools === true) {
        if (!canUseStream || !['openai-completions', 'openai-responses'].includes(savedApi)
            || !(await rt.catalog({ fresh: true })).some(row => row.provider === provider && row.id === model)) {
          throw invalid('Save changes first to test this model')
        }
        const { checkAgentModel } = await import('./hive-agent-probe.mjs')
        const result = await checkAgentModel({
          llm: ctx.llm, provider, model, api: savedApi,
          signal: controller.signal, statusOf: statusFromError,
        })
        return { ...result, mode: 'model', model, latencyMs: elapsed() }
      }
      if (canUseStream) {"""))
