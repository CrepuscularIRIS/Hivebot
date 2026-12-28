"""Build the original Page Kit from a fixed Git object without running workspace scripts."""
from pathlib import Path
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
PIN = 'ed5775f18219387c9f31d97cae4e241a1c96ea2e'


def stage(host, checkout):
    with TemporaryDirectory(prefix='hive-kit-') as work:
        root = Path(work)
        if checkout is None:
            checkout = root / 'repo'
            subprocess.run(['git', 'init', '-q', str(checkout)], check=True)
            subprocess.run(['git', '-C', str(checkout), 'fetch', '-q', '--depth=1',
                            'https://github.com/elie222/rakazo.git', PIN], check=True)
        archive = root / 'sources.tar'
        subprocess.run(['git', '-C', str(checkout), 'archive', '-o', str(archive), PIN,
                        'packages/core/src', 'packages/contracts/src', 'packages/page-kit/src',
                        'packages/i18n/locales/zh-CN/messages.po',
                        'apps/api/src/bots/hidden-turns.prompt.ts',
                        'examples/plugins',
                        'apps/api/src/integrations/skill-directory.ts',
                        'packages/adapters/src/tools/curated-skills.prompt.ts',
                        'packages/adapters/src/tools/builtin-skills.prompt.ts',
                        'packages/adapters/src/integrations/plugin-connectors.ts',
                        'packages/adapters/src/integrations/plugin-marketplace.ts',
                        'packages/adapters/src/integrations/plugin-source.ts',
                        'packages/adapters/src/integrations/plugin-preview.ts',
                        'packages/adapters/src/integrations/plugin-skill-resources.ts',
                        'packages/adapters/src/integrations/connector-http.ts',
                        'packages/db/src/bots/memory-suggestions.ts',
                        'packages/adapters/src/memory/memory-suggestions.prompt.ts',
                        'packages/adapters/src/tasks/scratchpad-tools.ts',
                        'packages/adapters/src/runtime/context/scratchpad-context.ts',
                        'packages/adapters/src/runtime/context/scratchpad-context.prompt.ts',
                        'packages/adapters/src/mcp/events/event-protocol.ts',
                        'packages/adapters/src/mcp/events/event-client.ts',
                        'packages/adapters/src/mcp/mcp-request-protocol.ts',
                        'packages/adapters/src/mcp/mcp-param-headers.ts',
                        'packages/adapters/src/routines/routine-mcp-watch.ts',
                        'packages/adapters/src/routines/routine-watch-reading.ts',
                        'packages/adapters/src/routines/routine-watch-args.ts',
                        'packages/adapters/src/routines/routine-http-watch.ts',
                        'packages/adapters/src/routines/routine-restock-page.ts',
                        'packages/adapters/src/routines/routine-restock-watch.ts',
                        'packages/adapters/src/routines/routine-watch-errors.ts',
                        'packages/adapters/src/routines/routine-watch.prompt.ts',
                        'packages/adapters/src/web/web-ssrf.ts',
                        'packages/adapters/src/network/network-address.ts',
                        'packages/adapters/src/network/proxy-dispatcher.ts',
                        'packages/adapters/src/network/proxy-connect-hosts.ts',
                        'packages/adapters/src/network/undici-fetch.ts',
                        'packages/db/src/artifacts/collections.ts',
                        'packages/db/src/history/history-text.ts',
                        'apps/web/src/lib/chat/run-error-storage.ts',
                        'apps/web/src/pages/shell/bots/avatar-download.ts',
                        'apps/exact/logic/thread/product-cards.ts',
                        'packages/i18n/src/products/product-buy.prompt.ts',
                        'packages/i18n/src/restock-notify.ts',
                        'apps/web/src/components/messages/ArtifactFileCard.tsx',
                        'apps/web/src/lib/pages/file-preview-selection.ts',
                        'apps/web/src/lib/chat/transcript-scroll.ts',
                        'apps/web/src/lib/chat/tool-activity-preference.ts',
                        'packages/ui-web/src/hooks/use-column-drag.ts',
                        'apps/exact/logic/board/board.ts',
                        'apps/exact/src/board/shapes.contract',
                        'apps/web/src/lib/query/rpc.ts',
                        'apps/web/src/lib/chat/tool-activity-view.ts',
                        'apps/web/src/components/messages/ToolActivityDisclosure.tsx',
                        'apps/web/src/lib/models/composer-model-picker-preference.ts',
                        'apps/web/src/lib/bots/bot-profile-patch.ts',
                        'apps/api/src/content/artifact-markup.ts',
                        'apps/api/src/routes/bots.ts', 'packages/adapters/src/bots/child-bots.ts',
                        'packages/chat-ui/src/mermaid.ts', 'packages/chat-ui/src/mermaid.web.ts',
                        'packages/chat-ui/src/markdown.ts', 'packages/chat-ui/src/markdown.web.tsx',
                        'packages/chat-ui/src/table-utils.ts', 'packages/chat-ui/src/text-direction.ts',
                        'packages/chat-ui/src/markdown-copy.tsx', 'packages/chat-ui/src/use-image-markup.ts',
                        'packages/adapters/src/media/image-markup.ts',
                        'apps/api/src/account/onboarding.ts', 'apps/api/src/threads/chat-export.ts',
                        'packages/ui-tokens/src', 'patches/zod@4.6.7.patch',
                        'apps/web/public/html-viewer.html', 'LICENSE', 'NOTICE'], check=True)
        with tarfile.open(archive) as source:
            source.extractall(root, filter='data')
        for name in ('NOTICE', 'LICENSE'):
            if (root / name).read_bytes() != (HERE / 'upstream' / name).read_bytes():
                raise ValueError('Review Page Kit attribution before building')
        for name in ('package.json', 'package-lock.json', 'bundle.mjs', 'market.mjs'):
            shutil.copy(HERE / 'kit' / name, root)
        subprocess.run(['npm', 'ci', '--ignore-scripts', '--no-fund', '--no-audit'], cwd=root, check=True)
        subprocess.run(['patch', '-s', '-p1', '-i', str(root / 'patches/zod@4.6.7.patch')],
                       cwd=root / 'node_modules/zod', check=True)
        dest = host / 'upstream/page-kit'
        dest.mkdir(parents=True)
        shutil.copy(HERE / 'kit/event-bundle.mjs', root)
        shutil.copy(HERE / 'kit/web-bundle.mjs', root)
        shutil.copy(HERE / 'kit/diagram-bundle.mjs', root)
        subprocess.run(['node', 'bundle.mjs', str(dest.resolve())], cwd=root, check=True)
        pdf = root / 'node_modules/pdfjs-dist'
        shutil.copy(pdf / 'LICENSE', dest / 'pdfjs-LICENSE.txt')
        client = host.parent / 'client'
        if client.is_dir():
            # Keep third-party viewer assets out of the DS-Bot component tree.
            # Ship the unmodified ESM + worker with their license at the same origin.
            vendor = client.parents[2] / 'app/ui/public/vendor/pdfjs-6.5.438'
            vendor.mkdir(parents=True)
            for filename in ('pdf.min.mjs', 'pdf.worker.min.mjs'):
                shutil.copy(pdf / 'build' / filename, vendor / filename)
            shutil.copy(pdf / 'LICENSE', vendor / 'LICENSE.txt')
            shutil.copy(dest / 'plugin-search.mjs', client / 'upstream/plugin-search.mjs')
            shutil.copy(dest / 'tool-access.mjs', client / 'upstream/tool-access.mjs')
            shutil.copy(dest / 'ticket-drag.mjs', client / 'upstream/ticket-drag.mjs')
            shutil.copy(dest / 'open-work-list.mjs', client / 'upstream/open-work-list.mjs')
            shutil.copy(dest / 'tickets.mjs', client / 'upstream/tickets.mjs')
            shutil.copy(dest / 'tool-steps.mjs', client / 'upstream/tool-steps.mjs')
            shutil.copy(dest / 'run-retry.mjs', client / 'upstream/run-retry.mjs')
            shutil.copy(dest / 'new-bot.mjs', client / 'upstream/new-bot.mjs')
            shutil.copy(dest / 'ask-choices.mjs', client / 'upstream/ask-choices.mjs')
            shutil.copy(dest / 'chat-links.mjs', client / 'upstream/chat-links.mjs')
            shutil.copy(dest / 'markdown-flow.mjs', client / 'upstream/markdown-flow.mjs')
            shutil.copy(dest / 'table-utils.mjs', client / 'upstream/table-utils.mjs')
            shutil.copy(dest / 'transcript-scroll.mjs', client / 'upstream/transcript-scroll.mjs')
            shutil.copy(dest / 'peer-history.mjs', client / 'upstream/peer-history.mjs')
            shutil.copy(dest / 'helper.mjs', client / 'upstream/helper.mjs')
            shutil.copy(dest / 'attachments.mjs', client / 'upstream/attachments.mjs')
            shutil.copy(dest / 'playback.mjs', client / 'upstream/playback.mjs')
            shutil.copy(dest / 'image-marks.mjs', client / 'upstream/image-marks.mjs')
            shutil.copy(dest / 'local-day.js', client / 'upstream/local-day.js')
        for name in ('LICENSE', 'NOTICE'):
            shutil.copy(root / name, dest)
        shutil.copy(root / 'apps/web/public/html-viewer.html', dest)
        (dest / 'source.txt').write_text(
            f'Rakazo https://github.com/elie222/rakazo/tree/{PIN}\n'
            'Page Kit, viewer, ui-tokens, core and contracts. Bundled for Hivebot with esbuild.\n'
            'See integrations/rakazo/kit/bundle.mjs for entry points and substitutions.\n'
            'Chat Markdown and filenames from apps/api/src/threads/chat-export.ts with local history instead of Prisma.\n'
            'PDF.js 6.5.438 (Mozilla Foundation) for local PDF rendering. See pdfjs-LICENSE.txt.\n'
            'Shopping: Exact product-cards, product-card and product-text, cart and restock prompts, public photo reader.\n'
            'Chat charts: chart-runtime, plot-spec, plot-catalog, chartViewerDocument with render status.\n'
            'Chat diagrams: packages/chat-ui/src/mermaid, mermaid.web, markdown, markdown.web and text-direction with DS-Bot colours in a sandbox.\n'
            'Chat tables: packages/chat-ui/src/{table-utils,text-direction,markdown-copy} and contracts/text/markdown-text with DS-Bot controls.\n'
            'Transcript: apps/web/src/lib/chat/transcript-scroll and packages/core/src/messages/time-separators with DS-Bot message anchors.\n'
            'Peer chat: packages/core/src/peers/peer-history and peer-messages with local DS-Bot ledger records.\n'
            'Groups: contracts spaces/groups, adapters bots/child-bots dissolution rule, API duplicateBotName, core display-name.\n'
            'Profile: apps/web/src/lib/bots/bot-profile-patch.ts, core sliceWellFormed.\n'
            'Instructions: packages/core/src/bots/instruction-diff.ts, messages/events.ts REDACTED_MARKER, contracts bot length.\n'
            'Chat model: apps/web/src/lib/models/composer-model-picker-preference.ts normalizeComposerModelPicker.\n'
            'Tasks: Exact board sources, ticket shape labels, priorities and statuses, ui-web useColumnDrag. Local transport.\n'
            'Team questions: contracts space link, core ask-kind and askSelection, web withSpaceHeaders and oRPC client.\n'
            'Tool steps: core messages/events.ts, routine-runs.ts, web tool-activity-view.ts and ToolActivityDisclosure.tsx.\n'
            'Chat helpers: packages/core/src/runs/run-state.ts helperCardState + STOPPED_HELPER_RESULT, web normalizeToolActivityEnabled.\n'
            'Skill teaching: core skills/teach-playbook and teach-recording, contracts/skills/taught-skills.\n'
            'Agent import: core agent-import, skills/agent-skill and contracts. Local parsing only.\n'
            'AI data sharing: contracts account/ai-consent. Server decisions only.\n'
            'Bot templates: contracts bots/bot-template, core agent-import/credentials, skills/agent-skill, bots/bot-templates and i18n zh-CN names, summaries and samples.\n'
            'Skills: API skill-directory search, core debounce and filters. Desktop opt-in only.\n'
            'Marketplace: plugin catalog, parser, marketplace, preview, skill packs and example plugin sources.\n'
            'Tool servers: API mcpConnectedPrompt, core mcpToolAccess, humanizeToolName and appToolLabel, contracts McpToolNamesSchema.\n'
            'Memory suggestions: DB pending limit and duplicate rule, adapters prompts, core credentials and contracts bot-memory.\n'
            'Open work: adapters scratchpad-tools, scratchpad-context formatter and prompt, core open-work-list and contracts scratchpad.\n'
            'Chat files: inferAttachmentMimeType, file-preview-selection, speech-rate, threads/attachments.\n'
            'Chat video: ArtifactFileCard useArtifactPlayback (abortable DS reads), threads/attachments.\n'
            'Image marks: contracts, adapters/media/image-markup, chat-ui hook, API render slots.\n'
            'DS-Bot supplies React, sharp, staging and sending. Unsent cleanup is best effort.\n'
            'Image skip selection and model marker from packages/core/src/messages/attachments and attachments.prompt.\n'
            'Event protocol, discovery, filter, file comparison and watch logic adapted from packages/adapters and core.\n'
            'HTTPS and restock checks use Rakazo web/network adapters, routine comparators and parsers.\n'
            'Hivebot replaces server logging, rejects TLS overrides and omits credentialed requests.\n'
            'Command and read-only tool watches use Rakazo item comparisons, argument resolution and approval checks.\n'
            'local-day.js uses the unmodified upstream calendar date calculations.\n'
            'Hivebot records.js adds a Record details button to the desktop-only RecordEditor.\n'
            'The desktop supplies a local theme and a restricted set of host actions.\n'
        )
