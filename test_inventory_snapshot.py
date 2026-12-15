import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from inventory_snapshot import MAX_BYTES, NO_DEVICES, read_snapshot

APP = Path(__file__).with_name('app.py')


class InventorySnapshotTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_compare_cli_without_device(self):
        a = self.root / 'before.txt'
        b = self.root / 'after.txt'
        a.write_text('1000:0001\n1000:0002\n', encoding='utf-16')
        b.write_text('1000:0002\n100a:0003\n100a:0003\n', encoding='utf-8-sig')
        p = subprocess.run([sys.executable, str(APP), '--compare-inventory', str(a), str(b)],
                           capture_output=True, encoding='utf-8', check=True,
                           env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        self.assertIn('Añadidos: 100A:0003', p.stdout)
        self.assertIn('Retirados: 1000:0001', p.stdout)
        self.assertIn('Sin cambio: 1000:0002', p.stdout)
        self.assertEqual(read_snapshot(a), {'1000:0001', '1000:0002'})

    def test_explicit_empty_is_valid_but_missing_data_is_not(self):
        p = self.root / 'snapshot.txt'
        p.write_text(NO_DEVICES, encoding='utf-8')
        self.assertEqual(read_snapshot(p), set())
        p.write_text('', encoding='utf-8')
        with self.assertRaises(ValueError):
            read_snapshot(p)

    def test_raw_dump_and_oversize_are_rejected(self):
        p = self.root / 'snapshot.txt'
        for data in (b'USB\\VID_1000&PID_0001\\PRIVATE-SERIAL', b'0' * (MAX_BYTES + 1)):
            p.write_bytes(data)
            with self.assertRaises(ValueError):
                read_snapshot(p)
