"""Validate the supported flat YAML subset used by current definitions, not client discovery."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
EXPECTED=27
TOOLS={'Read','Grep','Glob','Edit','Write'}


def validate(root=ROOT):
    errors=[]
    for required in ('README.md','CLAUDE.md','AGENTS.md','MASTER_PROMPT.md','rules/engineering.md'):
        if not (root/required).is_file():errors.append(f'Missing {required}')
    for group,pattern in (('agents','*.md'),('skills','*/SKILL.md')):
        files=sorted((root/'.claude'/group).glob(pattern));names=set()
        if len(files)!=EXPECTED:errors.append(f'Expected {EXPECTED} {group}, got {len(files)}')
        for f in files:
            name=f.stem if group=='agents' else f.parent.name
            try:
                data=f.read_text(encoding='utf-8').splitlines()
                if not data or data[0]!='---':raise ValueError()
                end=data.index('---',1);fields={}
                for line in data[1:end]:
                    m=re.fullmatch(r'([a-z]+): (\S[^\n]*)',line)
                    if not m or m[1] in fields:raise ValueError()
                    fields[m[1]]=m[2]
                allowed={'name','description','tools'} if group=='agents' else {'name','description'}
                if set(fields)!=allowed or fields['name']!=name or name in names or not re.fullmatch(r'[a-z0-9-]+',name) or not ''.join(data[end+1:]).strip():raise ValueError()
                if group=='agents':
                    tools=[x.strip() for x in fields['tools'].split(',')]
                    if not tools or len(set(tools))!=len(tools) or not set(tools)<=TOOLS:raise ValueError()
                names.add(name)
            except (ValueError,KeyError,OSError,UnicodeError):errors.append(f'Invalid definition: {f.relative_to(root)}')
    return errors

if __name__=='__main__':
    errors=validate();print('\n'.join(errors) if errors else 'PASS: starter structure checks (not client or kernel validation)');raise SystemExit(bool(errors))
