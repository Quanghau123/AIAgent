# CODEX.md

## Engineering standards

- Understand the requirement, impact, conventions, and reusable patterns before implementation.
- Prefer an existing project pattern, then extend it; create a new abstraction only when no suitable pattern exists.
- Keep changes minimal, cohesive, and scoped to the request.
- Do not hardcode credentials or log secrets or personal data.
- Validate external input and handle failures without silently losing data.
- Use the standard library or existing dependencies before adding a dependency.

## Verification

- Add focused automated tests for new behavior when the repository has a test pattern.
- Run the smallest relevant check first and document blockers when verification cannot run.
- Review changed behavior for correctness, performance, security, and documentation consistency.

## Git

- Do not create migrations, commits, pushes, or pull requests unless the repository owner explicitly requests them.
- Do not revert changes that were not made for the active request.
