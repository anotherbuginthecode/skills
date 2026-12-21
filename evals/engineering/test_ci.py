import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "skills/engineering/new-project/scripts/setup_ci.py"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        self.path = self.root / ".github/workflows/ci.yml"

    def run_setup(self, profile, *args, success=True):
        result = subprocess.run([sys.executable, SCRIPT, profile, *args], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout

    def test_no_fake_suite(self):
        for profile in ("unittest", "npm", "go"):
            self.run_setup(profile, "--write", success=False)
        self.assertFalse(self.path.exists())

    def test_npm_preview_and_idempotent_write(self):
        package = self.root / "package.json"
        package.write_text('{"scripts":{"test":"echo no test specified"}}')
        (self.root / "package-lock.json").write_text("{}")
        self.run_setup("npm", success=False)
        package.write_text('{"scripts":{"test":"node --test"}}')
        (self.root / ".nvmrc").write_text("22")
        preview = self.run_setup("npm")
        self.assertFalse(self.path.exists())
        self.assertIn("node-version-file: .nvmrc", preview)
        self.assertLess(preview.index("npm ci"), preview.index("npm test"))
        self.run_setup("npm", "--write")
        self.assertIn("Already configured", self.run_setup("npm", "--write"))
        self.assertEqual(self.path.read_text(), preview)

    def test_go_and_existing_workflow(self):
        (self.root / "go.mod").write_text("module sample\ngo 1.22\n")
        (self.root / "main_test.go").write_text("package sample\n")
        preview = self.run_setup("go")
        self.assertIn("go test ./...", preview)
        self.assertIn("contents: read", preview)
        self.assertIn("persist-credentials: false", preview)
        self.path.parent.mkdir(parents=True)
        self.path.write_text("custom")
        self.run_setup("go", "--write", success=False)
        self.assertEqual(self.path.read_text(), "custom")

    def test_run_generated_unittest_step(self):
        tests = self.root / "tests"
        tests.mkdir()
        target = tests / "test_demo.py"
        target.touch()
        step = textwrap.dedent(self.run_setup("unittest").split("run: |\n")[1])
        for assertion, succeeds in [("pass", True), ("self.fail()", False), ("self.skipTest('skip')", False), ("", False)]:
            with self.subTest(assertion=assertion):
                code = "import unittest\nclass Test(unittest.TestCase):\n    def test_it(self): " + assertion
                target.write_text(code if assertion else "")
                run = subprocess.run(["bash", "-ec", step], cwd=self.root, capture_output=True, text=True)
                self.assertEqual(run.returncode == 0, succeeds, run.stderr)
