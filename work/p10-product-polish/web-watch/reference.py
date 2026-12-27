"""Execute the original product parser and comparison tests against the installed bundle."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

sha="ed5775f18219387c9f31d97cae4e241a1c96ea2e"
repo,kit=map(Path,sys.argv[1:3])

def source(path):
    return subprocess.check_output(["git","-C",repo,"show",sha+":packages/"+path+".ts"],text=True)

with TemporaryDirectory(prefix="watch-reference-") as tmp:
    root=Path(tmp)
    root.joinpath("web.cjs").write_bytes(kit.joinpath("web.cjs").read_bytes())
    root.joinpath("timing.ts").write_text(source("contracts/src/testing/timing.test-support"))
    prefix="adapters/src/routines/routine-restock-"
    page=source(prefix+"page.test")
    root.joinpath("page.test.ts").write_text(page.replace("@rakazo/contracts/test-timing","./timing.ts")
        .replace('import { readRestockPage } from "./routine-restock-page.js";',
                 'import web from "./web.cjs"; const {readRestockPage}=web;'))
    checks=source(prefix+"watch.test")
    root.joinpath("compare.test.ts").write_text(
        'import {describe,expect,it} from "vitest"; import web from "./web.cjs";\n'
        'const {compareRestockObservation,RoutineWatchError}=web;\n'
        +checks[checks.index("const now ="):checks.index("const publicResolver")]
        +checks[checks.index("const seen ="):checks.index('describe("restock watches"')])
    subprocess.run(["npm","install","--no-fund","--no-audit","--ignore-scripts","--save-exact","vitest@5.1.2"],cwd=root,check=True)
    subprocess.run(["node_modules/.bin/vitest","run","--maxWorkers=1","--no-color"],cwd=root,check=True)
