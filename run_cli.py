"""Zero-install cross-directory CLI entry point for Study Notes Obsidian Workflow."""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = str(Path(__file__).resolve().parent)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from study_notes.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
