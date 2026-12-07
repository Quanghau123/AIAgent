# Changelog

All notable changes to AIAgent are documented here.

## 0.1.7 - 2026-12-07

### Added & Fixed

- **Zero-Drop Long BA Reading & Pre-BA Triage**:
  - Added `skills/flow-requirements-elicitation/scripts/shard_doc.py` to losslessly split long BA/spec documents (`> 250` lines or `> 12 KB`) along heading boundaries (outside code fences) with byte-exact SHA-256 verification and a compact `00-index.md` sequential reading checklist.
  - Updated `flow-requirements-elicitation`, `ba-analyst` (core + Claude adapter), `rules/skills-routing.md`, `FLOW.md`, and `WORKFLOW.md` with **Pre-BA Ingest** (cited notes), **Idea Stress-Test**, and **Chunked Reading & Sharding Gate**.
- **Review Cross-Checks (`Claims Check` & `Deletion Check`)**:
  - Added `Claims Check` (PR/report claims verified against actual diff) and `Deletion Check` (guard/auth/token/tracking accidental removal check) to `aiagent-review`, `ops-code-review-checklist`, `FLOW.md` (Branch 5), and `rules/skills-routing.md`.
- **Skill Eval & Trigger Matrix**:
  - Added `skills/flow-skill-creator/scripts/eval_triggers.py` and **MODE C — Eval & Trigger Matrix** in `flow-skill-creator` to audit description quality and detect trigger-overlap risks across all 43 skills.
