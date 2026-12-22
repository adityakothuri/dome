"""Where this computer keeps the programs the scripts call (macOS, Windows, Linux).
Override with environment variables: ORCA (the slicer program), ORCA_PROFILES (its profiles/BBL folder), CHROME (Chrome or Edge)."""
import os
import shutil
from pathlib import Path


def _first(env, candidates, names=()):
    if os.environ.get(env):
        return os.environ[env]
    for c in candidates:
        if Path(c).exists():
            return str(c)
    for n in names:
        if shutil.which(n):
            return shutil.which(n)
    return f"{env}-not-found"                          # a call then fails naming the variable to set


_PF = [Path(os.environ[k]) for k in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA") if os.environ.get(k)]
ORCA = _first("ORCA", ["/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer", *(p / "OrcaSlicer" / "orca-slicer.exe" for p in _PF)],
              ("orca-slicer", "OrcaSlicer"))
ORCA_PROFILES = _first("ORCA_PROFILES", ["/Applications/OrcaSlicer.app/Contents/Resources/profiles/BBL",
                                         Path(ORCA).parent / "resources" / "profiles" / "BBL", "/usr/share/OrcaSlicer/profiles/BBL"])
CHROME = _first("CHROME", ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", *(p / "Google" / "Chrome" / "Application" / "chrome.exe" for p in _PF),
                           *(p / "Microsoft" / "Edge" / "Application" / "msedge.exe" for p in _PF)], ("google-chrome", "chromium", "chrome", "msedge"))
