# FLOW.md

Route each request before loading context or changing code.

1. Read `AGENTS.md`, then this file, `CODEX.md`, and the skills routing index.
2. Locate only the business artifact, module, endpoint, or task that the request names.
3. For new features or non-trivial work, establish the database schema and model baseline upfront, inspect impact and existing patterns, write a plan, and obtain approval before implementation.
4. Load only the technical skills that match the files being changed.
5. Run focused verification, review security and performance impacts, and record delivery evidence.

## Project boundaries

- Keep project-specific requirements, architecture decisions, and business logic in this repository.
- Treat bootstrap content as editable local policy; upstream updates are reviewed through a diff, never overwritten automatically.
- Do not scan unrelated documentation or skills by default.
