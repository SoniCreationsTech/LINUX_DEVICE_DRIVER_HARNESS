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

## Review checkpoints
- Locate DMA API documentation and target bus example. Check device mask setup return, coherent versus streaming ownership, direction and size consistency.
- Check dma_mapping_error before using a streaming DMA address; unwind only mappings that actually succeeded. For scatter-gather, distinguish the mapped segment count from the original input count for the applicable API.
- Do not reuse CPU-owned buffers while device owns streaming mappings; synchronize when required. Stop device DMA and wait for completion before unmapping or freeing.
- Negative case: mapping fails after one successful mapping; demonstrate exactly one cleanup and no hardware submission with an invalid DMA address. Treat hardware validation as NOT_RUN without evidence.
