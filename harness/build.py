"""Compile the bundled example only; never load a module or run a shell."""
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def build(headers: Path, output: Path, timeout: int = 180) -> dict:
    headers = headers.resolve(strict=True)
    if not (headers / 'Makefile').is_file():
        raise ValueError('Expected a trusted, prepared kernel build directory')
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='kf-build-') as tmp:
        module = Path(tmp)
        for name in ('Makefile', 'kf_echo.c'):
            shutil.copyfile(ROOT / 'examples/char_device' / name, module / name)
        cmd = ['make', '-C', str(headers), f'M={module}', 'W=1', 'modules']
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            log = result.stdout + result.stderr
            code = result.returncode
        except subprocess.TimeoutExpired as exc:
            log = ''.join(part.decode(errors='replace') if isinstance(part, bytes) else (part or '')
                          for part in (exc.stdout, exc.stderr))
            code = 124
        (output / 'build.log').write_text(log, encoding='utf-8')
        artifact = module / 'kf_echo.ko'
        # Never leave a stale binary from an earlier successful invocation.
        (output / 'kf_echo.ko').unlink(missing_ok=True)
        ok = code == 0 and artifact.is_file()
        if ok:
            shutil.copyfile(artifact, output / artifact.name)
        evidence = {'status': 'PASS' if ok else 'FAIL', 'exit_code': code,
                    'headers': str(headers), 'command': cmd,
                    'runtime': 'NOT_RUN', 'hardware': 'NOT_RUN'}
        (output / 'build.json').write_text(json.dumps(evidence, indent=2) + '\n')
        return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--headers', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=ROOT / 'artifacts' / 'echo')
    args = parser.parse_args()
    report = build(args.headers, args.output)
    print(json.dumps(report, indent=2))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
