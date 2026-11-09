import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class CoreLayoutTests(unittest.TestCase):
    def test_core_contains_portable_sources_and_generic_project_payload(self) -> None:
        for directory in ("skills", "rules", "agents", "commands", "templates/project"):
            self.assertTrue((ROOT / directory).is_dir(), directory)

        skill_files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreater(len(skill_files), 0)

        payload_files = {
            "AGENTS.md",
            "FLOW.md",
            "CODEX.md",
            "WORKFLOW.md",
        }
        actual_files = {
            path.relative_to(ROOT / "templates/project").as_posix()
            for path in (ROOT / "templates/project").rglob("*")
            if path.is_file()
        }
        self.assertTrue(payload_files.issubset(actual_files))
        self.assertFalse((ROOT / "templates/project/agent").exists())

    def test_project_template_has_source_metadata_and_runtime_ignore_policy(self) -> None:
        metadata = ROOT / "templates/project/.aiagent/bootstrap.json"
        ignore_file = ROOT / "templates/project/.gitignore"

        self.assertTrue(metadata.is_file())
        self.assertTrue(ignore_file.is_file())
        self.assertIn('"source_version"', metadata.read_text(encoding="utf-8"))
        self.assertIn('.aiagent/runtime/', ignore_file.read_text(encoding="utf-8"))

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

    def test_host_adapters_are_thin_and_do_not_reference_local_runtime(self) -> None:
        adapter_files = (
            ROOT / ".claude-plugin/plugin.json",
            ROOT / ".claude-plugin/marketplace.json",
            ROOT / ".codex-plugin/plugin.json",
            ROOT / ".agents/plugins/marketplace.json",
        )
        prohibited = (".claude/plugins/cache/", "C:\\", "D:\\", "../", "hooks")

        for path in adapter_files:
            content = path.read_text(encoding="utf-8")
            self.assertFalse(any(value in content for value in prohibited), path)

    def test_runtime_state_paths_are_ignored_instead_of_packaged(self) -> None:
        ignore_file = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for path in (".dotnet_cli_home", "graphify-out/", "docs/tdq/", "docs/workinglog/"):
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
        for root in (ROOT / "skills", ROOT / "rules", ROOT / "agents", ROOT / "commands", ROOT / "templates"):
            for path in root.rglob("*"):
                if path.is_file():
                    content = path.read_text(encoding="utf-8")
                    self.assertFalse(
                        any(value in content for value in prohibited),
                        path.relative_to(ROOT),
                    )

    def test_legacy_root_agent_is_absent_from_release_tree(self) -> None:
        self.assertFalse((ROOT / "agent").exists())

    def test_public_entrypoints_use_canonical_core_paths(self) -> None:
        for path in (
            ROOT / "AGENTS.md",
            ROOT / "FLOW.md",
            ROOT / "CODEX.md",
            ROOT / "WORKFLOW.md",
            ROOT / "rules/skills-routing.md",
            ROOT / "templates/project/AGENTS.md",
            ROOT / "templates/project/FLOW.md",
            ROOT / "templates/project/CODEX.md",
            ROOT / "templates/project/WORKFLOW.md",
            ROOT / "docs/AIAGENT_PROJECT_BOOTSTRAP_PROMPT.md",
        ):
            content = path.read_text(encoding="utf-8")
            self.assertNotIn("agent/skills/", content, path.relative_to(ROOT))
            self.assertNotIn("agent/shared/", content, path.relative_to(ROOT))


if __name__ == "__main__":
    unittest.main()
