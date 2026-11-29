# KernelForge AI implementation master prompt
Act as a principal Linux kernel engineer and agent harness architect. Expand this starter into a functional framework; inspect the workspace first and preserve existing files. Use supported Claude Code agents, skills and hooks. The shared rules in AGENTS.md are mandatory.

## Phases
1. Verify agent definitions and expand skills with subsystem-specific examples, debugging procedures, and acceptance criteria.
2. Implement deterministic Python workflow state, schemas, command runner, approval policy, task routing, bounded retry, checkpoint/resume, evidence collector and reports. No unrestricted shell.
3. Add wrappers for target source search, Kbuild, checkpatch, Sparse, Coccinelle, KUnit, kselftest, QEMU and DT validation. Capture tool availability, commands, return codes, versions and logs. Avoid privileged host operations.
4. Implement one software-only character driver and userspace test; test in an isolated guest. Then expand to platform, GPIO, I2C, SPI, PCIe and DMA examples only with grounded hardware documentation.
5. Add optional local MCP servers for read-only source, docs and datasheets plus separately approved validation execution. Prefer exact search before optional semantic RAG; retain document revisions and source locations.
6. Add benchmark cases for races, lifetime, error paths, DMA and API drift. Compare baseline and harness-assisted output using independent tests. Add CI, security checks, documentation, and reproducible builds.
7. Publish all eligible files to the authorized private GitHub repository after diff, secret and licensing checks. Use feature branches and PRs for subsequent work; verify actual remote SHA and CI status. Never fabricate results or bypass branch protection.

## Required outputs
Requirements, source-backed design, implementation, build, applicable static analysis and tests, independent review, evidence, unresolved issues and patch. Status values PASS, FAIL, SKIPPED, BLOCKED, NOT_APPLICABLE, NOT_RUN. Missing mandatory evidence blocks release. Do not imply the starter is a production implementation.
