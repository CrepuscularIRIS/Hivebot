"""Read the installed desktop manifests before any profile, keys or Host are opened."""

import argparse
import json
from pathlib import Path
import re
import sys

BASE = "0.4.15"
ENGINE = "0.3.0-rc.5"
NODE = "24.24.0"
LEGACY = "0.2.2-rc.5"


def read(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except (OSError, ValueError, RecursionError):
        pass
    return {}


def check(root, allow_legacy=False):
    app = root / "resources/app"
    package = read(app / "package.json")
    dependencies = package.get("dependencies")
    requested = (
        dependencies.get("@deepseek-ai/dsh") if isinstance(dependencies, dict) else None
    )
    stamp = app / "hive-engine.json"
    manifest = read(stamp)
    legacy = (
        allow_legacy
        and requested == LEGACY
        and not stamp.exists()
        and not (app / "src/hive_spaces.py").exists()
    )
    dsh = LEGACY if legacy else ENGINE
    checks = [
        ("DS-Bot", BASE, package.get("version")),
        (
            "DS-Bot host",
            BASE,
            read(app / "node_modules/ds-bot/package.json").get("version"),
        ),
        ("DSH dependency", dsh, requested),
        (
            "DSH",
            dsh,
            read(app / "node_modules/@deepseek-ai/dsh/package.json").get("version"),
        ),
    ]
    if not legacy:
        checks.extend(
            [
                ("DSH build", ENGINE, manifest.get("dsh")),
                ("Node build", NODE, manifest.get("node")),
            ]
        )
    for component, expected, actual in checks:
        if actual != expected:
            # Never dump arbitrary strings or whole manifests to a shared terminal.
            value = (
                actual
                if isinstance(actual, str)
                and re.fullmatch(r"\d{1,3}\.\d{1,3}\.\d{1,3}(?:-rc\.\d{1,3})?", actual)
                else "unknown"
            )
            raise ValueError(f"{component} version {value}, expected {expected}")
    return dsh


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("app", type=Path)
    parser.add_argument("--windows", action="store_true")
    args = parser.parse_args()
    try:
        version = check(args.app, allow_legacy=not args.windows)
    except ValueError as error:
        fix = (
            "Run Install-Hivebot.cmd from the updated checkout or extracted ZIP, then Doctor.cmd from the ZIP."
            if args.windows
            else "Use a compatible release or rebuild with --engine03 in a fresh directory."
        )
        print(
            f"Hivebot: {error}. Required DS-Bot {BASE} + DSH {ENGINE}. {fix}",
            file=sys.stderr,
        )
        return 1
    print(f"Hivebot runtime manifests: DS-Bot {BASE} + DSH {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
