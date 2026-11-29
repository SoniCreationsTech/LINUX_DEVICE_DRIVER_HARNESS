---
name: character-driver
description: Apply the character driver procedure for Linux kernel engineering.
---
# Character Driver
## Inputs
Target kernel commit, relevant files, task scope and hardware documents where applicable.
## Procedure
1. Read AGENTS.md and identify relevant execution context and requirements.
2. Choose appropriate subsystem or miscdevice; validate open/read/write lifetime, user copies and removal.
3. Cross-check with the selected kernel tree or repository state.
4. Record applicable validation commands and actual outcomes; mark unavailable checks BLOCKED.
## Acceptance
Provide source locations, findings, test evidence and remaining risks; never invent missing information.
