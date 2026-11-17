#!/usr/bin/env python3
"""Synchronize plugin manifest versions from CHANGELOG.md.

Single Source of Truth: CHANGELOG.md top heading.
Target manifests:
  - .claude-plugin/plugin.json
  - .codex-plugin/plugin.json
  - .antigravity-plugin/plugin.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


CHANGELOG_VERSION_PATTERN = re.compile(r"^##\s*\[?(\d+\.\d+\.\d+)\]?", re.MULTILINE)
RELATIVE_MANIFEST_PATHS = (
    Path(".claude-plugin/plugin.json"),
    Path(".codex-plugin/plugin.json"),
    Path(".antigravity-plugin/plugin.json"),
)


def extract_latest_version(changelog_text: str) -> str:
    """Extract the first SemVer version heading from CHANGELOG content."""
    match = CHANGELOG_VERSION_PATTERN.search(changelog_text)
    if not match:
        raise ValueError("No valid SemVer heading (e.g. '## 0.1.2') found in CHANGELOG.md")
    return match.group(1)


def check_manifest_sync(repo_root: Path) -> tuple[bool, str, list[str]]:
    """Verify whether manifests match CHANGELOG.md version.

    Returns (is_synced, changelog_version, details).
    """
    changelog_path = repo_root / "CHANGELOG.md"
    if not changelog_path.is_file():
        raise FileNotFoundError(f"CHANGELOG.md not found at {changelog_path}")

    target_version = extract_latest_version(changelog_path.read_text(encoding="utf-8"))
    details: list[str] = []
    is_synced = True

    for relative_path in RELATIVE_MANIFEST_PATHS:
        manifest_path = repo_root / relative_path
        if not manifest_path.is_file():
            is_synced = False
            details.append(f"MISSING: {relative_path}")
            continue

        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            current_version = data.get("version")
            if current_version != target_version:
                is_synced = False
                details.append(f"MISMATCH: {relative_path} (current: '{current_version}', expected: '{target_version}')")
            else:
                details.append(f"OK: {relative_path} ({current_version})")
        except Exception as exc:
            is_synced = False
            details.append(f"ERROR: {relative_path} ({exc})")

    return is_synced, target_version, details


def sync_manifests(repo_root: Path) -> tuple[str, list[str]]:
    """Update manifest files with version from CHANGELOG.md.

    Returns (synced_version, updated_paths).
    """
    changelog_path = repo_root / "CHANGELOG.md"
    if not changelog_path.is_file():
        raise FileNotFoundError(f"CHANGELOG.md not found at {changelog_path}")

    target_version = extract_latest_version(changelog_path.read_text(encoding="utf-8"))
    updated: list[str] = []

    for relative_path in RELATIVE_MANIFEST_PATHS:
        manifest_path = repo_root / relative_path
        if not manifest_path.is_file():
            raise FileNotFoundError(f"Manifest not found: {manifest_path}")

        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        if data.get("version") != target_version:
            data["version"] = target_version
            manifest_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            updated.append(f"UPDATED: {relative_path} -> {target_version}")
        else:
            updated.append(f"UNCHANGED: {relative_path} (already {target_version})")

    return target_version, updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Synchronize .claude-plugin/plugin.json, .codex-plugin/plugin.json, and .antigravity-plugin/plugin.json from CHANGELOG.md."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--check",
        action="store_true",
        help="Only check whether manifests match CHANGELOG.md without modifying files.",
    )
    group.add_argument(
        "--write",
        action="store_true",
        default=True,
        help="Write CHANGELOG.md version to manifests if out of sync (default action).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Custom repository root path (defaults to auto-detected repository parent directory).",
    )

    args = parser.parse_args(argv)
    repo_root = args.repo_root or Path(__file__).resolve().parents[1]

    try:
        if args.check:
            is_synced, version, details = check_manifest_sync(repo_root)
            for line in details:
                print(f"[{'PASS' if line.startswith('OK') else 'FAIL'}] {line}")
            if is_synced:
                print(f"SUCCESS: All manifests are synchronized with CHANGELOG.md version {version}.")
                return 0
            print(f"FAILURE: Manifests out of sync with CHANGELOG.md version {version}.", file=sys.stderr)
            return 1

        version, results = sync_manifests(repo_root)
        for line in results:
            print(f"[SYNC] {line}")
        print(f"SUCCESS: Manifest versions synchronized to {version}.")
        return 0

    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
