---
name: task-writing-plan
description: Use after requirement/brainstorm is clear and before touching code. Writes a generic, agent-executable implementation plan with phases, files, validation, tests, manual verification, risks, and delivery artifacts.
---

# Task Writing Plan

Use this skill after requirement and brainstorm are clear. The output must be executable by an implementation agent and must not hardcode a framework/pattern unless the repo already uses it.

## Inputs

- Requirement or accepted user request.
- Brainstorm/discovery summary if available.
- Existing conventions and reusable patterns.
- Affected modules/services/API/database/jobs/integrations.
- Known risks/open decisions.

## Plan Rules

- Split work when the request has multiple business rules, calculations, query/projection logic, API contracts, state transitions, or side effects; do not split mechanically for simple tasks.
- Keep phases independently understandable and ordered by dependency.
- Do not invent architecture; follow existing repo convention.
- Include expected files only when known; otherwise describe discovery target.
- Include migration note if schema/entity/ORM configuration changes.
- Include unit test focused areas per phase if repo has test pattern.
- Include manual verification for API/integration/runtime behavior.

## Output Format

```markdown
# Implementation Plan - <feature/task>

## Goal

## Scope

## Non-Goals

## Context / Existing Patterns

## Risks / Open Questions

## Phases

### Phase 1 - <name>
- [ ] Objective:
- [ ] Files/areas:
- [ ] Implementation notes:
- [ ] Mapping/projection notes (ProjectTo if AutoMapper convention applies):
- [ ] Validation/tests:
- [ ] Manual verification:

## Migration Notes

## Verification Checklist

## Delivery Artifacts
- [ ] `docs/new_flows/*` if behavior changes
- [ ] `docs/Test/*` if verification guide is needed
- [ ] `docs/report/*` for delivery status
```

Save to `docs/plans/<artifact-group-slug>-plan.md` unless user asks for inline output only.
