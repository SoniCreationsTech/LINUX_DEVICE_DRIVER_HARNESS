"""Local lexical retrieval with bounded reads and source-line citations."""
import argparse
import json
import heapq
import re
from pathlib import Path

ALLOWED = {'.c', '.h', '.rst', '.md', '.txt', '.yaml', '.dts', '.dtsi'}
TOKEN = re.compile(r'[A-Za-z_][A-Za-z_0-9]*')


def search(root: Path, query: str, limit: int = 5) -> list[dict]:
    root = root.resolve(strict=True)
    if not root.is_dir() or not 1 <= limit <= 20:
        raise ValueError('Expected a source directory and limit 1..20')
    terms = set(TOKEN.findall(query.lower()))
    if not terms:
        return []
    def chunks():
        for path in root.rglob('*'):
            if (path.is_symlink() or not path.is_file() or path.suffix not in ALLOWED
                    or any(p.startswith('.') for p in path.relative_to(root).parts)):
                continue
            if not path.resolve().is_relative_to(root) or path.stat().st_size > 512_000:
                continue
            try:
                lines = path.read_text(encoding='utf-8').splitlines()
            except (UnicodeError, OSError):
                continue
            for start in range(0, len(lines), 12):
                chunk = '\n'.join(lines[start:start + 12])
                score = len(terms.intersection(TOKEN.findall(chunk.lower())))
                if score:
                    yield {'path': path.relative_to(root).as_posix(),
                                    'start_line': start + 1,
                                    'end_line': min(start + 12, len(lines)),
                                    'score': score, 'text': chunk}
    return heapq.nsmallest(limit, chunks(), key=lambda r: (-r['score'], r['path'], r['start_line']))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('query')
    parser.add_argument('--limit', type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(search(args.root, args.query, args.limit), indent=2))


if __name__ == '__main__':
    main()
