"""Limited local pattern scan of staged content or reachable history; never print values."""
import argparse
import re
import subprocess
import sys

PATTERNS=[re.compile(rb'-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----'),re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}'),re.compile(rb'github_pat_[A-Za-z0-9_]{30,}'),re.compile(rb'AKIA[A-Z0-9]{16}'),re.compile(rb'sk-(?:proj-)?[A-Za-z0-9_-]{30,}')]
MAX_BLOB=8*1024*1024


def scan(data):return any(p.search(data) for p in PATTERNS)


def git(*args):return subprocess.check_output(['git',*args],stderr=subprocess.DEVNULL,timeout=30)


def objects(history=False):
    if history:
        # Scan unique blobs from reachable history, without revealing file names or contents.
        ids=git('rev-list','--objects','--all').splitlines();seen=set()
        for line in ids:
            sha=line.split(b' ',1)[0].decode('ascii')
            if sha in seen:continue
            seen.add(sha)
            if git('cat-file','-t',sha).strip()==b'blob':yield sha
    else:
        for entry in git('ls-files','--stage','-z').split(b'\0'):
            if not entry:continue
            fields=entry.split(b'\t',1)[0].split()
            if fields[2]!=b'0':raise ValueError('unmerged index')
            if fields[0]==b'160000':raise ValueError('submodule not scanned')
            yield fields[1].decode('ascii')


def check(history=False):
    count=0
    for sha in set(objects(history)):
        if int(git('cat-file','-s',sha))>MAX_BLOB:raise ValueError('blob exceeds scan limit')
        if scan(git('cat-file','blob',sha)):
            count+=1;print('Potential secret in blob:',sha)
    print(f'{count} candidate findings (limited pattern scan; '+('reachable history)' if history else 'index)'))
    return bool(count)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--history',action='store_true');args=p.parse_args()
    try:return int(check(args.history))
    except (OSError,ValueError,subprocess.SubprocessError):print('BLOCKED: scan incomplete',file=sys.stderr);return 2

if __name__=='__main__':raise SystemExit(main())
