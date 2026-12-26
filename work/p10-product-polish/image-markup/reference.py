"""Run the pinned adapter tests against the installed renderer and its native sharp."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys

sha = "ed5775f18219387c9f31d97cae4e241a1c96ea2e"
repo, app = map(Path, sys.argv[1:3])
modules = app.resolve() / "resources/app/node_modules"
kit = modules / "ds-bot/src/host/upstream/page-kit"
test = subprocess.check_output(["git", "-C", repo, "show", sha + ":packages/adapters/src/media/image-markup.test.ts"], text=True)
assert test.count("\nit(") == 7
with TemporaryDirectory(prefix="image-render-reference-") as tmp:
    root = Path(tmp)
    (root / "image-render.cjs").symlink_to(kit / "image-render.cjs")
    (root / "render.test.ts").write_text(test.replace(
        'import { ImageMarkupError, imageMarkupSvg, renderImageMarkup } from "./image-markup.js";',
        'import renderer from "./image-render.cjs";\nconst { ImageMarkupError, imageMarkupSvg, renderImageMarkup } = renderer;'))
    subprocess.run(["npm","install","--no-fund","--no-audit","--ignore-scripts","--save-exact","vitest@5.1.2"],cwd=root,check=True)
    (root / "node_modules/sharp").symlink_to(modules / "sharp", target_is_directory=True)
    subprocess.run(["node_modules/.bin/vitest","run","--maxWorkers=1","--no-color","--reporter=verbose"],cwd=root,check=True)
