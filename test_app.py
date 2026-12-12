import unittest
from unittest.mock import patch, Mock
from app import parse_ids, difference, mouse_ids

class DiagnosticsTests(unittest.TestCase):
    def test_pnp_output_returns_only_sanitized_ids(self):
        raw = 'Id: HID\\VID_248a&PID_fa02&MI_00\\private-id\nID: USB\\VID_248A&PID_FA02'
        self.assertEqual(parse_ids(raw), {'248A:FA02'})
    def test_no_ids(self):
        self.assertEqual(parse_ids('No matching devices'), set())
    def test_compare(self):
        self.assertEqual(difference({'248A:FA02'}, {'ABCD:0011'}), (['ABCD:0011'], ['248A:FA02']))
    @patch('app.subprocess.run')
    def test_uses_read_only_pnputil(self, run):
        run.return_value = Mock(returncode=0, stdout=b'HID\\VID_248A&PID_FA02')
        self.assertEqual(mouse_ids(), {'248A:FA02'})
        self.assertEqual(run.call_args.args[0],
                         ['pnputil.exe', '/enum-devices', '/connected', '/class', 'Mouse'])
    @patch('app.subprocess.run')
    def test_query_errors_propagate(self, run):
        run.return_value = Mock(returncode=5)
        with self.assertRaises(RuntimeError):
            mouse_ids()

if __name__ == '__main__':
    unittest.main()
