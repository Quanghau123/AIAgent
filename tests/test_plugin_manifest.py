import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PluginManifestTests(unittest.TestCase):
    def test_claude_plugin_manifest_is_valid_and_consistent(self) -> None:
        manifest_path = ROOT / ".claude-plugin/plugin.json"
        self.assertTrue(manifest_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

        self.assertEqual(manifest["name"], "aiagent")
        self.assertIn("version", manifest)
        self.assertIn("description", manifest)
        self.assertEqual(manifest["skills"], "./skills/")
        self.assertEqual(manifest["commands"], "./commands/")
        self.assertIsInstance(manifest["keywords"], list)
        self.assertGreater(len(manifest["keywords"]), 0)

    def test_codex_plugin_manifest_is_valid_and_synchronized(self) -> None:
        claude_manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        codex_manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))

        self.assertEqual(claude_manifest["name"], codex_manifest["name"])
        self.assertEqual(claude_manifest["version"], codex_manifest["version"])
        self.assertEqual(claude_manifest["skills"], codex_manifest["skills"])

    def test_slash_commands_have_required_metadata(self) -> None:
        commands_dir = ROOT / "commands"
        self.assertTrue(commands_dir.is_dir())
        command_files = list(commands_dir.glob("*.md"))
        self.assertGreaterEqual(len(command_files), 3)

        for command_file in command_files:
            content = command_file.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---"), f"{command_file.name} missing frontmatter start")
            self.assertIn("description:", content, f"{command_file.name} missing description in frontmatter")
            self.assertIn("argument-hint:", content, f"{command_file.name} missing argument-hint in frontmatter")

    def test_all_skills_have_valid_frontmatter_and_content(self) -> None:
        skills_dir = ROOT / "skills"
        skill_files = list(skills_dir.glob("*/SKILL.md"))
        self.assertEqual(len(skill_files), 39)

        for skill_file in skill_files:
            content = skill_file.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---"), f"{skill_file} missing frontmatter")
            lines = content.splitlines()
            frontmatter_lines = []
            if lines[0] == "---":
                for line in lines[1:]:
                    if line == "---":
                        break
                    frontmatter_lines.append(line)
            frontmatter_text = "\n".join(frontmatter_lines)
            self.assertIn("name:", frontmatter_text, f"{skill_file} missing name in frontmatter")
            self.assertIn("description:", frontmatter_text, f"{skill_file} missing description in frontmatter")

    def test_all_skills_are_indexed_in_skills_routing(self) -> None:
        routing_content = (ROOT / "rules/skills-routing.md").read_text(encoding="utf-8")
        skill_dirs = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual(len(skill_dirs), 39)

        for skill_name in skill_dirs:
            expected_ref = f"skills/{skill_name}/SKILL.md"
            self.assertIn(expected_ref, routing_content, f"Skill {skill_name} is not indexed in skills-routing.md")


if __name__ == "__main__":
    unittest.main()
