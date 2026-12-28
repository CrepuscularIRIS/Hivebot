"""Check the migration ledger offline. Pass a trusted, pinned Rakazo checkout to compare live."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

base = Path(__file__).resolve().parent
ref = "ed5775f18219387c9f31d97cae4e241a1c96ea2e"
rpc = base.parent / "rakazo/rpc.tsv"

def require(condition, detail):
    if not condition:
        raise SystemExit(detail)

def rows(name):
    for line in (base / name).read_text(encoding='utf8').splitlines():
        if line.startswith('| '):
            yield [v.strip() for v in line.strip('|').split('|')]

features = [r for r in rows("FEATURES.md") if re.fullmatch('[a-z][a-z-]*', r[0])]
drift = [r[1] for r in rows("FEATURES.md") if re.fullmatch('D[0-9]+', r[0])]
ids = [r[0] for r in features]
require(len(set(ids)) == len(ids) == 88 and len(drift) == 20, "feature map size or duplicate")
# From upstream parity.mjs --json at ref. A rename is significant even at equal counts.
require(sha256('\n'.join(ids + drift).encode()).hexdigest() ==
        '66d4a1e04eea189efb25e7cbf726d192df33c788499cac0d7a93a8ab436b9873', 'feature ID or route mismatch')
for key, phase, action, state, evidence in features:
    require(re.fullmatch("M[0-8]", phase) and action, key)
    require(state in {"待核", "部分", "缺失", "受阻", "通过"}, key)
    if state != "待核":
        require((base / evidence).is_file(), "missing evidence for " + key)
added = [r for r in rows('routes/README.md') if re.fullmatch('[a-z][a-z-]*',r[0])]
require({r[0] for r in added} == {'calendar','collections','dashboard','helper-panel',
        'live-settings','mail','send-feedback','side-chat'} and len(added) == 8,
        'missing or duplicate supplemental IDs')
require(len(set(ids).union(r[0] for r in added)) == 96, 'duplicate frozen feature')
for key, routes, state, note in added:
    require(routes and note and state in {'待核','部分','缺失','受阻','通过'},key)
    require(state=='待核' or '](' in note,'missing supplemental evidence for '+key)
print('supplemental IDs',len(added),'union',len(ids)+len(added),'partial',sum(r[2]=='部分' for r in added),'pending',sum(r[2]=='待核' for r in added))
# Keep the public summary tied to the same rows and evidence as the detailed ledger.
triage = (base/'TRIAGE.md').read_text(encoding='utf8').split('## 基础 ·',1)[1]
linked = re.findall(r'\[([a-z-]+)\]\(([^)]+)\)',triage)
pending = re.findall(r'\*\*([a-z-]+)（待核）',triage)
require(Counter(linked) == Counter((r[0],r[4]) for r in features if r[3] != '待核'), 'triage evidence mismatch')
require(Counter(pending) == Counter(r[0] for r in features if r[3] == '待核'), 'triage pending mismatch')
total, = [r for r in rows('TRIAGE.md') if r[0]=='合计']
require(total[1:4] == list(map(str,(len(ids),len(linked),len(pending)))), 'triage counts mismatch')
ops = [s.split('\t')[0] for s in rpc.read_text(encoding='utf8').splitlines()[1:]]
require(len(set(ops)) == len(ops) == 550, "RPC count or duplicate")
# A local check is not an upstream RPC pass. Route notes must refer to a
# real pinned operation and retain a remaining gap or independent review.
inbox = base.parent / "inbox"
traced = set()
for line in (inbox / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in ops and name not in traced and local and remaining, "bad inbox mapping " + name)
    require(proof == "-" or (inbox / proof).is_file(), "missing local evidence " + name)
    traced.add(name)
require({"threads.send", "threads.sendWithRoutines", "threads.messages", "bots.removePreview", "bots.remove", "bots.restore", "bots.listArchived", "bots.restoreInstructions", "models.list", "models.credentials", "bots.get", "bots.update", "threads.stopHelper", "threads.cart", "threads.addCartItem", "threads.clearCart", "artifacts.markUp", "threads.skipImage", "threads.exportMarkdown", "threads.clear", "threads.snooze", "search.query", "bots.archive", "groups.archive"} <= traced,
        "incomplete inbox mapping")
group_ops = {op for op in ops if op.startswith('groups.')}
require(group_ops <= traced and len(group_ops) == 10, "missing group RPC mappings")
print("inbox RPCs traced", len(traced), "including group RPCs", len(group_ops))
page_ops = {op for op in ops if op.startswith(('pages.', 'pageApps.', 'pageReviews.'))
            or op == 'threads.createReplyPage'}
pages = base.parent / "reply-pages"
tracked = set()
for line in (pages / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in page_ops and name not in tracked and local and remaining, "bad page mapping " + name)
    require(proof == "-" if local == "待核" else (pages / proof).is_file(), "bad page evidence " + name)
    tracked.add(name)
require(tracked == page_ops and len(page_ops) == 30, "incomplete page mapping")
print("page RPCs traced", len(tracked))
collection_ops = {op for op in ops if op.startswith('collections.')}
collections = base.parent / 'collections'
marked = set()
for line in (collections / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in collection_ops and name not in marked and local and remaining, "bad collection mapping " + name)
    require(proof == "-" if local == "待核" else (collections / proof).is_file(), "bad collection evidence " + name)
    marked.add(name)
require(marked == collection_ops and len(marked) == 10, "incomplete collection mapping")
print("collection RPCs traced", len(marked))
calendar_ops = {op for op in ops if op.startswith('calendar.')}
calendar = base.parent / 'collection-calendar'
scheduled = set()
for line in (calendar / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in calendar_ops and name not in scheduled and local and remaining, "bad calendar mapping " + name)
    require((calendar / proof).is_file(), "bad calendar evidence " + name)
    scheduled.add(name)
require(scheduled == calendar_ops and len(scheduled) == 4, "incomplete calendar mapping")
print("calendar RPCs traced", len(scheduled))
routine_ops = {op for op in ops if op.startswith('routines.')}
routines = base.parent / 'routines'
mapped_routines = set()
for line in (routines / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in routine_ops and name not in mapped_routines and local and remaining, "bad routine mapping " + name)
    require(proof == "-" if local == "待核" else (routines / proof).is_file(), "bad routine evidence " + name)
    mapped_routines.add(name)
require(mapped_routines == routine_ops and len(mapped_routines) == 11, "incomplete routine mapping")
print("routine RPCs traced", len(mapped_routines))
links = base.parent / "chat-links"
link_ops = {op for op in ops if op.startswith('trustedLinkSites.')} | {'preferences.update'}
mapped_links = set()
for line in (links / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in ops and name in link_ops and name not in mapped_links and local and remaining,
            "bad chat link mapping " + name)
    require((links / proof).is_file(), "missing chat link evidence " + name)
    mapped_links.add(name)
require(mapped_links == link_ops and len(link_ops) == 4, "incomplete chat links mapping")
print("chat link RPCs traced", len(mapped_links), "including one preference field")
asks = base.parent / 'chat-asks'
ask_ops = {'threads.answer', 'threads.answerToolQuestion', 'externalConversations.asks', 'externalConversations.answer'}
mapped_asks = set()
for line in (asks / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
    name, local, proof, remaining = line.split("\t")
    require(name in ops and name in ask_ops and name not in mapped_asks and local and remaining,
            "bad question mapping " + name)
    require(proof == "-" if local == "待核" else (asks / proof).is_file(), "missing question evidence " + name)
    mapped_asks.add(name)
require(mapped_asks == ask_ops, "incomplete question mapping")
print("question RPCs tracked", len(mapped_asks), "including external conversations")
def check_routes(folder, expected):
    location = base.parent / folder
    mapped = set()
    for line in (location / "routes.tsv").read_text(encoding="utf8").splitlines()[1:]:
        name, local, proof, remaining = line.split("\t")
        require(name in ops and name in expected and name not in mapped and local and remaining,
                f"bad {folder} mapping {name}")
        require(proof == "-" if local == "待核" else (location / proof).is_file(),
                f"missing {folder} evidence {name}")
        mapped.add(name)
    require(mapped == expected, f"incomplete {folder} mapping")
    print(folder, "RPCs tracked", len(mapped))


check_routes("connect-apps", {op for op in ops if op.startswith("connections.")})
check_routes("vault", {op for op in ops if op.startswith("vault.")})
check_routes("organization", {op for op in ops if op.startswith("organizations.")})
check_routes("organization-vault", {op for op in ops if op.startswith("organizations.vault.")} |
             {"organizations.remove", "audit.events"})
check_routes("side-chat", {"threads.sideChats","threads.startSideChat","threads.send"})
check_routes("team-mail", {op for op in ops if op.startswith("mail.")})
check_routes("team-feedback", {"feedback.submit"})
check_routes("team-referral", {"billing.status","billing.claimReferral"})
check_routes("team-consent", {op for op in ops if op.startswith("aiConsent.")})
check_routes("team-account", {"me","export.accountToken","billing.accountDeletion"})
check_routes("template-share", {"bots.templates", "bots.createFromTemplate", "bots.templateSharing",
    "bots.shareTemplate", "bots.unshareTemplate", "bots.templateShares", "bots.reviewTemplateShare"})
check_routes("team-members", {op for op in ops if op.startswith(("spacePolicy.", "spaceSettings."))})
check_routes("spaces", {op for op in ops if op.startswith("spaces.")})
check_routes("new-bot", {'bots.create', 'spaces.list', 'bots.templates', 'bots.createFromTemplate'})
check_routes("failed-run", {'threads.retry', 'threads.send'})
check_routes("tool-steps", {'threads.messages', 'threads.subscribe', 'threads.codeModeActivity'})
check_routes("skill-directory", {"marketplace.skillDirectorySearch", "capabilities.pluginPreview",
                                 "capabilities.install", "capabilities.list", "capabilities.remove"})
check_routes("plugin-market", {op for op in ops if op.startswith("marketplace.")} |
             {"capabilities.list", "capabilities.install", "capabilities.remove",
              "capabilities.pluginParts", "capabilities.pluginPreview"})
check_routes("tool-approval", {op for op in ops if op.startswith("mcp.assignments.")} | {"mcp.servers.agents"})
check_routes("tool-servers", {op for op in ops if op.startswith(("mcp", "capabilities."))})
check_routes("memory-review", {"memory.suggestions", "memory.reviewSuggestion"})
check_routes("memory", {op for op in ops if op.startswith("memory.")})
check_routes("teach-skills", {op for op in ops if op.startswith(("skills.", "agentSkills.", "availability."))} |
             {"marketplace.skillDirectorySearch"})
check_routes("agent-import", {op for op in ops if op.startswith("bots.import")})
check_routes("bot-templates", {op for op in ops if op.startswith("bots.") and "template" in op.lower()} | {"bots.importSetupState"})
check_routes("open-work", {op for op in ops if op.startswith("scratchpad.")})
check_routes("artifacts", {op for op in ops if op.startswith("artifacts.")})
check_routes("team-asks", {'externalConversations.asks', 'externalConversations.answer'})
# Desktop controls have no public RPC. Verify their evidence separately.
server_dir = base.parent / "local-server"
server_cases = set()
for line in (server_dir / "behavior.tsv").read_text(encoding="utf8").splitlines()[1:]:
    source, behavior, proof, remaining = line.split("\t")
    require(behavior and remaining and (server_dir / proof).is_file(), "local-server evidence " + source)
    require(source not in server_cases, "duplicate local-server case")
    server_cases.add(source)
require(len(server_cases) == 9, "missing desktop server cases")
print("local-server non-RPC behavior groups", len(server_cases))
phone_dir = base.parent / 'phone-pairing'
cases = set()
for line in (phone_dir / 'behavior.tsv').read_text(encoding='utf8').splitlines()[1:]:
    source, action, proof, gap = line.split('\t')
    require(action and gap and (phone_dir / proof).is_file(), 'phone-pairing evidence ' + source)
    require(source not in cases, 'duplicate phone-pairing source')
    cases.add(source)
require(len(cases) == 10, 'missing phone-pairing cases')
print('phone-pairing non-RPC behavior groups', len(cases))
# Exact's optional tickets transport is not in the public contracts export.
# Count it independently until upstream supplies a public schema.
ticket_dir = base.parent / 'tickets'
extras = set()
for line in (ticket_dir / 'routes.tsv').read_text(encoding='utf8').splitlines()[1:]:
    name, behavior, proof, remaining = line.split('\t')
    require(name not in extras and name.replace('/', '.') not in ops and behavior and remaining
            and (ticket_dir / proof).is_file(), 'bad client ticket route ' + name)
    extras.add(name)
require(extras == {'tickets/' + k for k in ('list','get','create','move','update','comments','comment')},
        'incomplete Exact ticket operations')
exact_inventory = (ticket_dir / 'exact.tsv').read_text(encoding='utf8')
exact = set()
for line in exact_inventory.splitlines()[1:]:
    path, public, count, calls = line.split('\t')
    require(path not in exact and int(count) == len(calls.split(', ')), 'invalid Exact operation ' + path)
    require(public == ('no' if path in extras else 'yes') and
            (path in extras or path.replace('/', '.') in ops), 'unmapped Exact operation ' + path)
    exact.add(path)
require(len(exact) == 326 and extras <= exact, 'Exact path set changed')
print('Exact client paths', len(exact), 'including additional board operations', len(extras))
prefixes = Counter(op.partition('.')[0] for op in ops)
domains = {r[0]: r[2].split() for r in rows('PLAN.md') if re.fullmatch('[A-L]', r[0])}
mapped = [k for names in domains.values() for k in names]
require(len(domains) == 12 and len(mapped) == len(set(mapped)) == 74
        and set(mapped) == set(prefixes), 'incomplete or duplicate RPC assignment')
for doc in ('routes/README.md', '../deep-links/README.md', '../side-chat/README.md', '../team-feedback/README.md', '../team-mail/README.md', '../dictation/README.md', '../mail-review/README.md', '../local-4/README.md', '../live-settings/README.md', 'PLAN.md', 'FEATURES.md', 'RUN.md', '../inbox/README.md', '../sidebar/README.md', '../roster/README.md', '../message-pins/README.md', '../message-speech/README.md', '../unread-from/README.md', '../reply-pages/README.md', '../chat-pages/README.md', '../page-ask/README.md', '../page-kit/README.md', '../collections/README.md', '../record-links/README.md', '../collection-calendar/README.md', '../routines/README.md', '../routine-runs/README.md', '../page-routines/README.md', '../routine-mentions/README.md', '../routine-events/README.md', '../event-only/README.md', '../file-watch/README.md', '../web-watch/README.md', '../source-watch/README.md', '../chat-export/README.md', '../skip-image/README.md', '../image-markup/README.md', '../inline-video/README.md', '../chat-files/README.md', '../chat-charts/README.md', '../chat-products/README.md', '../chat-helpers/README.md', '../helper-panel/README.md', '../chat-model/README.md', '../bot-instructions/README.md', '../bot-lifecycle/README.md', '../group-lifecycle/README.md', '../peer-chat/README.md', '../transcript/README.md', '../send-recovery/README.md', '../chat-tables/README.md', '../chat-diagrams/README.md', '../chat-links/README.md', '../chat-asks/README.md', '../new-bot/README.md', '../failed-run/README.md', '../tool-steps/README.md', '../organization/README.md', '../organization-vault/README.md', '../visual-loop/README.md', '../template-share/README.md', '../team-auth/README.md', '../team-account/README.md', '../team-consent/README.md', '../team-referral/README.md', '../team-members/README.md', '../team-asks/README.md', '../tickets/README.md', '../artifacts/README.md', '../open-work/README.md', '../bot-templates/README.md', '../agent-import/README.md', '../teach-skills/README.md', '../memory/README.md', '../memory-review/README.md', '../tool-servers/README.md', '../tool-approval/README.md', '../plugin-market/README.md', '../skill-directory/README.md', '../local-server/README.md', '../phone-pairing/README.md'):
    for link in re.findall(r'\]\(([^)]+)\)', (base / doc).read_text(encoding='utf8')):
        if not link.startswith('https://'):
            require(((base / doc).parent / link.split('#')[0]).exists(), 'broken link ' + link)
for line in (base/'SHA256SUMS').read_text(encoding='utf8').splitlines():
    digest, name = line.split('  ', 1)
    data = (base/name).read_bytes()
    if name.endswith(('.txt', '.tsv')):
        data = data.replace(b'\r\n', b'\n')
    require(sha256(data).hexdigest() == digest, name + ' checksum')
print('features', len(ids), 'drift', len(drift), 'RPC', len(ops), 'prefixes', len(prefixes))
print(' '.join(f'{d}={sum(prefixes[k] for k in keys)}' for d,keys in domains.items()))
if len(sys.argv) == 2:
    checkout = Path(sys.argv[1])
    def upstream(*args):
        return subprocess.check_output(args, cwd=checkout, text=True, encoding='utf8')
    require(upstream('git','rev-parse','HEAD').strip() == ref, 'wrong checkout')
    require(not upstream('git','status','--porcelain','--untracked-files=no'), 'modified checkout')
    require(upstream('node', str((ticket_dir/'exact.mjs').resolve()), '.') == exact_inventory,
            'Exact call sites changed')
    board = upstream('git','show','HEAD:apps/exact/logic/board/board.ts')
    require(set(re.findall(r'"(tickets/\w+)"',board)) == extras, 'Exact ticket routes changed')
    source = json.loads(upstream('node', 'scripts/feature-map/parity.mjs', '--json'))
    require(ids == [f['id'] for a in source['areas'] for f in a['features']], 'feature ids differ')
    require(drift == source['drift'], 'route drift changed')
    with tempfile.TemporaryDirectory() as tmp:
        script = shutil.copy(rpc.parent/'contracts.cjs', tmp)
        upstream('node', script, '.')
        actual = (Path(tmp)/'rpc.tsv').read_text(encoding='utf8')
        require(actual.splitlines() == rpc.read_text(encoding='utf8').splitlines(), 'contracts differ')
    print('upstream feature IDs, drift, contracts match', ref)
