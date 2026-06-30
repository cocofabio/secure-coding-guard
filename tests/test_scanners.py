import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class ScannerTests(unittest.TestCase):
    def test_pre_write_scan_blocks_fixture(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "hooks" / "pre-write-scan.py"), str(ROOT / "tests" / "fixtures" / "vulnerable.py"), "--json"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 2)
        findings = json.loads(result.stdout)
        self.assertTrue(any(f["rule_id"] == "auth.password_md5_sha1" for f in findings))
        self.assertTrue(any(f["rule_id"] == "injection.shell_variable" for f in findings))

    def test_pre_write_scan_allows_safe_fixture(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "hooks" / "pre-write-scan.py"), str(ROOT / "tests" / "fixtures" / "safe.py"), "--json"],
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout), [])

    def test_install_command_parser(self):
        module = load_module(ROOT / "hooks" / "pre-install-depcheck.py", "pre_install_depcheck")
        packages = module.extract_packages("npm install react axios && pip install requests==2.32.0")
        self.assertIn(("npm", "react"), packages)
        self.assertIn(("npm", "axios"), packages)
        self.assertIn(("pypi", "requests"), packages)

    def test_depcheck_local_typo_warning(self):
        module = load_module(ROOT / "scripts" / "depcheck" / "depcheck.py", "depcheck")
        findings = module.check_package("pypi", "reqests", offline=True, timeout=1)
        self.assertTrue(any(f.rule_id == "dep.close_to_popular" for f in findings))


if __name__ == "__main__":
    unittest.main()
