# KernelForge AI introductory lab

Baseline inspected: 57b4d562030dc70ed8259c9484cd11a01bdbf557. This training branch adds a minimal hello module and a quick-start guide; the full eight-example add-on, presentations and build logs are delivered separately and are not in this branch.

## Existing harness (run from repository root)

```sh
python3 harness/validate.py
python3 -m unittest discover -s tests -v
python3 tools/scan_secrets.py
python3 -m harness.search --root examples 'mutex kf_read'
python3 -m harness.build --headers /path/to/trusted/prepared/headers
```

The existing build runner builds only the original echo device. The optional MCP adapter exposes read-only lexical source search. Agent and skill definitions are instructions, not proof of autonomous orchestration.

## Hello module

Use a Linux test environment with trusted prepared headers, make and a compatible compiler.

```sh
make -C /path/to/trusted/prepared/headers M="$PWD/training/hello" W=1 modules
```

The exact hello C source in this branch was compiled successfully in a separate add-on against Debian Linux 6.12.107 x86_64 headers (source SHA-256 893b11c10029503d5d1c744c64ab09e616557c5b9bc8d79514a54f6334d0a2a7). This does not establish remote CI or runtime success. Do not load experimental modules on a host or production system. In a matching, authorized disposable VM only, verify initialization and exit messages, then clean the test build. No runtime evidence collected.

## AI prompt

Read AGENTS.md and rules/engineering.md. Use driver-developer and kernel-build instructions where supported. Review training/hello/kf_hello.c, cite target APIs, explain initialization and exit, and request permission before any privileged actions. Record actual commands, exit codes and evidence; mark unexecuted checks NOT_RUN.

## Remaining work

Integrate and review the complete local lab package separately. Verify MCP client invocation, full kernel source retrieval, static analysis, QEMU, hardware integration, independent review, framework license and release evidence before claiming production readiness.
