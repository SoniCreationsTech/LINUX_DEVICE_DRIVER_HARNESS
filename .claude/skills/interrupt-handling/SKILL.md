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

## Review checkpoints
- Locate request/free and synchronization APIs in the exact target kernel source. Identify whether the line is shared, level/edge triggered, and how device pending state is read and acknowledged.
- On shared IRQs, return IRQ_NONE when the device did not assert the interrupt; do not unconditionally claim it. Hard IRQ context cannot sleep; use a threaded handler or appropriate deferred work for blocking operations.
- Before freeing dependent state, stop new device events and synchronize in-flight IRQ/work completion in an order consistent with the selected kernel API. Do not hold a lock that the completion path needs while waiting.
- Negative case: queue work from IRQ, remove driver before worker completes. Expected review evidence: cancellation/drain ordering and no use-after-free; runtime requires an isolated test with a suitable device model.