- **Retrospective Pitfalls & Local Custom Overrides**:
  - Added `Retrospective & Agent Pitfalls` to `flow-delivery-report`, `docs/report/template-delivery-report.md`, `WORKFLOW.md`, and `rules/skills-routing.md`.
  - Added `.aiagent/custom/` local override convention to `aiagent-setup` and `rules/AGENTS.md` (Rule #6) so repo-specific rules stay intact across plugin upgrades.
- **Test Hardening**:
  - Added `tests/test_new_scripts.py` (lossless sharding, binary rejection, trigger matrix scan) and skipped `__pycache__`/`.pyc` in `tests/test_core_layout.py`.

## 0.1.6 - 2026-11-27

### Added & Fixed

- **Template Alignment & Preload Safety**:
  - Synced `docs/requirements/template-requirement.md` (`**Spec Review:** Not reviewed`, per-step discussion blocks, Actors, Business Rules, Phase structure) and `docs/plans/template-feature-plan.md` (`OPEN (BLOCKING)` & `aiagent-test-crafting` gate items, `Database Design Baseline`).
  - Added generous headroom under Antigravity's 24,000-byte preload limit by moving extended sections of `code-api-design`, `code-automapper`, and `code-ef-core` to `references/appendix.md` (with sequential `0..23` section numbering in `code-api-design`).
- **Per-Skill Structure & Authoring Guardrails**:
  - Standardized `## Done when:` / `## Next step:` across `aiagent-test-crafting`, `infra-e2e-verification`, `flow-humanizer`, `flow-onboard`, and `flow-skill-creator`.
  - Added concrete examples to `aiagent-setup`, `aiagent-fast`, `aiagent-flow`, and `aiagent-review`, fixed unprefixed skill references in `flow-new-flow-output` and `flow-requirements-output`, and updated column-width notes in `flow-onboard/references/visuals.md`.
  - Embedded anti-regression authoring guardrails (`<= 21,000B` target, 24KB appendix splitting, graph wiring, and prefix/portability checks) into `rules/skills-routing.md` and `skills/flow-skill-creator/SKILL.md`, locked by `tests/test_workflow_graph.py`.

## 0.1.5 - 2026-11-27

### Added & Fixed

- **Workflow & Neural Graph Connectivity (Phase 1)**:
  - Wired `aiagent-test-crafting` (Dual-Gate), `ops-facade-reuse`, and `ops-message-convention` into `implement-agent` (core + Claude adapter), `WORKFLOW.md`, and `aiagent-fast` (Rapid-Synapse Mode).
  - Connected `flow-spec-review` across `WORKFLOW.md`, `aiagent-flow`, `commands/aiagent-flow.md`, `orchestrator-agent` (`spec-review` route), `ba-analyst`, `plan-agent`, and `flow-requirements-elicitation` / `flow-requirements-output` (`**Spec Review:**` status + per-step discussion blocks).
  - Added `## Pre-Implementation Gate` to `flow-plan-output` and enforced Intake Gate (`OPEN (BLOCKING)`) in `plan-agent` + `implement-agent`.
  - Split oversized sections of `code-api-design`, `code-automapper`, `ops-solution-design` (into `references/appendix.md`), and `rules/architecture.md` (into `docs/ARCHITECTURE_APPENDIX.md`) so all preloaded bodies fit within Antigravity's 24,000-byte limit with zero content loss.
  - Added regression suite `tests/test_workflow_graph.py`.
- **Hardening & Public Data Hygiene (Phase 2)**:
  - Added `Grep` fallback instructions when LSP tools are unavailable in `aiagent-test-crafting` and `FLOW.md`, and mapped standalone utility skills (`aiagent-setup`, `flow-onboard`, `flow-humanizer`, `flow-skill-creator`) in `FLOW.md`.
  - Sanitized remaining project-specific sample slugs to generic domain examples (`order`/`v2` and quota allocation), fixed broken doc paths in `flow-delivery-report` and `flow-onboard/references/audiences.md`, added `.gitattributes`, and silenced intentional failure stdout/stderr in `tests/test_sync_plugin_version.py`.

## 0.1.4 - 2026-11-27

### Added

- `flow-spec-review` skill (`skills/flow-spec-review/`): cross-functional BA–Dev–QC specification review with 5 audit axes (ISO 29148 and Decision Table, Big-O converted to concrete cost for BA/QC, Full vs Incremental recomputation and ATAM trade-offs, Software FMEA and lock contention control, design-doc style testability and rollout), per-step "Vấn đề cần làm rõ và thảo luận" blocks, and an Adaptive Scope Gate (expanded catalog to 43 skills).
- Wired `flow-spec-review` into `FLOW.md` (Branch 1 step 2 and Branch 6 step 3) and the Neural Handoff Matrix in `rules/skills-routing.md`.

## 0.1.3 - 2026-11-18

### Added

- `flow-onboard` skill (`skills/flow-onboard/`): single-file multi-language interactive HTML explainer (`stepper`, `scroll`, `onepage`, slides/video export) with fixed `flow` and `sequence` diagram layout spacing and collision checks (expanded catalog to 42 skills).
- `infra-e2e-verification` skill and Safe Reuse & Latent Risk Disclosure across `CODEX.md`, `rules/AGENTS.md`, `ops-facade-reuse`, `aiagent-fast`, `implement-agent`, `flow-delivery-report`, and `docs/report/template-delivery-report.md`.
- Antigravity plugin support (`.antigravity-plugin/plugin.json`, `rules/AGENTS.md` with template fallback and 5D review PoC handoff enforcement, YAML-list native tools in `agents/*.md`, synced Claude adapters under `adapters/claude/agents/`).

## 0.1.2 - 2026-11-12

### Added

- `aiagent-test-crafting` skill and slash command `/aiagent:aiagent-test-crafting`: Dual-Gate testing framework and 6-dimension business omission hunter.
- Mandatory Dual-Gate testing mandate in `FLOW.md` for all code modification workflows (Pre-Code impact analysis and Pre-QC black-box verification).
- Integration into Neural Handoff Matrix (Chặng 4) in `rules/skills-routing.md` and expanded catalog to 40 skills.

## 0.1.1 - 2026-11-10

### Added

- Native slash commands for Claude Code: `/aiagent-flow`, `/aiagent-review`, and `/aiagent-bootstrap`.
- Comprehensive plugin manifest and metadata validation test suite (`tests/test_plugin_manifest.py`).
- Full multi-node and multi-cluster production synchronization patterns: Inventory Quota Partitioning, Causal Dependency Staging, True Bulk Network, and Dual-Bound Lock Protection.
- Dynamic 6-branch decision tree workflow and specialized artifact templates (`template-delta-spec.md`, `template-bugfix-rca.md`, `template-review-report.md`).

## 0.1.0 - 2026-11-09

### Added

- Shared portable core for skills, rules, and agent templates.
- Thin Codex and Claude Code marketplace adapters.
- Project-copy bootstrap and read-only diff tooling.
- Automated validation for layout, adapters, bootstrap safety, diff behavior, logging, and publication documentation.
- A generic developer reference library with guarded Git, .NET, EF Core, PostgreSQL, and diagnostics runbooks.
