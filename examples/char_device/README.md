# Bounded character-device echo example

The misc device exposes `/dev/kf_echo` with mode 0600. Each open file description owns a separate 256-byte buffer and read cursor. Writes replace its contents and rewind the internal cursor; reads consume it until EOF. Oversized writes fail with EMSGSIZE. A mutex protects the buffer and cursor, including shared-descriptor use; user copies can sleep. `stream_open` disables seeking and positional I/O. No hardware, IRQ or DMA is involved.

Build from the repository root with `python3 -m harness.build --headers /path/to/prepared/kernel/headers`. Do not load this module on a production or host system. Runtime testing requires an explicitly authorized disposable Linux VM using the exact matching kernel and headers. After loading in that VM, open once using `os.open('/dev/kf_echo', os.O_RDWR)`, write `b'hello'`, read five bytes, verify EOF, test oversized writes and independent opens, then close and unload. This procedure has not been executed by the build harness.

This example C file is GPL-2.0-only; see COPYING. The framework-wide license is not selected.
