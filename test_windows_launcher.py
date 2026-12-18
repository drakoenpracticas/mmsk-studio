import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.name == "nt", "Requiere Windows")
class WindowsLauncherTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.work = Path(self.temp.name)
        self.project = self.work / "ruta con espacios"
        self.project.mkdir()
        self.launcher = self.project / "Abrir-MM-SK-Studio.cmd"
        shutil.copyfile(Path(__file__).with_name(self.launcher.name), self.launcher)

    def launch(self, *args):
        return subprocess.run(
            [os.environ["COMSPEC"], "/d", "/c", "call", str(self.launcher), *args],
            cwd=self.work, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, timeout=30
        )

    def test_check_detects_unextracted_project(self):
        result = self.launch("--check")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Falta app.py", result.stdout)

    def test_uses_local_app_without_opening_it_in_check_mode(self):
        (self.project / "app.py").write_text("print('LOCAL_APP_TEST')", encoding="ascii")
        check = self.launch("--check")
        self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
        self.assertNotIn("LOCAL_APP_TEST", check.stdout)
        run = self.launch()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("LOCAL_APP_TEST", run.stdout)
