"""Build a private, local-only overlay for an existing Poteto installation."""
from hashlib import sha256
import json
from pathlib import Path
import os
import shutil
import sys
from tempfile import NamedTemporaryFile

def exact(path, expected):
    if path.is_symlink() or sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Unsupported local extension: ' + path.name)
    return path.read_text()

def replace_once(s, before, after):
    if s.count(before) != 1:
        raise ValueError('Host integration point changed: ' + before[:40])
    return s.replace(before,after)

def publish(path, text):
    with NamedTemporaryFile(dir=path.parent,mode='w',delete=False) as f:
        f.write(text)
    os.replace(f.name,path)

def merge(old, new, wish, out, *, fresh=False):
    host = Path('resources/app/node_modules/ds-bot/src/host')
    lib = Path('resources/app/node_modules/@deepseek-ai/dsh-llm-pi-ai/lib')
    for name in ('goals.js','tasks.js','pstack-flow.mjs'):
        if (old/host/name).read_bytes() != (new/host/name).read_bytes():
            raise ValueError('Pstack mismatch: '+name)
    direct = exact((wish/'dsbot' if fresh else old/lib)/'direct-keys.mjs','90b1cb21799d9fb86c9fbbc6a715d13e8cd909aac488fbbc277445089de32b82')
    if not fresh:
        exact(old/lib/'index.js','82ee4bc7fc37a1aa0e3fb452572d7e3f2fa076165700a1e0308315ae3bb223fa')
    policy = exact(wish/'dsbot/build-joins.mjs','c52e6769f40adc121a841821ea67f7b863a29eae2a2ebe0a847aa91360e0e8fc')
    prefix = policy+'\nexport const projectBuilds = rt => buildJoins(rt, '
    grants = prefix+'[])\n' if fresh else (old/host/'project-builds.mjs').read_text()
    if not grants.startswith(prefix) or not grants.endswith(')\n'):
        raise ValueError('Unexpected Build policy')
    records = json.loads(grants[len(prefix):-2])
    if not isinstance(records,list):
        raise ValueError('Invalid grants')
    if not fresh:
        exact(old/host/'tools.js','495eb6a18fc25235716cfa11262e5f52fe8718d58b3b09acc37b88f5f8b11cb5')
    tools = exact(new/host/'tools.js','cc159607bb8b7416775c3cd99c60c73b1b851b8d3f633b728aca209e782a74c6')
    for needle, edit in (
        ('  installBuiltinPacks(rt)', '  installBuiltinPacks(rt)\n  const builds = projectBuilds(rt)'),
        ('        return `Created ${bot.name}', '        const buildHint = await builds.created(exec, bot)\n        return `Created ${bot.name}'),
        ('It is greeting the user now.`', 'It is greeting the user now.${buildHint ?? ""}`'),
        ('joining.length > 0 && targetDir !== undefined) {', 'joining.length > 0 && targetDir !== undefined && !builds.claim(exec, args, room, joining)) {')
    ):
        tools = replace_once(tools,needle,edit)
    tools = "import { projectBuilds } from './project-builds.mjs'\n"+tools
    adapter = exact(new/lib/'index.js','ed9e91ce1ee502cf9838a6ccd9dc718fe9ec46b49d99eeb3134135e14b19e83d')
    adapter = "import {withQuota} from './m4-quota.mjs'\nimport {directRoute, orderedStream} from './direct-keys.mjs'\n"+adapter
    adapter = replace_once(adapter, 'async *streamWithSnapshot(options, snapshot) {', """async *streamWithSnapshot(options, snapshot) {
        const profile = this.profileOf(snapshot, options.provider)
        const model = this.modelOf(snapshot, options.provider, options.model)
        const pool = directRoute(options.provider, model, profile.apiKeyEnv)
        const stream = orderedStream(pool, options.signal, ref => this.teamAttempt(options, snapshot, ref))
        yield* (pool && options.provider === 'team-m4' ? withQuota(stream) : stream)
    }
    async *teamAttempt(options, snapshot, ref) {""")
    adapter = replace_once(adapter,'this.config.resolveApiKey(options.provider, profile);',
        'this.config.resolveApiKey(options.provider, ref ? {...profile,apiKeyEnv:ref} : profile);')
    adapter = replace_once(adapter,'...profileOptions(profile, reasoning, apiKey),',"""...profileOptions(profile, reasoning, apiKey),
        ...(ref && options.provider === 'team-kimi' ? {onPayload: p => ({...p, thinking: reasoning === 'off' ? {type:'disabled'} : {type:'enabled', effort:reasoning ?? 'high'}})} : {}),""")
    # Same two slots and cooldowns as DS, only on the exact owner-approved OpenCode endpoint.
    direct = replace_once(direct,'  const route = Object.hasOwn',"""  if (provider === 'opencode-go' && model.id === 'hy4-flash' && model.baseUrl === ds[0] && ref === 'TEAM_DS_API_KEY')
    return directRoute('team-ds', {id:ds[1],baseUrl:ds[0]},ref)
  const route = Object.hasOwn""")
    groups = exact(new/host/'groups.js','97fd47a1d7f8fa64a4ededec9c4ff7c29838e5bec0a7625f90aa7b54868add69')
    groups = """import {projectNotice} from './pstack-policy.mjs'
import {expertQuota} from '../../../@deepseek-ai/dsh-llm-pi-ai/lib/m4-quota.mjs'
""" + replace_once(groups, "const noticeText = room.notice ?? ''",
                   "const noticeText = projectNotice(rt, room, member, expertQuota())")
    memory = exact(new/host/'memory.js','faafacba64330ca31362162c4a20c66837092b81e3db4c87123e15d946614902')
    memory = "import {memoryGuard} from './pstack-policy.mjs'\n" + replace_once(memory,
        'const denied = writeDenied(scope, caller.bot.id)',
        'const denied = memoryGuard(rt, caller, scope) ?? writeDenied(scope, caller.bot.id)')
    review = exact(new/host/'memory-review.js','80bca5593d7cebb03d008cba60a9456c4ad7bc9f93f8f3f6009e561e7e4dbaf7')
    review = "import {reviewRule} from './pstack-policy.mjs'\n" + replace_once(review,
        ' }), mask?.(request) ?? request, tag, signal, shotOptions)',
        ' }) + reviewRule(rt, home), mask?.(request) ?? request, tag, signal, shotOptions)')
    here = Path(__file__).parent
    if out.exists() or out.is_relative_to(new) or out.is_relative_to(old):
        raise ValueError('Use a new, independent installation directory')
    # All changed files are replaced by rename, never edited through a shared inode.
    os.umask(0o077)
    shutil.copytree(new,out,symlinks=True,copy_function=os.link)
    out.chmod(0o700)
    for path, text in [(host/'tools.js',tools),(host/'project-builds.mjs',grants),
                       (host/'groups.js',groups),(host/'memory.js',memory),(host/'memory-review.js',review),
                       (host/'pstack-policy.mjs',(here/'pstack-policy.mjs').read_text()),
                       (lib/'m4-quota.mjs',(here/'m4-quota.mjs').read_text()),
                       (lib/'index.js',adapter),(lib/'direct-keys.mjs',direct)]:
        if not (out/path).resolve().is_relative_to(out):
            raise ValueError('Unexpected external link')
        publish(out/path,text)
    if fresh:
        # The offline provisioning host creates the main Bot before naming it Lead.
        # Defer its normal greeting to the first interactive session.
        roster = out/host/'roster.js'
        text = replace_once(roster.read_text(), 'if (modelRef === undefined) {\n        if (!template) bot.kickoff = greeting',
            "if (modelRef === undefined || (main && process.env.HIVE_PROVISION === '1')) {\n        if (!template) bot.kickoff = greeting")
        publish(roster,replace_once(text, 'async function releaseKickoff(bot) {',
            "async function releaseKickoff(bot) {\n    if (process.env.HIVE_PROVISION === '1') return false"))
    print('Preserved Pstack, direct providers, existing Build grants:', len(records))

if __name__ == '__main__':
    fresh = sys.argv[1:2] == ['--fresh']
    merge(*(Path(s).resolve() for s in sys.argv[2 if fresh else 1:]), fresh=fresh)
