import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from database import ROOT
from storage import Store


@unittest.skipUnless(sys.platform == "linux", "Linux storage only")
class LinuxStorage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.path = self.home / "personal.sqlite"
        self.keys = self.home / "private"
        self.key = self.keys / "personal.key"
        self.store = Store(self.path, key_dir=self.keys)

    def test_key_and_authentication(self):
        self.assertEqual(stat.S_IMODE(self.key.stat().st_mode), 0o600)
        a = self.store.protect(b"test")
        b = self.store.protect(b"test")
        self.assertNotEqual(a, b)
        with self.assertRaises(ValueError):
            self.store.unlock(a[:-1] + bytes([a[-1] ^ 1]))
        self.key.chmod(0o644)
        with self.assertRaisesRegex(ValueError, "private key"):
            Store(self.path, key_dir=self.keys)

    def test_missing_and_wrong_key_preserve_data(self):
        original = self.path.read_bytes()
        self.key.rename(self.home / "saved.key")
        with self.assertRaisesRegex(ValueError, "Missing key"):
            Store(self.path, key_dir=self.keys)
        self.assertFalse(self.key.exists())
        self.key.write_bytes(os.urandom(32))
        self.key.chmod(0o600)
        with self.assertRaisesRegex(ValueError, "Incorrect"):
            Store(self.path, key_dir=self.keys)
        self.assertEqual(self.path.read_bytes(), original)

    def test_foreign_file_rejected(self):
        self.path.write_bytes(b"not a Linux ledger")
        with self.assertRaisesRegex(ValueError, "Windows"):
            Store(self.path, key_dir=self.keys)
        self.assertEqual(self.path.read_bytes(), b"not a Linux ledger")

    def test_server_paths_and_restart(self):
        with patch.dict(os.environ, HOME=str(self.home)):
            for attempt in range(2):
                result = subprocess.run([sys.executable, "-B", ROOT / "server.py", "--demo",
                                         "--migrate-only"], capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                if attempt == 0:
                    self.assertIn("demo.sqlite (CNY, EUR, USD)", result.stdout)
                    store = Store(self.home / ".local/share/asset-tracker/demo.sqlite",
                                  True, key_dir=self.home / ".config/asset-tracker")
                    store.write("currency","EUR",store.version,code="JPY",decimals=0)
                else:
                    self.assertIn("demo.sqlite (CNY, EUR, JPY, USD)", result.stdout)
        self.assertTrue((self.home / ".config/asset-tracker/demo.key").is_file())
        self.assertTrue((self.home / ".local/share/asset-tracker/demo.sqlite").is_file())
