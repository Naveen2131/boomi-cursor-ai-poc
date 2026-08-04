"""Backward-compatible entry point — prefer: python scripts/generate_boomi_checklist.py"""

from __future__ import annotations

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from scripts.generate_boomi_checklist import main

    main()
