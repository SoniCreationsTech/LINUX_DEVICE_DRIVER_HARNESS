"""Deterministic starter structure checks (not kernel validation)."""
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]
def validate(root=ROOT):
    errors = []
    for required in ('README.md','CLAUDE.md','AGENTS.md','MASTER_PROMPT.md','rules/engineering.md'):
        if not (root / required).is_file(): errors.append(f'Missing {required}')
    for group, pattern in (('agents','*.md'),('skills','*/SKILL.md')):
        files = sorted((root / '.claude' / group).glob(pattern))
        if not files: errors.append(f'No {group} definitions')
        for f in files:
            name = f.stem if group == 'agents' else f.parent.name
            data = f.read_text(encoding='utf-8')
            front = data.split('---',2)
            if len(front) != 3 or front[0] or not re.search(r'^name: '+re.escape(name)+r'$',front[1],re.M) or not re.search(r'^description: .+',front[1],re.M) or not front[2].strip():
                errors.append(f'Invalid definition: {f.relative_to(root)}')
    return errors
if __name__ == '__main__':
    errors = validate()
    print('\n'.join(errors) if errors else 'PASS: starter structure checks (not kernel validation)')
    raise SystemExit(bool(errors))
