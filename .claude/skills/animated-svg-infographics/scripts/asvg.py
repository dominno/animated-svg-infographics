#!/usr/bin/env python3
"""Portable entry point relative to the installed skill directory."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from animated_svg.cli.main import main

if __name__ == "__main__":
    raise SystemExit(main())
