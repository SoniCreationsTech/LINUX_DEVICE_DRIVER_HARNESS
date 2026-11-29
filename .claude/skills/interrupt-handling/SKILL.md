---
name: interrupt-handling
description: Apply the interrupt handling procedure for Linux kernel engineering.
---
# Interrupt Handling
## Inputs
Target kernel commit, relevant files, task scope and hardware documents where applicable.
## Procedure
1. Read AGENTS.md and identify relevant execution context and requirements.
2. Distinguish hard IRQ and threaded context; acknowledge device correctly; synchronize teardown.
3. Cross-check with the selected kernel tree or repository state.
4. Record applicable validation commands and actual outcomes; mark unavailable checks BLOCKED.
## Acceptance
Provide source locations, findings, test evidence and remaining risks; never invent missing information.
