from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from vendor_profile import describe_comparison, read_lighting_profile, MAX_BYTES

class VendorProfileTests(unittest.TestCase):
    def parse(self, raw):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'fixture.prof'
            path.write_bytes(raw)
            result = read_lighting_profile(path)
            self.assertEqual(path.read_bytes(), raw)
            return result
    def test_only_known_fields_from_profile_section(self):
        raw = b'[PROFILE]\r\nLedMode=9\r\nLedMoveOFF=0\r\nLedSleepTime=1\r\nMacro=private\r\n[OTHER]\r\nLedMode=12\r\n'
        self.assertEqual(self.parse(raw), {'LedMode': 9, 'LedMoveOFF': 0, 'LedSleepTime': 1})
    def test_utf16_and_invalid_values(self):
        self.assertEqual(self.parse('[PROFILE]\r\nLedMode=abc\r\nLedMoveOFF=1\r\n'.encode('utf-16')), {'LedMoveOFF': 1})
    def test_duplicate_fields_rejected(self):
        with self.assertRaises(ValueError):
            self.parse(b'[PROFILE]\nLedMode=1\nLedMode=2\n')
    def test_limit(self):
        with self.assertRaises(ValueError):
            self.parse(b' ' * (MAX_BYTES + 1))

    def test_compare_profiles_via_cli_ignores_macros_and_reports_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            before, after = (Path(temp) / name for name in ('before.prof','after.prof'))
            original = b'[PROFILE]\nLedMode=1\nLedMoveOFF=0\nMacro=private-value\n'
            before.write_bytes(original)
            after.write_bytes(b'[PROFILE]\nLedMode=1\nLedMoveOFF=1\nLedSleepTime=2\n')
            run = subprocess.run(
                [sys.executable, '-X', 'utf8', '-B', 'app.py', '--compare-profiles', str(before), str(after)],
                encoding='utf-8', capture_output=True, check=True,
                cwd=Path(__file__).resolve().parent,
            )
            self.assertIn('LedMode: 1 -> 1 (sin cambio)', run.stdout)
            self.assertIn('LedMoveOFF: 0 -> 1 (cambio)', run.stdout)
            self.assertIn('LedSleepTime: no disponible -> 2 (cambio)', run.stdout)
            self.assertNotIn('private-value', run.stdout)
            self.assertEqual(before.read_bytes(), original)

    def test_no_lighting_data(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'fixture.prof'
            path.write_bytes(b'[PROFILE]\nnotlighting=1\n')
            self.assertIn('Ninguno', describe_comparison(path, path))
