---
name: kernel-build
description: Apply the kernel build procedure for Linux kernel engineering.
---
# Kernel Build
## Inputs
Target kernel commit, relevant files, task scope and hardware documents where applicable.
## Procedure
1. Read AGENTS.md and identify relevant execution context and requirements.
2. Check target configuration and toolchain; use Kbuild with a separate output directory; record return codes and logs.
3. Cross-check with the selected kernel tree or repository state.
4. Record applicable validation commands and actual outcomes; mark unavailable checks BLOCKED.
## Acceptance
Provide source locations, findings, test evidence and remaining risks; never invent missing information.
