"""Fetch a Boomi component XML via the Platform API (Phase 2)."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

from boomi_api import BoomiApiError, fetch_component_xml, load_config, save_component_xml


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download a Boomi component XML using the Platform API"
    )
    parser.add_argument(
        "component_id",
        help="Component UUID from Boomi Revision History (e.g. a1b2c3d4-e5f6-...)",
    )
    parser.add_argument(
        "--version",
        help="Optional component version number (uses latest if omitted)",
    )
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Run analyze_process_export.py on the downloaded XML",
    )
    parser.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="Path to .env file (default: repo root .env)",
    )
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    env_path = args.env_file or repo_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    else:
        load_dotenv()

    try:
        config = load_config()
        xml_text = fetch_component_xml(config, args.component_id, version=args.version)
        out_path = save_component_xml(config, args.component_id, xml_text)
    except BoomiApiError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Downloaded: {out_path}")
    print(f"  Component ID: {args.component_id}")
    if args.version:
        print(f"  Version: {args.version}")

    if args.analyze:
        analyzer = repo_root / "scripts" / "analyze_process_export.py"
        print(f"Analyzing: {out_path}")
        result = subprocess.run(
            [sys.executable, str(analyzer), str(out_path)],
            check=False,
        )
        sys.exit(result.returncode)


if __name__ == "__main__":
    main()
