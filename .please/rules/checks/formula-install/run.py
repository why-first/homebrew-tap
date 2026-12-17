"""Install, test and audit every formula of the tap on this machine, as a user's brew install would."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

TAP = "why-first/tap"


def main() -> int:
    brew = shutil.which("brew")
    if brew is None:
        print("ERROR: brew is not on PATH", file=sys.stderr)
        return 2
    formulae = sorted(f"{TAP}/{path.stem}" for path in Path("Formula").glob("*.rb"))
    if not formulae:
        print("ERROR: no formula in Formula/", file=sys.stderr)
        return 2
    taps = subprocess.run([brew, "tap"], capture_output=True, text=True, check=True).stdout.split()
    if TAP not in taps:
        print(f"ERROR: the tap {TAP} is not installed", file=sys.stderr)
        return 2
    environment = {**os.environ, "HOMEBREW_NO_AUTO_UPDATE": "1", "HOMEBREW_NO_INSTALL_CLEANUP": "1"}
    steps = (
        ("install", [brew, "install", "--formula", *formulae]),
        ("test", [brew, "test", *formulae]),
        ("audit", [brew, "audit", "--strict", "--online", "--formula", *formulae]),
    )
    for step, command in steps:
        if subprocess.run(command, env=environment, check=False).returncode != 0:
            print(f"FAIL: brew {step} of {', '.join(formulae)}")
            return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # A crash is a technical failure, never a FAIL verdict.
        print(f"ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(2) from error
