import subprocess
import unittest

class SyncScriptTests(unittest.TestCase):
    def test_shell_syntax(self):
        subprocess.run(['bash','-n','scripts/sync_snapshot.sh'],check=True)
    def test_missing_arguments(self):
        result=subprocess.run(['bash','scripts/sync_snapshot.sh'],capture_output=True)
        self.assertEqual(result.returncode,2)
