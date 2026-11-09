import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/aiagent_project.py"


class ProjectCliTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CLI), *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_bootstrap_copies_payload_and_writes_managed_file_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "project"

            result = self.run_cli("bootstrap", str(target))

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((target / "AGENTS.md").is_file())
            metadata = json.loads(
                (target / ".aiagent/bootstrap.json").read_text(encoding="utf-8")
            )
            self.assertEqual(metadata["source_version"], "0.1.0")
            self.assertIn("AGENTS.md", metadata["managed_files"])

    def test_bootstrap_refuses_to_overwrite_existing_project_file(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "project"
            target.mkdir()
            agents_file = target / "AGENTS.md"
            agents_file.write_text("project policy\n", encoding="utf-8")

            result = self.run_cli("bootstrap", str(target))

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(agents_file.read_text(encoding="utf-8"), "project policy\n")

    def test_bootstrap_refuses_to_overwrite_existing_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "project"
            metadata_file = target / ".aiagent/bootstrap.json"
            metadata_file.parent.mkdir(parents=True)
            metadata_file.write_text('{"source_version": "custom"}\n', encoding="utf-8")

            result = self.run_cli("bootstrap", str(target))

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(
                metadata_file.read_text(encoding="utf-8"),
                '{"source_version": "custom"}\n',
            )

    def test_diff_reports_modified_file_without_writing_the_project_copy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "project"
            self.assertEqual(self.run_cli("bootstrap", str(target)).returncode, 0)
            agents_file = target / "AGENTS.md"
            agents_file.write_text("custom project policy\n", encoding="utf-8")
            before_hash = hashlib.sha256(agents_file.read_bytes()).hexdigest()

            result = self.run_cli("diff", str(target))

            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("AGENTS.md", result.stdout)
            self.assertEqual(
                hashlib.sha256(agents_file.read_bytes()).hexdigest(),
                before_hash,
            )

    def test_diff_redacts_invalid_metadata_content_and_returns_portable_error(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            target = Path(temporary_directory) / "project"
            metadata_file = target / ".aiagent/bootstrap.json"
            metadata_file.parent.mkdir(parents=True)
            metadata_file.write_text('{"secret": "do-not-log-me"', encoding="utf-8")

            result = self.run_cli("diff", str(target))

            self.assertEqual(result.returncode, 2)
            self.assertNotIn("do-not-log-me", result.stderr)
            self.assertIn("Metadata", result.stderr)

    def test_bootstrap_logs_by_default_and_quiet_suppresses_diagnostics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            logged_target = Path(temporary_directory) / "logged"
            quiet_target = Path(temporary_directory) / "quiet"

            logged = self.run_cli("bootstrap", str(logged_target))
            quiet = self.run_cli("bootstrap", str(quiet_target), "--quiet")

            self.assertEqual(logged.returncode, 0, logged.stderr)
            self.assertIn("INFO Bootstrapped", logged.stderr)
            self.assertEqual(quiet.returncode, 0, quiet.stderr)
            self.assertEqual(quiet.stderr, "")


if __name__ == "__main__":
    unittest.main()
