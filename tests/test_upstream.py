# SPDX-License-Identifier: Apache-2.0
import importlib.util
from pathlib import Path
import subprocess
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("prepare", ROOT / ".github/upstream/prepare.py")
prepare = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(prepare)
SOURCE = '  version = "20260901";\n    hash = "sha256-' + 'A' * 43 + '=";\n'
NEW = SOURCE.replace("20260901", "20270101").replace("AA", "BB")


class ReleaseTests(unittest.TestCase):
    def test_exact_edit(self):
        self.assertEqual(prepare.validate(SOURCE, NEW), "20270101")
        for bad in [NEW + "# extra", NEW.replace("20270101", "20260230"),
                    NEW.replace("20270101", "20260101"), SOURCE.replace("2026", "2027")]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                prepare.validate(SOURCE, bad)

    def test_no_release_skips_build(self):
        file = Mock()
        file.read_text.return_value = SOURCE
        with patch.object(prepare, "Path", return_value=file), patch.object(subprocess, "run") as run:
            prepare.prepare()
            self.assertEqual(run.call_count, 1)
            file.write_text.assert_not_called()

    def test_blocked_candidate_restores_pin(self):
        file = Mock()
        file.read_text.side_effect = (SOURCE, NEW)
        failure = subprocess.CalledProcessError(1, "nix flake check")
        with patch.object(prepare, "Path", return_value=file), patch.object(
            subprocess, "run", side_effect=[None, failure]
        ), self.assertRaises(subprocess.CalledProcessError):
            prepare.prepare()
        file.write_text.assert_called_once_with(SOURCE)


if __name__ == "__main__":
    unittest.main()
