import json
from pathlib import Path
import re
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
        expected_agents = [f"./adapters/claude/agents/{p.name}" for p in sorted((ROOT / "agents").glob("*.md"))]
        self.assertEqual(manifest["agents"], expected_agents)
        for agent_rel_path in manifest["agents"]:
            self.assertTrue((ROOT / agent_rel_path).is_file(), agent_rel_path)
        self.assertIsInstance(manifest["keywords"], list)
        self.assertGreater(len(manifest["keywords"]), 0)

    def test_codex_plugin_manifest_is_valid_and_synchronized(self) -> None:
        claude_manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        codex_manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))

        self.assertEqual(claude_manifest["name"], codex_manifest["name"])
        self.assertEqual(claude_manifest["version"], codex_manifest["version"])
        self.assertEqual(claude_manifest["skills"], codex_manifest["skills"])

    def test_antigravity_plugin_manifest_is_valid_and_synchronized(self) -> None:
        claude_manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        antigravity_manifest = json.loads((ROOT / ".antigravity-plugin/plugin.json").read_text(encoding="utf-8"))

        self.assertEqual(claude_manifest["name"], antigravity_manifest["name"])
        self.assertEqual(claude_manifest["version"], antigravity_manifest["version"])
        self.assertIn("description", antigravity_manifest)
        self.assertIn("logo", antigravity_manifest)
        self.assertTrue((ROOT / antigravity_manifest["logo"]).is_file())
        self.assertLessEqual(len(antigravity_manifest.get("suggestedPrompts", [])), 3)

    def test_manifest_version_synchronized_with_changelog(self) -> None:
        manifest = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")

        version_match = re.search(r"##\s*\[?(\d+\.\d+\.\d+)\]?", changelog)
        self.assertIsNotNone(version_match, "No version header found in CHANGELOG.md")
        assert version_match is not None
        latest_changelog_version = version_match.group(1)

        self.assertEqual(
            manifest["version"],
            latest_changelog_version,
            f"Manifest version {manifest['version']} does not match CHANGELOG.md version {latest_changelog_version}",
        )
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")

    def test_slash_commands_have_required_metadata(self) -> None:
        commands_dir = ROOT / "commands"
        self.assertTrue(commands_dir.is_dir())
        command_files = sorted(p.name for p in commands_dir.glob("*.md"))
        expected_commands = [
            "aiagent-fast.md",
            "aiagent-flow.md",
            "aiagent-review.md",
            "aiagent-setup.md",
            "aiagent-test-crafting.md",
        ]
        self.assertEqual(command_files, expected_commands)

        for command_name in command_files:
            command_file = commands_dir / command_name
            content = command_file.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---"), f"{command_name} missing frontmatter start")
            self.assertIn("description:", content, f"{command_name} missing description in frontmatter")
            self.assertIn("argument-hint:", content, f"{command_name} missing argument-hint in frontmatter")

    def test_all_agents_have_valid_frontmatter_and_clean_syntax(self) -> None:
        agents_dir = ROOT / "agents"
        self.assertTrue(agents_dir.is_dir())
        agent_files = sorted(p.name for p in agents_dir.glob("*.md"))
        expected_agents = [
            "ba-analyst.md",
            "implement-agent.md",
            "old-flow-analyst.md",
            "orchestrator-agent.md",
            "plan-agent.md",
        ]
        self.assertEqual(agent_files, expected_agents)

        for agent_name in agent_files:
            agent_file = agents_dir / agent_name
            content = agent_file.read_text(encoding="utf-8")
            self.assertTrue(content.startswith("---"), f"{agent_name} missing frontmatter start")

            lines = content.splitlines()
            closing_delimiter_idx = None
            for idx, line in enumerate(lines[1:], start=1):
                if line.startswith("---"):
                    self.assertEqual(
                        line,
                        "---",
                        f"{agent_name} has invalid trailing characters or whitespace after frontmatter delimiter: '{line}'",
                    )
                    closing_delimiter_idx = idx
                    break

            self.assertIsNotNone(closing_delimiter_idx, f"{agent_name} missing closing frontmatter delimiter")
            frontmatter_text = "\n".join(lines[1:closing_delimiter_idx])
            self.assertIn("name:", frontmatter_text, f"{agent_name} missing name in frontmatter")
            self.assertIn("description:", frontmatter_text, f"{agent_name} missing description in frontmatter")
            self.assertIn("tools:", frontmatter_text, f"{agent_name} missing tools in frontmatter")
            self.assertRegex(
                frontmatter_text,
                r"(?m)^tools:\s*\[.+\]",
                f"{agent_name} tools must be a YAML list for Antigravity compatibility",
            )
            self.assertIn("read_file", frontmatter_text, f"{agent_name} must use Antigravity native tools")
            self.assertIn("subagent: true", frontmatter_text, f"{agent_name} missing subagent: true")
            self.assertIn("mainAgent: false", frontmatter_text, f"{agent_name} missing mainAgent: false")

    def test_claude_adapter_agents_stay_synced_with_core_agents(self) -> None:
        core_dir = ROOT / "agents"
        claude_dir = ROOT / "adapters/claude/agents"
        self.assertTrue(claude_dir.is_dir())
        core_files = sorted(p.name for p in core_dir.glob("*.md"))
        claude_files = sorted(p.name for p in claude_dir.glob("*.md"))
        self.assertEqual(core_files, claude_files)

        for name in core_files:
            core_text = (core_dir / name).read_text(encoding="utf-8")
            claude_text = (claude_dir / name).read_text(encoding="utf-8")
            core_parts = core_text.split("---\n", 2) if "---\n" in core_text else core_text.split("---\r\n", 2)
            claude_parts = claude_text.split("---\n", 2) if "---\n" in claude_text else claude_text.split("---\r\n", 2)
            self.assertEqual(len(core_parts), 3, name)
            self.assertEqual(len(claude_parts), 3, name)
            self.assertEqual(core_parts[2], claude_parts[2], f"Body drift between agents/{name} and adapters/claude/agents/{name}")
            self.assertIn("Read", claude_parts[1], f"Claude agent {name} must declare Claude Read tool")

    def test_all_rules_have_valid_antigravity_triggers(self) -> None:
        rules_dir = ROOT / "rules"
        self.assertTrue(rules_dir.is_dir())
        self.assertTrue((rules_dir / "AGENTS.md").is_file())

        valid_triggers = {"always_on", "model_decision", "glob", "manual"}
        for rule_file in sorted(rules_dir.glob("*.md")):
            if rule_file.name == "AGENTS.md":
                continue
            content = rule_file.read_text(encoding="utf-8-sig")
            self.assertTrue(content.startswith("---"), f"{rule_file.name} missing frontmatter start")
            trigger_match = re.search(r"(?m)^trigger:\s*(\S+)", content)
            self.assertIsNotNone(trigger_match, f"{rule_file.name} missing trigger in frontmatter")
            assert trigger_match is not None
            self.assertIn(trigger_match.group(1), valid_triggers, f"{rule_file.name} invalid trigger")

    def test_all_skills_have_valid_frontmatter_and_content(self) -> None:
        skills_dir = ROOT / "skills"
        skill_files = list(skills_dir.glob("*/SKILL.md"))
        self.assertEqual(len(skill_files), 42)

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
        self.assertEqual(len(skill_dirs), 42)

        for skill_name in skill_dirs:
            expected_ref = f"skills/{skill_name}/SKILL.md"
            self.assertIn(expected_ref, routing_content, f"Skill {skill_name} is not indexed in skills-routing.md")


if __name__ == "__main__":
    unittest.main()
