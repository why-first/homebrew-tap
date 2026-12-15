"""Run Homebrew's style check on every formula without switching on developer mode for good."""

import os
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    brew = shutil.which("brew")
    if brew is None:
        print("ERROR: brew is not on PATH", file=sys.stderr)
        return 2
    formulae = sorted(str(path) for path in Path("Formula").glob("*.rb"))
    if not formulae:
        print("ERROR: no formula in Formula/", file=sys.stderr)
        return 2
    # brew style switches developer mode on permanently unless the variable is set for the call.
    environment = {**os.environ, "HOMEBREW_DEVELOPER": "1", "HOMEBREW_NO_AUTO_UPDATE": "1"}
    result = subprocess.run([brew, "style", *formulae], env=environment, check=False)
    return 0 if result.returncode == 0 else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as error:  # A crash is a technical failure, never a FAIL verdict.
        print(f"ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(2) from error
