import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import app


class EvidenceTests(unittest.TestCase):
    def test_cli_shows_historical_evidence_without_reading_hardware(self):
        output = io.StringIO()
        with (
            patch('sys.argv', ['app.py', '--evidence']),
            patch('app.mouse_ids', side_effect=AssertionError('leería hardware')),
            patch('app.ui', side_effect=AssertionError('abriría la interfaz')),
            redirect_stdout(output),
        ):
            app.main()
        report = output.getvalue()
        self.assertIn('no es una lectura actual', report)
        self.assertIn('Cable USB-C: Sigue encendido', report)
        self.assertIn('Receptor 2,4 GHz: Se apaga incluso con color fijo', report)
        self.assertIn('Bluetooth: Se apaga', report)
        self.assertIn('si no hay lectura, el RGB es desconocido', report)
        self.assertIn('Los perfiles son archivos', report)
        self.assertIn('No sabemos si el RGB continuo', report)
