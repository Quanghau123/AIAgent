import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from scripts.sync_plugin_version import (
    check_manifest_sync,
    extract_latest_version,
    main,
    sync_manifests,
)


class SyncPluginVersionTests(unittest.TestCase):
    def test_extract_latest_version_supports_standard_and_bracketed_headings(self) -> None:
        changelog_plain = "# Changelog\n\n## 0.2.0 - 2026-11-13\n- Feature"
        self.assertEqual(extract_latest_version(changelog_plain), "0.2.0")

        changelog_bracketed = "# Changelog\n\n## [1.0.0] - 2026-11-13\n- Initial"
        self.assertEqual(extract_latest_version(changelog_bracketed), "1.0.0")

    def test_extract_latest_version_raises_on_missing_heading(self) -> None:
        invalid_changelog = "# Changelog\nNo semver version heading here"
        with self.assertRaises(ValueError):
            extract_latest_version(invalid_changelog)

    def _setup_fixture_repo(
        self,
        temp_dir: Path,
        changelog_version: str,
        claude_version: str,
        codex_version: str,
        antigravity_version: str | None = None,
    ) -> None:
        if antigravity_version is None:
            antigravity_version = codex_version

        (temp_dir / "CHANGELOG.md").write_text(
            f"# Changelog\n\n## {changelog_version} - 2026-11-13\n\n- Updates\n",
            encoding="utf-8",
        )
        claude_dir = temp_dir / ".claude-plugin"
        claude_dir.mkdir(parents=True, exist_ok=True)
        (claude_dir / "plugin.json").write_text(
            json.dumps({"name": "aiagent", "version": claude_version, "skills": "./skills/"}, indent=2) + "\n",
            encoding="utf-8",
        )

        codex_dir = temp_dir / ".codex-plugin"
        codex_dir.mkdir(parents=True, exist_ok=True)
        (codex_dir / "plugin.json").write_text(
            json.dumps({"name": "aiagent", "version": codex_version, "skills": "./skills/"}, indent=2) + "\n",
            encoding="utf-8",
        )

        antigravity_dir = temp_dir / ".antigravity-plugin"
        antigravity_dir.mkdir(parents=True, exist_ok=True)
        (antigravity_dir / "plugin.json").write_text(
            json.dumps({"name": "aiagent", "version": antigravity_version}, indent=2) + "\n",
            encoding="utf-8",
        )

    def test_check_manifest_sync_reports_true_when_synced(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir_str:
            repo_root = Path(tmp_dir_str)
            self._setup_fixture_repo(repo_root, "0.1.3", "0.1.3", "0.1.3")

            is_synced, version, details = check_manifest_sync(repo_root)
            self.assertTrue(is_synced)
            self.assertEqual(version, "0.1.3")
            self.assertTrue(all(d.startswith("OK:") for d in details))

    def test_check_manifest_sync_reports_false_when_mismatched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir_str:
            repo_root = Path(tmp_dir_str)
            self._setup_fixture_repo(repo_root, "0.2.0", "0.1.2", "0.2.0")

            is_synced, version, details = check_manifest_sync(repo_root)
            self.assertFalse(is_synced)
            self.assertEqual(version, "0.2.0")
            self.assertTrue(any("MISMATCH: .claude-plugin" in d for d in details))

    def test_sync_manifests_writes_new_version_to_all_manifests(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir_str:
            repo_root = Path(tmp_dir_str)
            self._setup_fixture_repo(repo_root, "0.2.1", "0.1.2", "0.1.2", "0.1.2")

            synced_version, results = sync_manifests(repo_root)
            self.assertEqual(synced_version, "0.2.1")
            self.assertEqual(len(results), 3)

            claude_data = json.loads((repo_root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
            codex_data = json.loads((repo_root / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
            antigravity_data = json.loads(
                (repo_root / ".antigravity-plugin/plugin.json").read_text(encoding="utf-8")
            )

            self.assertEqual(claude_data["version"], "0.2.1")
            self.assertEqual(codex_data["version"], "0.2.1")
            self.assertEqual(antigravity_data["version"], "0.2.1")
            self.assertEqual(claude_data["name"], "aiagent")
            self.assertEqual(codex_data["name"], "aiagent")
            self.assertEqual(antigravity_data["name"], "aiagent")

    def test_cli_main_check_and_write_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir_str:
            repo_root = Path(tmp_dir_str)
            self._setup_fixture_repo(repo_root, "0.3.0", "0.2.0", "0.2.0")

            # Check fails before sync
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exit_code_check_before = main(["--check", "--repo-root", str(repo_root)])
            self.assertEqual(exit_code_check_before, 1)

            # Sync succeeds
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exit_code_sync = main(["--repo-root", str(repo_root)])
            self.assertEqual(exit_code_sync, 0)

            # Check passes after sync
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                exit_code_check_after = main(["--check", "--repo-root", str(repo_root)])
            self.assertEqual(exit_code_check_after, 0)


if __name__ == "__main__":
    unittest.main()
