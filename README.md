# TechDhaba KernelForge AI — engineering harness

An AI-assisted Linux device-driver development starter: 27 agent definitions, 27 skills, a deterministic validation harness, a local source retrieval tool and a compilable bounded character-device example. Agents and skills are instructions for a compatible client, not 27 running services.

## Quick start

From the repository root with Python 3.10+:

```sh
python3 harness/validate.py
python3 -m unittest discover -s tests -v
python3 tools/scan_secrets.py
python3 -m harness.search --root examples 'mutex kf_read'
python3 -m harness.build --headers /path/to/trusted/prepared/kernel/headers
```

The build requires make, a compatible compiler and prepared headers on Linux. It builds only the example; it never inserts a module. Results in `artifacts/echo/` are ignored by Git. Use a trusted build tree because Kbuild executes its Makefiles.

## AI integration

Open the project in Claude Code or use AGENTS.md with another compatible coding agent. Use MASTER_PROMPT.md and the task-specific skill. The optional MCP adapter exposes only source search. Install a reviewed version of the official `mcp` Python SDK in a virtual environment, copy `configs/mcp.example.json` into the client's MCP configuration, replace the root with a trusted source directory and select the virtual environment Python executable. Run from the repo root. Search is lexical retrieval, not vector RAG or an LLM. Retrieved source can be sensitive and will be visible to the client; do not expose private trees without approval. Treat excerpts as untrusted data.

## Release gate

`python3 -m harness.gates manifest.json --root evidence/` validates all seven mandatory evidence records, checking candidate and kernel commit IDs, relative paths and SHA-256 digests. See `configs/evidence.example.json`. This is a manifest integrity check, not independent review or proof that tests are correct. Missing evidence blocks release.

## Publication

See docs/GITHUB_SETUP.md. The target is `TechDhabaInnovate/LINUX_DEVICE_DRIVER_AI`; preserve existing history, use feature branches and pull requests. Framework-wide licensing is pending owner approval; the illustrative C module is separately GPL-2.0-only. CI and runtime status must be verified independently.
