"""Legacy release CLI is intentionally fail-closed pending a trusted collector."""
import argparse
import json
import re
from pathlib import Path
from harness.evidence import REQUIRED
GATES = tuple(REQUIRED)


def verify(manifest, root):
    if not isinstance(manifest, dict):
        return {'status':'BLOCKED','gates':dict.fromkeys(GATES,'BLOCKED')}
    for key in ('target_commit','candidate_commit'):
        if not isinstance(manifest.get(key),str) or not re.fullmatch(r'[0-9a-f]{40}',manifest[key]):
            raise ValueError('invalid commit identity')
    records=manifest.get('gates',{})
    if not isinstance(records,dict): records={}
    return {'status':'BLOCKED','gates':{g:'BLOCKED' if g in records else 'NOT_RUN' for g in GATES},
            'note':'Unsigned legacy manifests cannot authorize release; trusted v2 collectors are not configured.'}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('manifest',type=Path); p.add_argument('--root',required=True,type=Path); a=p.parse_args()
    try: result=verify(json.loads(a.manifest.read_text()),a.root)
    except (ValueError,OSError,TypeError): result={'status':'BLOCKED','reason':'invalid manifest'}
    print(json.dumps(result,indent=2)); return 1

if __name__=='__main__': raise SystemExit(main())
