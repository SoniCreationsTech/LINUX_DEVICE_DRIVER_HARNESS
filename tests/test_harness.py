import hashlib
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from harness.build import build
from harness.gates import GATES, verify
from harness.search import search
from tools.scan_secrets import scan


class RetrievalTests(unittest.TestCase):
    def test_citations_and_ranking(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'a.c').write_text('mutex\n' * 12 + 'mutex dma\n')
            (root / 'b.h').write_text('mutex\n')
            (root / '.secret.md').write_text('mutex dma\n')
            (root / 'secret.key').write_text('mutex dma\n')
            hits = search(root, 'mutex dma', 1)
            self.assertEqual((hits[0]['path'], hits[0]['start_line']), ('a.c', 13))
            self.assertEqual(hits[0]['score'], 2)

    def test_symlink_and_large_file(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'huge.c').write_text('mutex' * 110000)
            (root / 'link.c').symlink_to('/etc/passwd')
            self.assertEqual(search(root, 'mutex root'), [])

    def test_bad_limit(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                search(Path(tmp), 'mutex', 0)


class GateTests(unittest.TestCase):
    def test_missing_gates_block(self):
        with TemporaryDirectory() as tmp:
            result = verify({'target_commit': 'a' * 40, 'candidate_commit': 'b' * 40}, Path(tmp))
            self.assertEqual(result['status'], 'BLOCKED')
            self.assertEqual(result['gates']['build'], 'NOT_RUN')

    def test_evidence_integrity_and_commit_binding(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'evidence.txt').write_text('test evidence')
            item = {'status': 'PASS', 'evidence': 'evidence.txt',
                    'sha256': hashlib.sha256(b'test evidence').hexdigest(),
                    'target_commit': 'a' * 40, 'candidate_commit': 'b' * 40}
            manifest = {'target_commit': 'a' * 40, 'candidate_commit': 'b' * 40,
                        'gates': {gate: dict(item) for gate in GATES}}
            self.assertEqual(verify(manifest, root)['status'], 'BLOCKED')
            manifest['gates']['review']['candidate_commit'] = 'c' * 40
            self.assertEqual(verify(manifest, root)['gates']['review'], 'BLOCKED')
            (root / 'evidence.txt').write_text('modified')
            self.assertEqual(verify(manifest, root)['gates']['build'], 'BLOCKED')

    def test_path_escape(self):
        with TemporaryDirectory() as tmp:
            item = {'status': 'PASS', 'evidence': '../escape'}
            manifest = {'target_commit': 'a' * 40, 'candidate_commit': 'b' * 40,
                        'gates': {'build': item}}
            self.assertEqual(verify(manifest, Path(tmp))['gates']['build'], 'BLOCKED')

    def test_invalid_commit(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                verify({'target_commit': 'main'}, Path(tmp))


class BuildTests(unittest.TestCase):
    def test_bad_headers(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp); r=build(root/'missing',root/'out')
            self.assertEqual(r['status'],'BLOCKED')
            self.assertTrue((root/'out'/r['run_id']/'build.json').is_file())

    def test_failure_preserves_history(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);out=root/'out';old=out/'previous';old.mkdir(parents=True)
            (old/'kf_echo.ko').write_bytes(b'old')
            r=build(root/'missing',out)
            self.assertEqual(r['status'],'BLOCKED')
            self.assertFalse((out/r['run_id']/'kf_echo.ko').exists())
            self.assertEqual((old/'kf_echo.ko').read_bytes(),b'old')

    def test_timeout_validation(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError): build(Path(tmp),Path(tmp)/'out',0)

class ScanTests(unittest.TestCase):
    def test_credential_pattern(self):
        self.assertTrue(scan(b'ghp_' + b'A' * 36))
        self.assertFalse(scan(b'Use environment variables for credentials.'))
