#!/usr/bin/env python3
"""Install design-studio into the skills folder of one or more agents.

    python install.py                 # every agent whose home folder exists
    python install.py claude codex    # only these
An existing copy is moved to ~/.design-studio-backup/ first.
"""
import shutil, sys, time
from pathlib import Path

HOME = Path.home()
SRC = Path(__file__).resolve().parent / "design-studio"
TARGETS = {  # name: (folder that shows the agent is present, skills folder)
    "claude": (".claude", ".claude/skills"),
    "codex": (".codex", ".agents/skills"),
    "antigravity": (".gemini/antigravity", ".gemini/config/skills"),
    "antigravity-cli": (".gemini/antigravity-cli", ".gemini/antigravity-cli/skills"),
    "gemini": (".gemini", ".gemini/skills"),
}


def main():
    names = sys.argv[1:] or [n for n, (mark, _) in TARGETS.items() if (HOME / mark).exists()]
    unknown = [n for n in names if n not in TARGETS]
    if unknown or not names:
        sys.exit(f"Choose from: {', '.join(TARGETS)}")
    for n in names:
        dst = HOME / TARGETS[n][1] / "design-studio"
        if dst.exists():
            old = HOME / ".design-studio-backup" / f"{n}-{time.strftime('%Y%m%d-%H%M%S')}"
            old.parent.mkdir(exist_ok=True)
            shutil.move(str(dst), str(old))
            print(f"{n}: previous copy moved to {old}")
        shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns("__pycache__"))
        print(f"{n}: installed to {dst}")


if __name__ == "__main__":
    main()
