import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def mentions(name: str, text: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text) is not None


def frontmatter_skills(relative: str) -> list[str]:
    text = read(relative).replace("\r\n", "\n")
    match = re.search(r"(?ms)^skills:\s*\n((?:\s+-\s+\S+\n)+)", text)
    return re.findall(r"-\s+(\S+)", match.group(1)) if match else []


def crlf_bytes(text: str) -> int:
    """Worst-case size: Windows checkouts use CRLF, and Antigravity counts raw bytes."""
    return len(text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


class WorkflowGraphTests(unittest.TestCase):
    """Guards the links between skills, agents, FLOW.md and WORKFLOW.md."""

    def test_agent_skill_lists_exist_and_adapters_match_core(self) -> None:
        for agent in sorted((ROOT / "agents").glob("*.md")):
            core = frontmatter_skills(f"agents/{agent.name}")
            adapter = frontmatter_skills(f"adapters/claude/agents/{agent.name}")
            self.assertEqual(core, adapter, f"{agent.name}: adapter skills drifted from core")
            for skill in core:
                self.assertIn(skill, SKILLS, f"{agent.name} lists unknown skill {skill}")

    def test_spec_review_is_reachable_from_every_entry_point(self) -> None:
        for relative in (
            "FLOW.md",
            "WORKFLOW.md",
            "skills/aiagent-flow/SKILL.md",
            "commands/aiagent-flow.md",
            "skills/flow-requirements-elicitation/SKILL.md",
            "skills/flow-requirements-output/SKILL.md",
            "agents/ba-analyst.md",
            "agents/plan-agent.md",
            "agents/orchestrator-agent.md",
        ):
            self.assertTrue(mentions("flow-spec-review", read(relative)), f"{relative} does not reach flow-spec-review")

    def test_implement_agent_loads_dual_gate_reuse_and_message_skills(self) -> None:
        body = read("agents/implement-agent.md")
        for skill in ("aiagent-test-crafting", "ops-facade-reuse", "ops-message-convention"):
            self.assertIn(skill, frontmatter_skills("agents/implement-agent.md"), skill)
            self.assertIn(skill, frontmatter_skills("adapters/claude/agents/implement-agent.md"), skill)
            self.assertTrue(mentions(skill, body.split("## Skill Loading Rule", 1)[1]), f"{skill} missing from Skill Loading Rule")

    def test_workflow_matches_flow_for_dual_gate_and_spec_review(self) -> None:
        workflow = read("WORKFLOW.md")
        self.assertTrue(mentions("flow-spec-review", workflow))
        self.assertTrue(mentions("aiagent-test-crafting", workflow))
        self.assertIn("Pre-Implementation Gate", workflow)

    def test_pre_implementation_gate_has_producer_and_consumer(self) -> None:
        for relative in ("skills/flow-plan-output/SKILL.md", "agents/plan-agent.md", "agents/implement-agent.md"):
            self.assertIn("Pre-Implementation Gate", read(relative), relative)

    def test_plan_agent_blocks_on_spec_review_status(self) -> None:
        plan_agent = read("agents/plan-agent.md")
        self.assertIn("OPEN (BLOCKING)", plan_agent)
        self.assertIn("**Spec Review:**", plan_agent)
        template = read("skills/flow-requirements-output/SKILL.md")
        self.assertIn("**Spec Review:** Not reviewed", template)
        self.assertIn("Vấn đề cần làm rõ và thảo luận", template)
        self.assertIn("**Spec Review:**", read("skills/flow-spec-review/SKILL.md"))

    def test_orchestrator_routes_spec_review(self) -> None:
        orchestrator = read("agents/orchestrator-agent.md")
        self.assertIn("### Chọn `spec-review`", orchestrator)
        self.assertRegex(orchestrator, r"- Next step: \[[^\]]*spec-review[^\]]*\]")
        self.assertRegex(orchestrator, r"- Workflow type: \[[^\]]*spec-review[^\]]*\]")

    def test_fast_track_links_rapid_gate(self) -> None:
        self.assertTrue(mentions("aiagent-test-crafting", read("skills/aiagent-fast/SKILL.md")))

    def test_always_loaded_content_fits_antigravity_limit(self) -> None:
        limit = 24000
        for skill in SKILLS:
            text = read(f"skills/{skill}/SKILL.md").replace("\r\n", "\n")
            body = re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)
            self.assertLessEqual(crlf_bytes(body), limit, f"skills/{skill}/SKILL.md body exceeds {limit} bytes")
        for rule in sorted((ROOT / "rules").glob("*.md")):
            self.assertLessEqual(crlf_bytes(rule.read_text(encoding="utf-8")), limit, f"rules/{rule.name} exceeds {limit} bytes")

    def test_appendix_pointers_resolve(self) -> None:
        for skill in SKILLS:
            if skill == "flow-skill-creator":
                continue
            text = read(f"skills/{skill}/SKILL.md")
            if "references/appendix.md" in text:
                self.assertTrue((ROOT / "skills" / skill / "references/appendix.md").is_file(), skill)
        self.assertTrue((ROOT / "docs/ARCHITECTURE_APPENDIX.md").is_file())

    def test_readme_skill_counts_are_consistent(self) -> None:
        counts = set(re.findall(r"\b(\d{2})\s+(?:skills|kỹ năng|Kỹ Năng)", read("README.md")))
        self.assertEqual(counts, {str(len(SKILLS))})

    def test_test_crafting_declares_grep_fallback_for_lsp(self) -> None:
        text = read("skills/aiagent-test-crafting/SKILL.md")
        self.assertIn("Grep", text)
        self.assertRegex(text, r"(?i)fallback")

    def test_no_project_specific_slug_leftovers(self) -> None:
        excluded = {".git", "tdq", "workinglog", ".claude", "graphify-out", ".archify"}
        violations: list[str] = []
        for path in ROOT.rglob("*.md"):
            if set(path.parts) & excluded:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"media-owner|uc26", content, re.I):
                violations.append(str(path.relative_to(ROOT)))
        self.assertEqual([], violations, f"Found project-specific leftovers: {violations}")

    def test_every_skill_has_inbound_workflow_or_agent_reference(self) -> None:
        sources = (
            [ROOT / name for name in ("FLOW.md", "WORKFLOW.md", "CODEX.md", "AGENTS.md")]
            + list((ROOT / "agents").glob("*.md"))
            + list((ROOT / "commands").glob("*.md"))
            + [p for s in SKILLS for p in (ROOT / "skills" / s).rglob("*.md")]
        )
        texts = {p: p.read_text(encoding="utf-8", errors="ignore") for p in sources}
        orphans = []
        for skill in SKILLS:
            own = ROOT / "skills" / skill
            inbound = [p for p, t in texts.items() if own not in p.parents and mentions(skill, t)]
            if not inbound:
                orphans.append(skill)
        self.assertEqual([], orphans, f"Orphan skills with zero inbound references: {orphans}")

    def test_docs_templates_aligned_with_spec_review_and_plan_gate(self) -> None:
        req_tpl = read("docs/requirements/template-requirement.md")
        self.assertIn("**Spec Review:** Not reviewed", req_tpl)
        self.assertIn("Vấn đề cần làm rõ và thảo luận", req_tpl)

        plan_tpl = read("docs/plans/template-feature-plan.md")
        self.assertIn("OPEN (BLOCKING)", plan_tpl)
        self.assertIn("Database Design Baseline", plan_tpl)
        self.assertIn("aiagent-test-crafting", plan_tpl)

    def test_all_skills_have_done_and_next_headings(self) -> None:
        missing = []
        for skill in SKILLS:
            text = read(f"skills/{skill}/SKILL.md")
            if not re.search(r"(?im)^##\s+Done when", text) or not re.search(r"(?im)^##\s+Next step", text):
                missing.append(skill)
        self.assertEqual([], missing, f"Skills missing '## Done when' or '## Next step': {missing}")

    def test_no_unprefixed_legacy_skill_names_in_skills(self) -> None:
        pat = re.compile(r"(?<![\w-])(?:requirements-elicitation|old-flow-analysis|code-review-checklist|project-discovery|facade-reuse|message-convention|solution-design)(?![\w-])")
        hits = []
        for skill in SKILLS:
            text = read(f"skills/{skill}/SKILL.md")
            if pat.search(text):
                hits.append(skill)
        self.assertEqual([], hits, f"Unprefixed legacy skill names found in: {hits}")

    def test_full_execution_autonomy_is_scoped_and_interview_first_enforced(self) -> None:
        for relative in ("AGENTS.md", "rules/AGENTS.md", "skills/aiagent-flow/SKILL.md"):
            text = read(relative)
            self.assertIn("Interview-First Mode", text, relative)
            self.assertIn("Full Execution Autonomy", text, relative)
            self.assertIn("Mechanical Clarification Gate", text, relative)

    def test_neural_mesh_includes_clarification_synapse_and_gate1_alignment(self) -> None:
        for relative in ("FLOW.md", "rules/skills-routing.md", "WORKFLOW.md"):
            text = read(relative)
            self.assertIn("Clarification & Ambiguity Synapse", text, relative)
            self.assertIn("Mechanical Clarification Gate", text, relative)
            self.assertIn("ask_question", text, relative)
            self.assertIn("Interview-First", text, relative)

        test_crafting = read("skills/aiagent-test-crafting/SKILL.md")
        self.assertIn("Clarification & Ambiguity Synapse", test_crafting)
        self.assertIn("ask_question", test_crafting)

    def test_ba_elicitation_and_output_dimensions_consistent_at_seven(self) -> None:
        for relative in (
            "skills/flow-requirements-elicitation/SKILL.md",
            "skills/flow-requirements-output/SKILL.md",
            "agents/ba-analyst.md",
            "adapters/claude/agents/ba-analyst.md",
        ):
            text = read(relative)
            self.assertNotRegex(text, r"(?i)\b6\s+(?:dimensions|chiều)\b", f"Stale '6 dimensions/chiều' in {relative}")
            self.assertRegex(text, r"(?i)\b7\s+(?:dimensions|chiều)\b", f"Missing '7 dimensions/chiều' in {relative}")

    def test_mandatory_clarification_gate_contract_in_ba_and_elicitation(self) -> None:
        for relative in (
            "skills/flow-requirements-elicitation/SKILL.md",
            "agents/ba-analyst.md",
            "adapters/claude/agents/ba-analyst.md",
        ):
            text = read(relative)
            self.assertIn("Mandatory Clarification Gate", text, relative)
            self.assertIn("Turn 1", text, relative)
            self.assertIn("3–5", text, relative)
            self.assertIn("ask_question", text, relative)
            self.assertIn("Bypassed by user", text, relative)

    def test_spec_review_requires_interactive_surfacing_of_blocking_items(self) -> None:
        spec_review = read("skills/flow-spec-review/SKILL.md")
        self.assertIn("Interactive Surfacing", spec_review)
        self.assertIn("ask_question", spec_review)
        self.assertIn("OPEN (BLOCKING)", spec_review)
        self.assertIn("Mechanical Clarification Gate", spec_review)

    def test_mechanical_clarification_gate_metadata_and_blocking_in_agents(self) -> None:
        for relative in (
            "skills/flow-requirements-output/SKILL.md",
            "docs/requirements/template-requirement.md",
        ):
            text = read(relative)
            self.assertIn("**Clarification Rounds:** <n> | Bypassed by user", text, relative)
            self.assertIn("**Spec Review:** Not reviewed | Has OPEN (BLOCKING) | Resolved", text, relative)

        for relative in (
            "agents/plan-agent.md",
            "adapters/claude/agents/plan-agent.md",
            "agents/orchestrator-agent.md",
            "adapters/claude/agents/orchestrator-agent.md",
        ):
            text = read(relative)
            self.assertIn("Mechanical Clarification Gate", text, relative)
            self.assertIn("**Clarification Rounds:**", text, relative)
            self.assertIn("Bypassed by user", text, relative)
            self.assertIn("Has OPEN (BLOCKING)", text, relative)
            self.assertIn("ask_question", text, relative)

    def test_per_phase_clarification_rounds_prevents_continuation_bypass(self) -> None:
        for relative in (
            "skills/flow-requirements-output/SKILL.md",
            "docs/requirements/template-requirement.md",
        ):
            text = read(relative)
            self.assertIn("## Phase 1", text, relative)
            phase1_section = text.split("## Phase 1", 1)[1]
            self.assertIn(
                "**Clarification Rounds:** <n> | Bypassed by user",
                phase1_section,
                f"Phase 1 section in {relative} must declare per-phase Clarification Rounds",
            )
            self.assertIn("target phase", text, relative)

        for relative in (
            "agents/ba-analyst.md",
            "adapters/claude/agents/ba-analyst.md",
        ):
            text = read(relative)
            self.assertIn("per-phase metadata", text, relative)
            self.assertIn("KHÔNG kế thừa", text, relative)

        for relative in (
            "agents/plan-agent.md",
            "adapters/claude/agents/plan-agent.md",
            "agents/orchestrator-agent.md",
            "adapters/claude/agents/orchestrator-agent.md",
        ):
            text = read(relative)
            self.assertIn("target phase (`## Phase [N]`)", text, relative)
            self.assertIn("Phase 2+", text, relative)

    def test_branch2_delta_requires_ambiguity_check_after_blast_radius_scan(self) -> None:
        for relative in ("FLOW.md", "WORKFLOW.md", "rules/skills-routing.md", "skills/aiagent-flow/SKILL.md"):
            text = read(relative)
            self.assertIn("Blast Radius Scan", text, relative)
            self.assertIn("Ambiguity Check / Clarification", text, relative)
            self.assertIn("Delta Spec", text, relative)
            self.assertIn("Mini Plan", text, relative)
            self.assertIn("ask_question", text, relative)

    def test_spec_review_forbids_self_resolved_and_non_blocking_bypass(self) -> None:
        spec_review = read("skills/flow-spec-review/SKILL.md")
        self.assertIn("No Self-RESOLVED", spec_review)
        self.assertIn("No Downgrade Bypass", spec_review)
        self.assertIn("OPEN (NON-BLOCKING)", spec_review)
        self.assertIn("business rules", spec_review)
        self.assertIn("formulas", spec_review)
        self.assertIn("edge cases", spec_review)
        self.assertIn("ít nhất một lần", spec_review)

        for relative in (
            "agents/orchestrator-agent.md",
            "adapters/claude/agents/orchestrator-agent.md",
        ):
            text = read(relative)
            self.assertIn("OPEN (NON-BLOCKING)", text, relative)
            self.assertIn("tự đánh dấu `RESOLVED`", text, relative)
            self.assertIn("ít nhất một lần", text, relative)

    def test_goal_alignment_gate_prevents_goal_drift_in_spec_and_plan_flows(self) -> None:
        for relative in (
            "skills/flow-spec-review/SKILL.md",
            "skills/flow-plan-output/SKILL.md",
            "skills/flow-task-breakdown/SKILL.md",
            "docs/plans/template-feature-plan.md",
            "agents/plan-agent.md",
            "adapters/claude/agents/plan-agent.md",
            "FLOW.md",
            "WORKFLOW.md",
            "rules/skills-routing.md",
        ):
            text = read(relative)
            self.assertIn("Goal Alignment", text, relative)
            self.assertIn("Goal Drift", text, relative)
            self.assertIn("Done means", text, relative)
            self.assertIn("prompt gốc", text, relative)
            self.assertIn("worktree", text, relative)

    def test_verification_gate_requires_real_build_test_evidence_and_fallback_rules(self) -> None:
        for relative in (
            "skills/aiagent-test-crafting/SKILL.md",
            "skills/flow-delivery-report/SKILL.md",
            "docs/report/template-delivery-report.md",
            "FLOW.md",
            "WORKFLOW.md",
            "rules/skills-routing.md",
            "agents/implement-agent.md",
            "adapters/claude/agents/implement-agent.md",
        ):
            text = read(relative)
            self.assertIn("exit code", text.lower(), relative)
            self.assertIn("pass/fail", text.lower(), relative)
            self.assertIn("smoke check", text.lower(), relative)
            self.assertRegex(text.lower(), r"báo.*(xong|done).*suông", f"Missing no-verbal-only-done guard in {relative}")

    def test_aiagent_flow_uses_conditional_plugin_core_loading(self) -> None:
        for relative in ("skills/aiagent-flow/SKILL.md", "commands/aiagent-flow.md"):
            text = read(relative)
            self.assertIn("# AIAgent Plugin Core Rules", text, relative)
            self.assertIn("plugins/aiagent/rules/AGENTS.md", text, relative)
            self.assertIn("rules/skills-routing.md", text, relative)
            self.assertIn("FLOW.md", text, relative)
            self.assertIn("CODEX.md", text, relative)
            self.assertRegex(text, r"(?i)\*{0,2}không\*{0,2}\s+đọc\s+lại", f"Missing conditional skip in {relative}")
            self.assertIn("cả 4 file", text, relative)

    def test_aiagent_flow_has_fast_lane_check_and_preserves_six_branches(self) -> None:
        for relative in ("skills/aiagent-flow/SKILL.md", "commands/aiagent-flow.md"):
            text = read(relative)
            self.assertIn("Fast-Lane Check", text, relative)
            self.assertIn("skills/aiagent-fast/SKILL.md", text, relative)
            self.assertIn("DB schema", text, relative)
            self.assertIn("API contract", text, relative)
            self.assertIn("Neural Handoff Matrix", text, relative)

        skill_text = read("skills/aiagent-flow/SKILL.md")
        for branch_num in range(1, 7):
            self.assertIn(f"Nhánh {branch_num}:", skill_text, f"Missing Nhánh {branch_num} in skills/aiagent-flow/SKILL.md")

    def test_safety_brakes_read_before_edit_and_loop_breaker_enforced(self) -> None:
        for relative in ("rules/AGENTS.md", "AGENTS.md", "skills/code-clean-pragmatic/SKILL.md"):
            text = read(relative)
            self.assertIn("Read-Before-Edit", text, relative)
            self.assertIn("read_file", text, relative)
            self.assertIn("edit_file", text, relative)
            self.assertIn("write_file", text, relative)
            self.assertIn("Loop Breaker", text, relative)
            self.assertIn(">= 3", text, relative)

    def test_interactive_skill_selection_offers_recommended_and_natural_flow_with_safety_brakes(self) -> None:
        for relative in ("rules/AGENTS.md", "AGENTS.md"):
            text = read(relative)
            self.assertIn("Interactive Skill Selection", text, relative)
            self.assertIn("ask_question", text, relative)
            self.assertIn("(Recommended)", text, relative)
            self.assertIn("Không dùng skill", text, relative)
            self.assertIn("luồng tự nhiên", text, relative)
            self.assertIn("chạy thẳng", text, relative)
            self.assertIn("Read-Before-Edit", text, relative)
            self.assertIn("Loop Breaker", text, relative)
            self.assertIn("migration", text, relative)
            self.assertIn("commit/push", text, relative)


if __name__ == "__main__":
    unittest.main()
