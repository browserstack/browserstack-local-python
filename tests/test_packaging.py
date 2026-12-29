import subprocess
import sys
import unittest
from pathlib import Path


class TestPackageMetadata(unittest.TestCase):
  def test_license(self):
    root = Path(__file__).resolve().parents[1]
    license_name = subprocess.check_output(
      [sys.executable, 'setup.py', '--license'], cwd=root, text=True
    )
    self.assertEqual(license_name.strip(), 'MIT')
