#!/usr/bin/env python3
"""Run the portable CLI without installing the package."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from upaw.cli import main
raise SystemExit(main())
