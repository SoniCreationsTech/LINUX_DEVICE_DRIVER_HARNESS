# Implementation status
- 27 agents and 27 skills: starter definitions, structural validation.
- Local build wrapper, bounded character-device module, lexical source search, evidence manifest gates and staged secret checks: implemented.
- Optional MCP source search adapter: implemented; SDK integration not verified in the local environment.
- Automated CI workflow: defined; remote run unverified.
- Future: target-specific drivers, full kernel source validation, QEMU runtime testing, sparse/checkpatch, vector RAG and model-driven orchestration.
- Framework-wide licensing: pending owner decision. Target visibility and remote permissions must be verified before publishing.

## Remediation candidate (local only)
- Scoped read-only gateway, authenticated approval ledger, signed gate-record verifier, isolated build run directories and manual durable state implemented. No OS sandbox or trusted release collector is established.
- Guest test cases and benchmark task corpus added; actual QEMU and model experiments remain BLOCKED.
- Previous CI applies only to the starter tree. Remediation CI has not run.
