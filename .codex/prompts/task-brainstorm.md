---
name: task-brainstorm
description: Use before planning or implementing a non-trivial code task. Performs project discovery, requirement understanding, impact analysis, risk detection, reuse search, and outputs a brainstorm artifact using `docs/brainstorms/template-brainstorm.md` when persistent output is needed.
---

# Task Brainstorm

Use this skill before planning or implementing non-trivial work. It is the discovery + analysis phase; do not code in this step unless the user explicitly asked to continue after brainstorming.

## Template Source

When creating a persistent brainstorm artifact, read and copy:

```text
docs/brainstorms/template-brainstorm.md
```

Do not invent a new format. Keep the template headings so later plan/implement/review steps can find the needed data.

## Output Path

```text
docs/brainstorms/<project-or-feature>-<task-or-feature>-brainstorm.md
```

Rules:

- Use `kebab-case`, no spaces, no accents.
- Include TASK-ID in slug if one exists.
- Update the existing brainstorm for the same scope instead of creating duplicates.
- Never overwrite `docs/brainstorms/template-brainstorm.md`.

## BA Source Splitting

Nếu user cung cấp BA source lớn có nhiều module/CRUD/rule, không nhét chung vào một artifact. Đọc `docs/ba/README.md`, tách thành các BA docs nhỏ bằng `docs/ba/template-ba-module.md`, tạo `docs/ba/<source-slug>-split-index.md` theo `docs/ba/template-ba-split-index.md`, rồi mới brainstorm cho từng chức năng.

## Required Inputs

- User request and any TASK-ID/feature slug/module/endpoint.
- Relevant docs in `docs/`, especially `docs/ba/README.md` and related `docs/ba/*` files when business context is needed.
- Existing code patterns related to the module/service/API/entity.
- Applicable rules from `AGENTS.md`, `FLOW.md`, `CODEX.md`, `WORKFLOW.md`, and `agent/shared/rules/skills-routing.md`.

## Analysis Checklist

- Requirement summary: what the user wants, business goal, technical goal.
- Scope: affected modules, services, database, API/consumer, event, cache, background job, schedule.
- Existing implementation: similar modules, services, base classes, repositories, DTOs, validators, mappers, helpers, middleware/filter/pipeline behavior.
- Convention: folder, naming, response, exception, logging, validation, mapping, AutoMapper/ProjectTo if used, async/cancellation.
- Design concerns: transaction, idempotency, retry, cache, integration, security, performance, migration, backward compatibility, and whether the work should be split into smaller reviewable/testable phases.
- Risks/open questions: missing info, rule conflict, assumptions needing confirmation.

## Required Sections

If writing to `docs/brainstorms`, keep every section from `template-brainstorm.md`. If data is missing, write `N/A`, `TBD`, or `Chưa xác minh` with a reason; do not delete sections.

## Checklist Before Save

- [ ] Read `docs/brainstorms/template-brainstorm.md`.
- [ ] Filename matches `docs/brainstorms/<project-or-feature>-<task-or-feature>-brainstorm.md`.
- [ ] Requirement summary is rewritten in agent wording, not just copied.
- [ ] Rule/convention, impact, reuse, design options, task breakdown recommendation, verification strategy, risks, and next step are present.
- [ ] Open questions and assumptions are explicit.



