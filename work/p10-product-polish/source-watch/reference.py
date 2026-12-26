"""Run complete upstream describe blocks against the actual installed reader exports."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

sha="ed5775f18219387c9f31d97cae4e241a1c96ea2e"
repo,kit=map(Path,sys.argv[1:3])

def source(path):
    return subprocess.check_output(["git","-C",repo,"show",sha+":packages/"+path+".test.ts"],text=True)

def group(text,name):
    start=text.index('describe("'+name+'"')
    end=text.find('\ndescribe("',start+1)
    return text[start:end if end>=0 else None]+"\n"

with TemporaryDirectory(prefix="source-reference-") as tmp:
    root=Path(tmp)
    for name in ("compiler.cjs","web.cjs"):
        root.joinpath(name).write_bytes(kit.joinpath(name).read_bytes())
    path="adapters/src/routines/routine-watch"
    watch=source(path)
    policy=source("core/src/runs/action-approval")
    args=source(path+"-args")
    header='import {describe,expect,it} from "vitest";\n'
    root.joinpath("reading.test.ts").write_text(header+
        'import compiler from "./compiler.cjs";\n'
        'const {readItems,toolResultText,compareReading,describeEntryChanges,stableStringify,MAX_TRACKED_ENTRIES}=compiler;\n'
        +next(line for line in watch.splitlines() if line.startswith("const NOW ="))+"\n"
        +"".join(group(watch,name) for name in ["compareReading","compareReading with a condition",
            "describeEntryChanges","stableStringify","toolResultText","readItems","overlapping tracked identities"]))
    root.joinpath("policy.test.ts").write_text(header+
        'import web from "./web.cjs"; const {watchToolRefusal,resolveWatchArgs}=web;\n'
        +group(policy,"watchToolRefusal")+group(args,"resolveWatchArgs"))
    subprocess.run(["npm","install","--no-fund","--no-audit","--ignore-scripts","--save-exact","vitest@5.1.2"],cwd=root,check=True)
    subprocess.run(["node_modules/.bin/vitest","run","--maxWorkers=1","--no-color"],cwd=root,check=True)
