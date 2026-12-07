import json
from pathlib import Path
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CoreLayoutTests(unittest.TestCase):
    _PROHIBITED_RELEASE_MARKERS = (
        "C:/Users/",
        "C:\\Users\\",
        "D:/works/",
        "D:\\works\\",
        "D:\\optimized",
        ".claude/plugins/cache/",
        "be-booking",
        "MTC",
        "APSP",
    )
    _TRACKED_FILE_EXEMPTIONS = {
        Path("tests/test_core_layout.py"),
        Path("tests/test_publication_docs.py"),
    }

    def test_core_contains_portable_sources(self) -> None:
        for directory in ("skills", "rules", "agents", "commands"):
            self.assertTrue((ROOT / directory).is_dir(), directory)

        skill_files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreater(len(skill_files), 0)

        for core_file in ("AGENTS.md", "FLOW.md", "CODEX.md", "WORKFLOW.md"):
            self.assertTrue((ROOT / core_file).is_file(), core_file)

        self.assertFalse((ROOT / "templates").exists())

    def test_codex_adapter_references_shared_skills(self) -> None:
        manifest_path = ROOT / ".codex-plugin/plugin.json"
        marketplace_path = ROOT / ".agents/plugins/marketplace.json"

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))

        self.assertEqual(manifest["skills"], "./skills/")
        self.assertEqual(marketplace["plugins"][0]["source"]["url"], "./")

    def test_claude_adapter_references_shared_skills(self) -> None:
        manifest_path = ROOT / ".claude-plugin/plugin.json"
        marketplace_path = ROOT / ".claude-plugin/marketplace.json"

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        marketplace = json.loads(marketplace_path.read_text(encoding="utf-8"))

        self.assertEqual(manifest["skills"], "./skills/")
        self.assertEqual(marketplace["plugins"][0]["source"], "./")

    def test_antigravity_adapter_references_valid_assets_and_allowed_fields(self) -> None:
        manifest_path = ROOT / ".antigravity-plugin/plugin.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        allowed_fields = {
            "name",
            "displayName",
            "version",
            "description",
            "logo",
            "author",
            "homepage",
            "repository",
            "suggestedPrompts",
            "disabled",
        }
        self.assertEqual(manifest["name"], "aiagent")
        self.assertTrue(set(manifest.keys()).issubset(allowed_fields))
        self.assertTrue((ROOT / manifest["logo"]).is_file(), manifest["logo"])

    def test_host_adapters_are_thin_and_do_not_reference_local_runtime(self) -> None:
        adapter_files = (
            ROOT / ".claude-plugin/plugin.json",
            ROOT / ".claude-plugin/marketplace.json",
            ROOT / ".codex-plugin/plugin.json",
            ROOT / ".antigravity-plugin/plugin.json",
            ROOT / ".agents/plugins/marketplace.json",
        )
        prohibited = (".claude/plugins/cache/", "C:\\", "D:\\", "../", "hooks")

        for path in adapter_files:
            content = path.read_text(encoding="utf-8")
            self.assertFalse(any(value in content for value in prohibited), path)

    def test_runtime_state_paths_are_ignored_instead_of_packaged(self) -> None:
        ignore_file = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for path in (
            ".claude/settings.local.json",
            ".claude/worktrees/",
            ".codex/",
            ".dotnet_cli_home",
            "graphify-out/",
            "docs/tdq/",
            "docs/workinglog/",
        ):
            self.assertIn(path, ignore_file)

    def test_core_assets_do_not_contain_machine_paths_or_secrets(self) -> None:
        prohibited = (
            "C:/Users/",
            "C:\\Users\\",
            "D:/works/",
            "D:\\works\\",
            ".claude/plugins/cache/",
            "D:\\optimized",
            "be-booking",
            "MTC",
            "APSP",
        )
        for root in (ROOT / "skills", ROOT / "rules", ROOT / "agents", ROOT / "adapters", ROOT / "commands"):
            for path in root.rglob("*"):
                if "__pycache__" in path.parts or path.suffix == ".pyc":
                    continue
                if path.is_file():
                    content = path.read_text(encoding="utf-8")
                    self.assertFalse(
                        any(value in content for value in prohibited),
                        path.relative_to(ROOT),
                    )

    def test_tracked_git_files_do_not_contain_machine_paths_or_secrets(self) -> None:
        result = subprocess.run(
            ["git", "ls-files"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        )
        violations: list[str] = []

        for relative_path_text in result.stdout.splitlines():
            relative_path = Path(relative_path_text)
            if relative_path in self._TRACKED_FILE_EXEMPTIONS:
                continue

            path = ROOT / relative_path
            if not path.is_file():
                continue

            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue

            for marker in self._PROHIBITED_RELEASE_MARKERS:
                if marker in content:
                    violations.append(f"{relative_path}: {marker}")

        self.assertEqual([], violations, "Tracked files contain prohibited release markers")

    def test_legacy_root_agent_is_absent_from_release_tree(self) -> None:
        self.assertFalse((ROOT / "agent").exists())

    def test_public_entrypoints_use_canonical_core_paths(self) -> None:
        for path in (
            ROOT / "AGENTS.md",
            ROOT / "FLOW.md",
            ROOT / "CODEX.md",
            ROOT / "WORKFLOW.md",
            ROOT / "rules/skills-routing.md",
            ROOT / "docs/AIAGENT_PROJECT_BOOTSTRAP_PROMPT.md",
        ):
            content = path.read_text(encoding="utf-8")
            self.assertNotIn("agent/skills/", content, path.relative_to(ROOT))
            self.assertNotIn("agent/shared/", content, path.relative_to(ROOT))


if __name__ == "__main__":
    unittest.main()
