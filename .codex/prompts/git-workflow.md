---
name: git-workflow
description: Use when the user explicitly asks to commit, branch, push, or open a PR. Enforces no-secret checks, scoped diffs, conventional commit style when applicable, and never commits/pushes without user approval.
---

# Git Workflow

Use this skill only when the user explicitly asks for Git delivery work such as commit, branch, push, PR, or status handoff.

## Rules

- Do not commit, branch, push, reset, rebase, or open PR unless the user explicitly asks.
- Do not revert changes you did not create.
- Always inspect current changes before commit: `git status`, then focused diff for changed files.
- Run a no-secret check before commit: credential, token, API key, password, connection string, private key, `.env` leakage.
- Keep commit scope small and aligned with the user request.
- Prefer conventional commit style if the repo uses it; otherwise follow existing commit history.
- If TASK-ID/issue ID exists in docs/user request, include it according to repo convention.

## Branch Flow

1. Check current branch and status.
2. If user asked for a branch, create/switch only after confirming branch name when ambiguous.
3. Stage only files in scope.
4. Commit with concise message.
5. Push/open PR only if user asked.

## PR Checklist

- Summary of changes.
- Tests/build/verify run or blocker.
- Migration note if schema/config changed.
- Risk/backward compatibility note if relevant.

## Stop Conditions

Stop and ask user if:

- Unrelated local changes are present and staging scope is unclear.
- Secrets are detected.
- Branch target/base is ambiguous.
- Tests fail for reasons not clearly related to the requested change.
