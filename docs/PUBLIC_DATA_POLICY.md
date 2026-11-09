# Public Data Policy

AIAgent is intended for public distribution. Release assets must not include data that belongs to a project, customer, organization, or individual.

## Must not include

- API keys, passwords, tokens, certificates, connection strings, or credentials.
- Customer data, personal data, support records, or production logs.
- Project-specific business rules, proprietary architecture, internal hostnames, or private URLs.
- Absolute local machine paths, plugin-cache paths, generated runtime state, or local reports.
- Automatically generated files that are not required to run the public package.

## Reference runbooks

Public reference runbooks may describe privileged or destructive operations only as guidance. They must use generic placeholders and include a pre-check, explicit confirmation, verification, and recovery or rollback guidance. They must not instruct an agent to execute the operation automatically.

## Release review

Before publishing a version:

1. Run the automated test suite and host validation.
2. Review the staged file list for generated state, logs, and unrelated project artifacts.
3. Scan the release tree for credentials and manually inspect findings without printing sensitive values.
4. Verify that only generic templates and documentation are included.

If a file cannot be classified as generic, exclude it until its contents have been reviewed and approved for public release.
