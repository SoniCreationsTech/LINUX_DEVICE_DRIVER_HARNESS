---
name: synchronization
description: Apply the synchronization procedure for Linux kernel engineering.
---
# Synchronization
## Inputs
Target kernel commit, relevant files, task scope and hardware documents where applicable.
## Procedure
1. Read AGENTS.md and identify relevant execution context and requirements.
2. List shared data and contexts; select locks; define lock ordering; review sleepability and lifetime.
3. Cross-check with the selected kernel tree or repository state.
4. Record applicable validation commands and actual outcomes; mark unavailable checks BLOCKED.
## Acceptance
Provide source locations, findings, test evidence and remaining risks; never invent missing information.
