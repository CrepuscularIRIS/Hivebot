"""Recreate Windows Git line endings without changing the working copy or global config."""
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile

base = Path("work/p10-product-polish")
launchers = ["Install-Hivebot.cmd", "Start-Hivebot.cmd", "Open-Link.cmd", "Window-Hivebot.cmd"]
evidence = ("share-in", "demo-local", "demo-local/3a37da5b0", "model-probe", "desktop-recovery", "gateway-status",
            "grok-ui", "inbox", "spaces", "team-members", "organization", "organization-vault", "visual-loop", "agent-cu", "template-share", "team-auth", "team-account", "team-consent", "team-referral", "deep-links", "side-chat", "team-feedback", "live-settings", "team-mail", "dictation", "mail-review", "local-4", "local4-p0")
# The original theme manifest also names six inputs outside its evidence folder.
theme_inputs = ("downloads/hivebot-sand.zip", "plugins/hivebot-motion/manifest.json",
                "plugins/hivebot-motion/motion.mjs", "plugins/hivebot-sand/theme.json",
                "plugins/hivebot-sand/theme.css", "plugins/hivebot-sand/build.py")
targets = [*launchers, *theme_inputs, "install.sh", "integrations/windows/*.sh", "integrations/rakazo/*.sh",
           str(base / "*.sh"), *(str(base / name) for name in evidence)]
names = subprocess.check_output(["git", "ls-files", "-z", "--", *targets])
with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp).resolve()
    subprocess.run(["git", "-c", "core.autocrlf=true", "checkout-index", "--stdin", "-z",
                    "--prefix=" + out.as_posix() + "/"], input=names, check=True)
    for name in launchers:
        data = (out / name).read_bytes()
        assert b"\r\n" in data and b"\n" not in data.replace(b"\r\n", b""), name
    scripts = list(out.rglob("*.sh"))
    assert out / base / "quiet-replay/run.sh" in scripts
    for script in scripts:
        assert b"\r\n" not in script.read_bytes(), script.relative_to(out)
    count = 0
    for case in evidence:
        folder = out / base / case
        for line in (folder / "SHA256SUMS").read_text(encoding="utf8").splitlines():
            digest, filename = line.split("  ", 1)
            item = (folder / filename).resolve()
            scoped = folder in item.parents or (
                case == "grok-ui" and item.relative_to(out).as_posix() in theme_inputs)
            assert scoped and sha256(item.read_bytes()).hexdigest() == digest, (case, filename)
            count += 1
    print(f"PASS core.autocrlf=true: {len(launchers)} CRLF launchers, {len(scripts)} LF scripts, {count} evidence files")
