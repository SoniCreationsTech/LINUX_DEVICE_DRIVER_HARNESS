"""Signed gate records; trust configuration must be independently provisioned."""
import hmac
import re
import time
from harness.policy import canonical

REQUIRED = {
    'requirements': 'requirements', 'source': 'source_locations', 'design': 'hazards',
    'build': 'artifact_sha256', 'static_analysis': 'checks', 'tests': 'cases', 'review': 'findings',
}
HEX = re.compile(r'^[0-9a-f]{64}$')
GIT = re.compile(r'^[0-9a-f]{40}$')


def signed(record, key):
    return {'record': record, 'mac': hmac.digest(key, canonical(record), 'sha256').hex()}


def verify_records(manifest, identity, trust, now=None):
    """The caller must derive identity from the actual checked-out snapshot, not the manifest.
    Trust maps gate -> (producer identity, key), with separate review key. No signing CLI.
    Only authenticated collectors may create records; their test interpretation is trusted.
    """
    now = time.time() if now is None else now
    results = dict.fromkeys(REQUIRED, 'BLOCKED')
    try:
        if not isinstance(manifest, dict) or set(manifest) != {'version', 'identity', 'records'} or type(manifest['version']) is not int or manifest['version'] != 2 or manifest['identity'] != identity:
            raise ValueError('invalid manifest')
        if set(identity) != {'candidate_commit', 'candidate_tree', 'kernel_identity', 'config_sha256', 'toolchain', 'run_id'}:
            raise ValueError('incomplete identity')
        if not all(GIT.fullmatch(identity[k]) for k in ('candidate_commit','candidate_tree')) or not HEX.fullmatch(identity['config_sha256']) or not all(isinstance(v, str) and v for v in identity.values()):
            raise ValueError('invalid identity')
        if not isinstance(manifest['records'], dict) or set(manifest['records']) != set(REQUIRED) or set(trust) != set(REQUIRED):
            raise ValueError('incomplete gate inventory')
        if any(trust['review'][0] == trust[g][0] or trust['review'][1] == trust[g][1] for g in REQUIRED if g != 'review'):
            raise ValueError('review is not independent')
        for gate, field in REQUIRED.items():
            try:
                item = manifest['records'][gate]; r = item['record']; producer, key = trust[gate]
                if len(key) < 32 or set(item) != {'record','mac'} or set(r) != {'gate','identity','producer','issued','status','details'}:
                    continue
                if not hmac.compare_digest(item['mac'], hmac.digest(key, canonical(r), 'sha256').hex()): continue
                if r['gate'] != gate or r['identity'] != identity or r['producer'] != producer or r['status'] != 'PASS': continue
                if type(r['issued']) not in (int,float) or not 0 <= now-r['issued'] <= 86400: continue
                d = r['details']; value = d[field]
                if gate == 'build':
                    good = set(d) == {field,'exit_code'} and isinstance(value,str) and bool(HEX.fullmatch(value)) and type(d['exit_code']) is int and d['exit_code'] == 0
                elif gate in {'tests','static_analysis'}:
                    good = set(d) == {field,'exit_code'} and type(d['exit_code']) is int and d['exit_code']==0 and isinstance(value,list) and bool(value) and all(isinstance(v,dict) and set(v)=={'name','status'} and isinstance(v['name'],str) and v['name'] and v['status']=='PASS' for v in value) and len({v['name'] for v in value})==len(value)
                elif gate == 'review':
                    good = set(d)=={field,'decision'} and d['decision']=='APPROVE' and value==[]
                else:
                    good = set(d)=={field} and isinstance(value,list) and bool(value) and all(isinstance(v,str) and v.strip() for v in value)
                if good: results[gate]='PASS'
            except (KeyError, TypeError, ValueError, AttributeError):
                continue
    except (KeyError, TypeError, ValueError, AttributeError):
        pass
    return {'status':'PASS' if all(v=='PASS' for v in results.values()) else 'BLOCKED','gates':results}
