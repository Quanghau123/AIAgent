# WORKFLOW.md

## Delivery flow

```text
request
→ route and inspect context
→ identify impact, reusable patterns, and database baseline
→ plan and approval for non-trivial work (data layer first)
→ implement in small verified steps
→ focused tests and review
→ project delivery artifacts
→ commit or push only when requested
```

## Completion checklist

- The implementation matches the approved scope.
- Relevant project rules and technical skills were loaded.
- Focused verification ran, or its blocker is documented.
- Security, performance, and maintainability impacts were reviewed.
- Behavior changes have matching project documentation, tests, and report artifacts where the project requires them.
