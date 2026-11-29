"""Basic tracked/staged content checks. Findings print paths, never secret values."""
import re
import subprocess

PATTERNS = [re.compile(rb'-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----'),
            re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}'),
            re.compile(rb'github_pat_[A-Za-z0-9_]{30,}'),
            re.compile(rb'AKIA[A-Z0-9]{16}'),
            re.compile(rb'sk-(?:proj-)?[A-Za-z0-9_-]{30,}')]


def scan(data: bytes) -> bool:
    return any(pattern.search(data) for pattern in PATTERNS)


def main():
    files = subprocess.check_output(['git', 'ls-files', '-z']).split(b'\0')
    findings = []
    for raw in filter(None, files):
        name = raw.decode('utf-8', errors='surrogateescape')
        data = subprocess.check_output(['git', 'show', ':' + name])
        if scan(data):
            findings.append(name)
    for name in findings:
        print('Potential secret in:', repr(name))
    print(f'{len(findings)} candidate findings (limited pattern scan)')
    return bool(findings)


if __name__ == '__main__':
    raise SystemExit(main())
