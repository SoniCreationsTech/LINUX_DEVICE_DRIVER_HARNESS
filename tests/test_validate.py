import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from harness.validate import validate
class ValidationTests(unittest.TestCase):
    def test_starter(self): self.assertEqual(validate(), [])
    def test_missing(self):
        with TemporaryDirectory() as tmp:
            self.assertTrue(validate(Path(tmp)))
