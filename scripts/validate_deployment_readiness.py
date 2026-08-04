"""Validate Boomi deployment checklist readiness from a JSON summary."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Items that must be Done before PROD deploy (by checklist ID prefix or exact ID)
BLOCKING_IDS = {
    "P-01",  # UAT sign-off
    "P-03",  # CAB approval
    "C-03",  # Connection tests
    "B-01",  # Rollback package
    "R-02",  # Runtime health
    "P-06",  # In-flight drained
}

BLOCKING_KEYWORDS = ("sign-off", "cab", "connection test", "rollback package", "health check")


def load_summary(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def is_blocking(item: dict) -> bool:
    item_id = item.get("id", "")
    if item_id in BLOCKING_IDS:
        return True
    label = (item.get("checklist_item") or "").lower()
    return any(kw in label for kw in BLOCKING_KEYWORDS)


def validate(summary: dict) -> tuple[bool, list[str], list[str], list[str]]:
    items = summary.get("items", [])
    blocking_failures: list[str] = []
    warnings: list[str] = []
    ok_count = 0

    for item in items:
        status = item.get("status", "Pending")
        item_id = item.get("id", "?")
        label = item.get("checklist_item", "Unknown")

        if status == "Done":
            ok_count += 1
            continue

        if status == "N/A":
            continue

        entry = f"{item_id}: {label} [{status}]"

        if is_blocking(item):
            blocking_failures.append(entry)
        elif status in ("Pending", "In Progress"):
            warnings.append(entry)

    go = len(blocking_failures) == 0
    return go, blocking_failures, warnings, [f"{ok_count}/{len(items)} items Done"]


def print_report(go: bool, blocking: list[str], warnings: list[str], stats: list[str]) -> None:
    verdict = "GO" if go else "NO-GO"
    print(f"\n{'=' * 60}")
    print(f"  DEPLOYMENT READINESS: {verdict}")
    print(f"{'=' * 60}\n")

    for s in stats:
        print(f"  {s}")

    if blocking:
        print("\n  BLOCKING (must complete before PROD):")
        for b in blocking:
            print(f"    ✗ {b}")

    if warnings:
        print("\n  WARNINGS (review before deploy):")
        for w in warnings:
            print(f"    ⚠ {w}")

    if go and not warnings:
        print("\n  All blocking items complete. Proceed with deploy steps.")
    elif go:
        print("\n  Blocking items OK, but review warnings above.")
    else:
        print("\n  Do NOT deploy to PROD until blocking items are resolved.")

    print()


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate deployment checklist readiness")
    parser.add_argument(
        "--summary",
        type=Path,
        required=True,
        help="Path to checklist_summary.json",
    )
    args = parser.parse_args()

    if not args.summary.exists():
        raise SystemExit(f"Summary file not found: {args.summary}")

    summary = load_summary(args.summary)
    go, blocking, warnings, stats = validate(summary)
    print_report(go, blocking, warnings, stats)
    sys.exit(0 if go else 1)


if __name__ == "__main__":
    main()
