# AIAgent

AIAgent is a portable collection of engineering skills, rules, agent templates, and project-copy tooling for Codex and Claude Code. Both hosts load the same `skills/` core; host manifests only describe that core.

## What it contains

- `skills/`, `rules/`, `agents/`, and `commands/`: the shared public core.
- `templates/project/`: a generic, editable copy for a target repository.
- `scripts/aiagent_project.py`: safe bootstrap and read-only comparison commands.
- `.codex-plugin/` and `.claude-plugin/`: thin host adapters.

AIAgent is independent from TDQ Workflow. TDQ may be installed separately as a workflow sidecar.

## Install

### Claude Code

After publishing this repository to GitHub, install a pinned release through its marketplace:

```text
/plugin install aiagent --marketplace Quanghau123/AIAgent
```

Replace the marketplace reference only when you publish under a different GitHub owner or repository name.

For development from a checkout:

```text
claude --plugin-dir .
```

### Codex

Add this repository to the Codex plugin marketplace, then install the `aiagent` plugin using the release version selected by your organization. The Codex adapter exposes the shared `skills/` directory and does not duplicate the core.

## Slash commands (Claude Code)

When installed as a Claude Code plugin, the following slash commands are directly available:

- `/aiagent-flow [request]`: Route and execute tasks through the 6-branch dynamic decision tree (`FLOW.md`).
- `/aiagent-review [scope]`: Run a comprehensive 5-dimension code review (Architecture, Concurrency, Security, Performance, Conventions) using `ops-code-review-checklist`.
- `/aiagent-bootstrap <target-dir>`: Safely bootstrap AIAgent rules and templates into a target project.

## Version pin and upgrade

Pin a release tag or immutable revision in each project's host configuration. Test a newer version in a sandbox project before changing the pin.

Bootstrap creates an editable local project copy and records its source version and managed file list:

```text
python scripts/aiagent_project.py bootstrap <target-project>
```

The command refuses to overwrite any existing project-copy file or metadata.

Before adopting a newer plugin version, run a read-only diff:

```text
python scripts/aiagent_project.py diff <target-project>
```

Exit status `0` means no differences, `1` means manual review is needed, and `2` means the command could not safely inspect the project copy. The diff command never writes the target project.

## Manual merge and rollback

Review every reported difference, merge only the upstream changes that fit the target repository, and keep its project-specific rules in the local copy. Do not copy the plugin installation into the project or edit the installed core.

To rollback, restore the previous version pin and keep the existing project copy. If a newer bootstrap template is needed, compare it first, then merge selected changes manually.

## Developer references

Reusable troubleshooting and operational notes are available in the [developer reference library](docs/references/README.md). Runbooks are guidance, not agent automation: follow their pre-check, confirmation, recovery and verification steps for state-changing operations.

## Public-data policy

This public package must contain only generic assets. Before release, follow [the public-data policy](docs/PUBLIC_DATA_POLICY.md): exclude credentials, customer data, business rules, local paths, generated runtime state, and cache directories. Review the staged release file list before publishing; exclude any asset that cannot be classified as generic.

## Development checks

```text
python -m unittest discover -s tests -p "test_*.py"
claude plugin validate .
```

`ruff` is optional when available:

```text
ruff check scripts tests
```

## License

[MIT](LICENSE)
