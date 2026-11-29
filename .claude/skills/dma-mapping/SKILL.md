---
name: dma-mapping
description: Apply the dma mapping procedure for Linux kernel engineering.
---
# Dma Mapping
## Inputs
Target kernel commit, relevant files, task scope and hardware documents where applicable.
## Procedure
1. Read AGENTS.md and identify relevant execution context and requirements.
2. Select coherent or streaming mapping; check mask, direction and mapping error; sync ownership and pair map/unmap.
3. Cross-check with the selected kernel tree or repository state.
4. Record applicable validation commands and actual outcomes; mark unavailable checks BLOCKED.
## Acceptance
Provide source locations, findings, test evidence and remaining risks; never invent missing information.
