"""Use the installed Electron picker in an isolated Xvfb session at fractional scale."""

import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(root / "integrations/windows-native"))
from point_smoke import Point, api, execute, expect, verify


class Scale(Point):
    def exercise(self, p, cdp, output):
        lead = api(p, "state", since=0)["mainBotId"]
        api(p, "update-bot", id=lead, model="litellm/ui-replay")
        p.wait_for_timeout(1200)
        p.bring_to_front()
        metrics = p.evaluate("()=>[devicePixelRatio,screen.width,screen.height]")
        assert abs(metrics[0] - scale) < 0.01, metrics
        for x, y in ((0.5, 0.5), (0.06, 0.08), (0.94, 0.92)):
            p.get_by_role("button", name="Point and ask").click()
            p.get_by_role("button", name="Choose a display").click()
            p.wait_for_timeout(800)
            verify()
            subprocess.run(["xdotool", "key", "--delay", "95", "End", "Return"], check=True)
            ui = p.locator(".hv-point-stage:not(.hv-point-source)")
            img = ui.locator("img")
            expect(img).to_be_visible()
            # The native dialog scales in. Measure its final rectangle, not the opening frame.
            img.evaluate(
                "el=>Promise.all(document.getAnimations().filter(a=>a.effect.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>{})))"
            )
            img.click(trial=True)
            w, h = img.evaluate("el=>[el.naturalWidth,el.naturalHeight]")
            assert abs(w - metrics[1] * scale) <= 3 and abs(h - metrics[2] * scale) <= 3, (metrics, w, h)
            box = img.bounding_box()
            ratio = min(box["width"] / w, box["height"] / h)
            img.click(
                position={
                    "x": box["width"] / 2 + (x - 0.5) * w * ratio,
                    "y": box["height"] / 2 + (y - 0.5) * h * ratio,
                }
            )
            canvas = ui.locator("canvas")
            expect(canvas).to_be_visible()
            # Read the actual rasterized annotation, independently of the UI's crop function.
            cx, cy, count = canvas.evaluate("""c=>{
              const p=c.getContext('2d').getImageData(0,0,c.width,c.height).data
              let sx=0,sy=0,n=0
              for(let k=0;k<p.length;k+=4)if(p[k]===215&&p[k+1]===46&&p[k+2]===67){
                sx+=(k/4)%c.width;sy+=Math.floor((k/4)/c.width);n++
              }
              return [sx/n,sy/n,n]
            }""")
            assert count > 100, (cx, cy, count)
            expected = [min(x * w, max(320, 640 - (1 - x) * w)), min(y * h, max(180, 360 - (1 - y) * h))]
            assert abs(cx - expected[0]) < 5 and abs(cy - expected[1]) < 5, (
                metrics,
                w,
                h,
                expected,
                cx,
                cy,
            )
            print(
                f"PASS DPR {scale} display {w}x{h} at {x},{y} mark {cx:.1f},{cy:.1f} expected {expected[0]:.1f},{expected[1]:.1f}",
                flush=True,
            )
            if x > 0.9:
                p.screenshot(path=output / "corner.png")
            ui.get_by_text("Cancel", exact=True).click()
            expect(ui).to_have_count(0)
            assert not p.locator('.dsb-composer img[src^="blob:"]').count()
        assert not api(p, "state", since=0)["computer"]["enabled"]
        print("PASS cancelled all three reviews, no draft or CU activation", flush=True)


if __name__ == "__main__":
    if not sys.flags.isolated or sys.flags.optimize or len(sys.argv) != 4:
        raise SystemExit("Use quiet-replay/run.sh --hidpi python -IB point_scale.py OUT EXE SCALE")
    verify()
    scale = float(sys.argv[3])
    if scale not in (1, 1.25, 1.5, 2):
        raise ValueError("Unsupported test factor")
    with tempfile.TemporaryDirectory() as folder:
        exe = Path(sys.argv[2]).resolve(strict=True)
        wrapper = Path(folder) / "electron"
        wrapper.write_text(
            "#!/bin/sh\nexec "
            + shlex.quote(str(exe))
            + " --force-device-scale-factor="
            + str(scale)
            + ' "$@"\n'
        )
        wrapper.chmod(0o700)
        sys.argv[2] = str(wrapper)
        wm = Path(shutil.which("fluxbox"))
        env = dict(os.environ, LD_LIBRARY_PATH=str(wm.parent.parent / "lib/x86_64-linux-gnu"))
        process = subprocess.Popen([wm], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            execute(Scale())
        finally:
            process.terminate()
            try:
                process.wait(timeout=6)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
