"""Fail-closed release evidence manifest verifier (not a trust authority)."""
import argparse
import hashlib
import json
import re
from pathlib import Path

GATES = ('requirements', 'source', 'design', 'build', 'static_analysis', 'tests', 'review')


def verify(manifest: dict, root: Path) -> dict:
    root = root.resolve(strict=True)
    target = manifest.get('target_commit')
    if not isinstance(target, str) or not re.fullmatch(r'[0-9a-f]{40}', target):
        raise ValueError('Expected a full 40-character target kernel Git SHA')
    candidate = manifest.get('candidate_commit')
    if not isinstance(candidate, str) or not re.fullmatch(r'[0-9a-f]{40}', candidate):
        raise ValueError('Expected a full 40-character candidate Git SHA')
    results = {}
    for gate in GATES:
        item = manifest.get('gates', {}).get(gate, {})
        status = item.get('status', 'NOT_RUN')
        if status != 'PASS':
            results[gate] = status if status in ('FAIL', 'BLOCKED', 'NOT_RUN') else 'BLOCKED'
            continue
        try:
            relative = Path(item['evidence'])
            if relative.is_absolute() or '..' in relative.parts:
                raise ValueError('unsafe evidence path')
            evidence = (root / relative).resolve(strict=True)
            if not evidence.is_relative_to(root) or not evidence.is_file() or not evidence.stat().st_size:
                raise ValueError('invalid evidence file')
            digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
            results[gate] = 'PASS' if (digest == item['sha256'] and
                                      item.get('candidate_commit') == candidate and
                                      item.get('target_commit') == target) else 'BLOCKED'
        except (KeyError, TypeError, ValueError, OSError):
            results[gate] = 'BLOCKED'
    return {'status': 'PASS' if all(v == 'PASS' for v in results.values()) else 'BLOCKED',
            'gates': results, 'note': 'Hashes establish integrity, not authenticity or test quality.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--root', required=True, type=Path)
    args = parser.parse_args()
    result = verify(json.loads(args.manifest.read_text()), args.root)
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
