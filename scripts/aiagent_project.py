"""Bootstrap and compare an AIAgent project copy without overwriting project files."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
from pathlib import Path
import shutil
import sys
from typing import Sequence


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_ROOT = ROOT / "templates" / "project"
METADATA_PATH = Path(".aiagent") / "bootstrap.json"


class ProjectCommandError(Exception):
    """Raised when a project-copy command cannot safely complete."""


def configure_logging(quiet: bool) -> None:
    """Configure timestamped diagnostics without exposing file content."""
    logging.basicConfig(
        format="%(asctime)s %(levelname)s %(message)s",
        level=logging.WARNING if quiet else logging.INFO,
    )


def template_files() -> list[Path]:
    """Return the allowlisted project payload files in stable order."""
    return sorted(
        path.relative_to(TEMPLATE_ROOT)
        for path in TEMPLATE_ROOT.rglob("*")
        if path.is_file() and path.relative_to(TEMPLATE_ROOT) != METADATA_PATH
    )


def load_template_metadata() -> dict[str, object]:
    """Load the source metadata distributed with the project template."""
    try:
        return json.loads((TEMPLATE_ROOT / METADATA_PATH).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ProjectCommandError("Template metadata is unavailable or invalid.") from error


def ensure_target_is_safe(target: Path, files: Sequence[Path]) -> None:
    """Reject bootstrap when it would overwrite an existing project file."""
    conflicts = [str(path) for path in files if (target / path).exists()]
    if conflicts:
        raise ProjectCommandError(
            "Bootstrap refused because project files already exist: "
            + ", ".join(conflicts)
        )


def bootstrap(target: Path) -> None:
    """Copy the generic payload and write source version/file metadata."""
    files = template_files()
    if not target.parent.exists():
        raise ProjectCommandError("The target parent directory does not exist.")
    ensure_target_is_safe(target, [*files, METADATA_PATH])

    target.mkdir(exist_ok=True)
    for relative_path in files:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(TEMPLATE_ROOT / relative_path, destination)

    metadata = load_template_metadata()
    metadata["managed_files"] = [path.as_posix() for path in files]
    metadata_destination = target / METADATA_PATH
    metadata_destination.parent.mkdir(parents=True, exist_ok=True)
    metadata_destination.write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    logging.info("Bootstrapped %d file(s) into %s.", len(files), target)


def file_hash(path: Path) -> str:
    """Return the SHA-256 digest used to compare a project copy safely."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def diff_project_copy(target: Path) -> bool:
    """Report project files that differ from the currently installed template."""
    metadata_path = target / METADATA_PATH
    if not metadata_path.is_file():
        raise ProjectCommandError("Bootstrap metadata was not found in the target project.")

    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ProjectCommandError("Metadata is unavailable or invalid.") from error
    managed_files = metadata.get("managed_files")
    if not isinstance(managed_files, list) or not all(
        isinstance(path, str) for path in managed_files
    ):
        raise ProjectCommandError("Bootstrap metadata has no valid managed file list.")

    differences = []
    for file_name in managed_files:
        relative_path = Path(file_name)
        template_file = TEMPLATE_ROOT / relative_path
        project_file = target / relative_path
        if not project_file.is_file() or not template_file.is_file():
            differences.append(file_name)
        elif file_hash(project_file) != file_hash(template_file):
            differences.append(file_name)

    if differences:
        logging.info("Differences detected in %d managed file(s).", len(differences))
        print("Differences detected:")
        print("\n".join(differences))
        return True
    logging.info("No differences detected.")
    print("No differences detected.")
    return False


def parse_arguments(arguments: Sequence[str]) -> argparse.Namespace:
    """Parse explicit, local-only project copy commands."""
    parser = argparse.ArgumentParser(
        description="Bootstrap or compare an AIAgent project copy."
    )
    parser.add_argument("command", choices=("bootstrap", "diff"))
    parser.add_argument("target", type=Path)
    parser.add_argument("--quiet", action="store_true")
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the requested project-copy command with safe failures."""
    parsed = parse_arguments(sys.argv[1:] if arguments is None else arguments)
    configure_logging(parsed.quiet)
    try:
        if parsed.command == "bootstrap":
            bootstrap(parsed.target.resolve())
            return 0
        return 1 if diff_project_copy(parsed.target.resolve()) else 0
    except (json.JSONDecodeError, ProjectCommandError) as error:
        logging.error("%s", error)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
