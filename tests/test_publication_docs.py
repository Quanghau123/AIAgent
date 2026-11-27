from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PublicationDocumentationTests(unittest.TestCase):
    _PROHIBITED_RELEASE_MARKERS = (
        "C:/Users/",
        "C:\\Users\\",
        "D:/works/",
        "D:\\works\\",
        "D:\\optimized",
        ".claude/plugins/cache/",
        "AIAgent Knowledge Base",
        "be-booking",
        "MTC",
        "APSP",
    )

    @classmethod
    def _assert_portable_release_text(cls, content: str, label: Path | str) -> None:
        for marker in cls._PROHIBITED_RELEASE_MARKERS:
            if marker in content:
                raise AssertionError(f"{label} contains prohibited release marker: {marker}")
        for character in content:
            if ord(character) < 32 and character not in "\n\r\t":
                raise AssertionError(f"{label} contains a control character")

    @staticmethod
    def _public_document_paths() -> tuple[Path, ...]:
        excluded_roots = {"tdq", "workinglog"}
        return tuple(
            path
            for path in (ROOT / "docs").rglob("*.md")
            if not (set(path.relative_to(ROOT / "docs").parts) & excluded_roots)
        )

    def test_release_documents_cover_install_pin_update_and_rollback(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        public_data_policy = (ROOT / "docs/PUBLIC_DATA_POLICY.md").read_text(
            encoding="utf-8"
        )
        quickstart = (ROOT / "docs/QUICKSTART_INTEGRATION.md").read_text(encoding="utf-8")

        for section in (
            "Codex",
            "Claude Code",
            "Antigravity",
            "agy plugin install",
            "version pin",
            "diff",
            "rollback",
            "docs/references/README.md",
            "aiagent-fast",
            "aiagent-test-crafting",
            "infra-e2e-verification",
            "flow-onboard",
            "flow-spec-review",
            "43",
            "scripts/sync_plugin_version.py",
        ):
            self.assertIn(section, readme)
        self.assertIn("Antigravity", quickstart)
        self.assertIn("agy plugin install", quickstart)
        self.assertIn("aiagent-fast", quickstart)
        self.assertIn("aiagent-test-crafting", quickstart)
        self.assertIn("43", quickstart)
        self.assertIn("0.1.0", changelog)
        self.assertIn("MIT License", license_text)
        self.assertIn("must not include", public_data_policy)
        self.assertIn("Reference runbooks", public_data_policy)

    def test_reference_library_is_indexed_and_safety_guarded(self) -> None:
        reference_root = ROOT / "docs/references"
        index = reference_root / "README.md"
        required_paths = (
            "git/README.md",
            "git/git-flow-and-remote.md",
            "git/cherry-pick.md",
            "git/restore-old-commit-state.md",
            "dotnet/README.md",
            "dotnet/build-errors-only.md",
            "dotnet/diagnostic-file-logging.md",
            "ef-core/README.md",
            "ef-core/create-and-apply-migration.md",
            "ef-core/resolve-model-snapshot-conflict.md",
            "postgresql/README.md",
            "postgresql/format-query-result-as-json.md",
            "postgresql/database-administration.md",
            "postgresql/maintenance-trigger-runbook.md",
        )
        self.assertTrue(index.is_file())
        for relative_path in required_paths:
            self.assertTrue((reference_root / relative_path).is_file(), relative_path)

        index_content = index.read_text(encoding="utf-8")
        for topic in ("Git", ".NET", "EF Core", "PostgreSQL", "Diagnostics"):
            self.assertIn(topic, index_content)

        for relative_path in (
            "git/cherry-pick.md",
            "git/restore-old-commit-state.md",
            "dotnet/build-errors-only.md",
            "ef-core/create-and-apply-migration.md",
            "postgresql/database-administration.md",
            "postgresql/maintenance-trigger-runbook.md",
        ):
            content = (reference_root / relative_path).read_text(encoding="utf-8")
            self.assertIn("confirmation", content, relative_path)
            self.assertIn("Verify", content, relative_path)

    def test_bootstrap_guide_uses_current_local_project_copy_workflow(self) -> None:
        guide = (ROOT / "docs/AIAGENT_PROJECT_BOOTSTRAP_PROMPT.md").read_text(
            encoding="utf-8"
        )

        for expected in (
            "/aiagent:aiagent-setup",
            "$aiagent:aiagent-setup",
            "untrusted",
            "artifact-group-slug",
        ):
            self.assertIn(expected, guide)
        for prohibited in (
            "scripts/aiagent_project.py",
            "AIAgent Knowledge Base",
            "<AIAGENT_ROOT>",
            "<PROJECT_KEY>",
            "D:\\works\\",
            "MTC",
            "APSP",
        ):
            self.assertNotIn(prohibited, guide)

    def test_project_records_and_working_logs_are_absent(self) -> None:
        local_record_roots = (
            "ba",
            "brainstorms",
            "plans",
            "requirements",
            "report",
            "risks",
            "new_flows",
            "old_flows",
            "Test",
        )
        for directory in local_record_roots:
            root = ROOT / "docs" / directory
            project_records = [
                path
                for path in root.rglob("*")
                if path.is_file() and "template-" not in path.name and path.name != "README.md"
            ]
            self.assertEqual([], project_records, directory)
        ignore_file = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("docs/workinglog/", ignore_file)

    def test_release_documents_are_portable_and_free_of_control_characters(self) -> None:
        for path in (
            ROOT / "README.md",
            ROOT / "CHANGELOG.md",
            ROOT / "LICENSE",
            *self._public_document_paths(),
        ):
            self._assert_portable_release_text(path.read_text(encoding="utf-8"), path)

    def test_release_guardrail_rejects_isolated_invalid_text_fixtures(self) -> None:
        invalid_fixtures = {
            "absolute-machine-path": "Review D:\\works\\example",
            "plugin-cache-path": "Review .claude/plugins/cache/example",
            "forbidden-fingerprint": "Review be-booking guidance",
            "control-character": "Review\x07 guidance",
        }

        for name, content in invalid_fixtures.items():
            with self.subTest(name=name):
                with self.assertRaises(AssertionError):
                    self._assert_portable_release_text(content, name)


if __name__ == "__main__":
    unittest.main()
