"""Add one model to an offline, existing DS Bot Poteto profile. Never copy a key."""
from pathlib import Path
import sys
from zipfile import ZipFile
import yaml
from prepare import publish

def configure(home):
    if (home/'bot/state.lock').exists():
        raise ValueError('Stop the profile before changing it')
    cfg = home/'profiles/ds-bot/cordis.patch.yml'
    if cfg.resolve() != cfg:
        raise ValueError('Use the real profile path')
    text = cfg.read_text()
    def providers(s):
        plugin, = [e for e in yaml.safe_load(s) if e.get('id') == 'llm-pi-ai']
        return plugin['config']['providers']
    routes = providers(text)
    refs = yaml.safe_load((home/'.credentials.yaml').read_text())['refs']
    for name, key in [('team-ds','TEAM_DS_API_KEY'),('team-ds-scout','TEAM_DS_API_KEY_2'),
                      ('team-kimi','TEAM_KIMI_API_KEY'),('team-glm','TEAM_GLM_API_KEY'),
                      ('team-m4','TEAM_M4_API_KEY')]:
        if routes[name]['apiKeyEnv'] != key or not refs.get(key):
            raise ValueError('Missing local credential reference for '+name)
    ds = routes['team-ds']
    if ds['baseURL'] != 'https://opencode.ai/zen/go/v1' or ds['api'] != 'openai-completions':
        raise ValueError('OpenCode Go endpoint mismatch')
    hy = dict(apiKeyEnv=ds['apiKeyEnv'], api=ds['api'], baseURL=ds['baseURL'],
              displayName='OpenCode Go · HY', headers={'x-opencode-session':'poteto-dsbot'},
              models=[dict(id='hy4-flash',name='Hy4.1 Flash',input=['text','image'],
                           contextWindow=1048576, maxTokens=65536)])
    if 'opencode-go' in routes:
        normalized = dict(hy, compat=dict(supportsDeveloperRole=False, supportsStore=False,
                          maxTokensField='max_tokens', requiresReasoningContentOnAssistantMessages=True))
        if routes['opencode-go'] not in (hy, normalized):
            raise ValueError('Preserve existing custom OpenCode configuration')
        return
    anchor = '    providers:\n'
    if text.count(anchor)!=1:
        raise ValueError('Unexpected profile layout')
    addition = yaml.safe_dump({'opencode-go':hy},sort_keys=False,allow_unicode=True)
    merged = text.replace(anchor,anchor+''.join('      '+line for line in addition.splitlines(True)))
    expected = yaml.safe_load(text)
    next(e for e in expected if e['id']=='llm-pi-ai')['config']['providers']['opencode-go'] = hy
    if yaml.safe_load(merged) != expected:
        raise ValueError('Unrelated configuration changed')
    publish(cfg, merged)
    print('Added OpenCode Go hy4-flash with the existing DS primary reference')

def install_ui(home, app):
    if (home/'bot/state.lock').exists():
        raise ValueError('Stop the profile before changing it')
    with ZipFile(app/'hivebot/downloads/hivebot-sand.zip') as archive:
        pending = []
        for entry in ('hivebot-sand/manifest.json','hivebot-motion/manifest.json','hivebot-motion/motion.mjs'):
            path = home/'ui-plugins'/entry
            content = archive.read(entry).decode('utf-8')
            if path.resolve()!=path or (path.exists() and path.read_text()!=content):
                raise ValueError('Preserve existing UI plugin: '+entry)
            if not path.exists():
                pending.append((path,content))
        for path,content in pending:
            path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            publish(path,content)
        print('Optional UI assets added:',len(pending))

if __name__=='__main__':
    home = Path(sys.argv[1]).resolve(strict=True)
    configure(home)
    if len(sys.argv)>2:
        install_ui(home, Path(sys.argv[2]).resolve(strict=True))
