"""Optional read-only MCP adapter. Requires the official Python MCP SDK."""
import os
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from harness.search import search

# Explicit startup configuration; clients cannot change the search root.
ROOT = Path(os.environ['KERNELFORGE_SOURCE_ROOT']).resolve(strict=True)
if not ROOT.is_dir():
    raise ValueError('KERNELFORGE_SOURCE_ROOT must be a directory')
server = FastMCP('kernelforge-source')


@server.tool()
def kernel_source_search(query: str, limit: int = 5) -> list[dict]:
    """Return local source excerpts with paths and line numbers; no network or shell."""
    return search(ROOT, query, limit)


if __name__ == '__main__':
    server.run(transport='stdio')
