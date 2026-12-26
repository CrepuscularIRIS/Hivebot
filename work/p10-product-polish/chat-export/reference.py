"""Run the seven upstream rendering and filename tests. The Prisma query is replaced by DS-Bot."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

sha = "ed5775f18219387c9f31d97cae4e241a1c96ea2e"
repo, kit = map(Path, sys.argv[1:3])
source = subprocess.check_output(["git", "-C", repo, "show", sha + ":apps/api/src/threads/chat-export.test.ts"], text=True)
query = source.index('  it("renders replies')
cases = source.index('  it("writes each message')
assert source.count("  it(") == 8 and source[cases:].count("  it(") == 7
with TemporaryDirectory(prefix="chat-export-reference-") as tmp:
    root = Path(tmp)
    (root / "compiler.cjs").write_bytes((kit / "compiler.cjs").read_bytes())
    (root / "chat.test.ts").write_text('import {describe, expect, it} from "vitest";\n'
        'import compiler from "./compiler.cjs";\n'
        'const {chatExportFileName, chatMarkdown} = compiler;\n'
        + source[source.index("const message ="):query] + source[cases:])
    subprocess.run(["npm","install","--no-fund","--no-audit","--ignore-scripts","--save-exact","vitest@5.1.2"],cwd=root,check=True)
    subprocess.run(["node_modules/.bin/vitest","run","--maxWorkers=1","--no-color","--reporter=verbose"],cwd=root,check=True)
