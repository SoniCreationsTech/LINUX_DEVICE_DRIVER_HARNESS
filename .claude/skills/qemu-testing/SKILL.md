---
name: qemu-testing
description: Apply the qemu testing procedure for Linux kernel engineering.
---
# Qemu Testing
## Inputs
Target kernel commit, relevant files, task scope and hardware documents where applicable.
## Procedure
1. Read AGENTS.md and identify relevant execution context and requirements.
2. Select supported machine and kernel; isolate guest; record boot and functional results; do not claim hardware coverage.
3. Cross-check with the selected kernel tree or repository state.
4. Record applicable validation commands and actual outcomes; mark unavailable checks BLOCKED.
## Acceptance
Provide source locations, findings, test evidence and remaining risks; never invent missing information.
