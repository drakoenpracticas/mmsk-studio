from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, Mock
from app import compare_saved_inventory, parse_ids, difference, mouse_ids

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

class SavedInventoryDialogTests(unittest.TestCase):
    def test_selects_two_files_and_shows_sanitized_difference(self):
        with TemporaryDirectory() as td:
            before, after = Path(td, 'before.txt'), Path(td, 'after.txt')
            before.write_text('1234:00AA')
            after.write_text('1234:00BB', encoding='utf-16')
            with (patch('app.filedialog.askopenfilename', side_effect=[str(before), str(after)]),
                  patch('app.tk.Toplevel'), patch('app.tk.Text') as widget,
                  patch('app.ttk.Frame'), patch('app.ttk.Scrollbar'), patch('app.ttk.Button'),
                  patch('app.mouse_ids') as detect):
                compare_saved_inventory(object())
            result = widget.return_value.insert.call_args.args[1]
            self.assertIn('Añadidos: 1234:00BB', result)
            self.assertIn('Retirados: 1234:00AA', result)
            detect.assert_not_called()

    def test_cancel_does_not_read_files(self):
        with (patch('app.filedialog.askopenfilename', side_effect=['before.txt', '']),
              patch('app.compare_snapshots') as compare):
            compare_saved_inventory(object())
        compare.assert_not_called()

    def test_invalid_capture_never_echoes_raw_data(self):
        with TemporaryDirectory() as td:
            bad = Path(td, 'raw.txt')
            bad.write_text('fictitious private identifier')
            with (patch('app.filedialog.askopenfilename', return_value=str(bad)),
                  patch('app.messagebox.showerror') as error, patch('app.tk.Toplevel') as window):
                compare_saved_inventory(object())
            message = error.call_args.args[1]
            self.assertIn('--probe', message)
            self.assertNotIn('private identifier', message)
            window.assert_not_called()


if __name__ == '__main__':
    unittest.main()
