import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SKILLS = ROOT / "skills/engineering"
BUNDLE = ROOT / "plugins/anotherbuginthecode/skills"


class SetupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.env = dict(os.environ, GH_FIXTURE=tmp.name, PATH=f"{HERE / 'fixtures'}:{os.environ['PATH']}")
        self.config = json.loads((SKILLS / "new-project/SKILL.md").read_text().split("```json")[1].split("```")[0])
        self.config["repo_name"] = "demo"

    def run_script(self, path, *args, success=True):
        (self.cwd / "config.json").write_text(json.dumps(self.config))
        run = subprocess.run([path, *args], cwd=self.cwd, env=self.env, text=True, capture_output=True)
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return run.stdout

    def scaffold(self, root=SKILLS, success=True):
        return self.run_script(root / "new-project/scripts/scaffold_files.sh",
                               "--config", "config.json", success=success)

    def calls(self, group, method):
        log = self.cwd / "calls.jsonl"
        events = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
        return [event for event in events if event[:2] == [group, method]]

    def test_bundle_matches_sources(self):
        for manifest in SKILLS.glob("*/SKILL.md"):
            skill = manifest.parent
            def files(folder):
                return {p.relative_to(folder): (p.read_bytes(), os.access(p, os.X_OK))
                        for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
            self.assertEqual(files(skill), files(BUNDLE / skill.name), skill.name)

    def test_plugin_license_and_notices(self):
        plugin = BUNDLE.parent
        manifest = json.loads((plugin / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["license"], "MIT")
        for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
            self.assertEqual((plugin / name).read_bytes(), (ROOT / name).read_bytes())

    def test_delivery_entrypoint_and_references(self):
        for root in (SKILLS, BUNDLE):
            self.assertFalse((root / "task-to-pr/SKILL.md").exists())
            entry = root / "next-issue"
            skill = (entry / "SKILL.md").read_text()
            self.assertIn("disable-model-invocation: true", skill)
            self.assertNotIn("task-to-pr", skill)
            refs = re.findall(r"\]\((references/[^)]+)\)", skill)
            self.assertCountEqual(refs, ["references/delivery.md", "references/merge.md",
                                         "references/supervised.md"])
            for ref in refs:
                self.assertTrue((entry / ref).is_file(), ref)
            self.assertTrue((entry / "scripts/plan_status.py").is_file())

    def test_evaluation_targets_exist(self):
        cases = json.loads((HERE / "scenarios.json").read_text())
        self.assertEqual(len(cases), len({c["id"] for c in cases}))
        for case in cases:
            if case["skill"] != "routing":
                self.assertTrue((SKILLS / case["skill"] / "SKILL.md").is_file(), case["id"])

    def test_on_demand_references_are_installed(self):
        for manifest in SKILLS.glob("*/SKILL.md"):
            for ref in re.findall(r"\]\((references/[^)]+)\)", manifest.read_text()):
                self.assertTrue((BUNDLE / manifest.parent.name / ref).is_file(), ref)
        self.assertIn("disable-model-invocation: true", (BUNDLE / "release/SKILL.md").read_text())
        self.assertTrue((BUNDLE / "next-issue/scripts/check_done.py").is_file())

    def test_default_setup_in_bundle(self):
        self.scaffold(BUNDLE)
        setup = (self.cwd / "SETUP.md").read_text()
        manifest = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        plugin = manifest["plugins"][0]["name"]
        self.assertEqual(setup.count("/plugin install"), 1)
        self.assertIn(f"/plugin install {plugin}@{manifest['name']}", setup)
        policy = (self.cwd / "AGENTS.md").read_text()
        self.assertEqual((self.cwd / "CLAUDE.md").read_text().strip(), "@AGENTS.md")
        self.assertIn(f"/{plugin}:review", policy)
        self.assertIn(f"/{plugin}:verify", setup)
        self.assertIn(f"/{plugin}:investigate", setup)
        for rendered in (setup, policy):
            self.assertIn(f"/{plugin}:next-issue", rendered)
            self.assertNotIn("task-to-pr", rendered)
        self.assertIn("area:payments", policy)
        self.assertNotIn("{{", policy)

    def test_custom_plugin_without_delivery(self):
        source = {"type":"marketplace", "marketplace":"acme/catalog", "plugin":"tools", "marketplace_name":"company"}
        self.config["workflow_skills"] = {"review":{"name":"check", "source":source}, "task_to_pr":{"enabled":False}}
        self.scaffold()
        self.assertIn("tools@company", (self.cwd / "SETUP.md").read_text())
        policy = (self.cwd / "AGENTS.md").read_text()
        self.assertIn("/tools:check", policy)
        self.assertIn("Board delivery: disabled", policy)
        self.assertIn("Board delivery is disabled", (self.cwd / "SETUP.md").read_text())

    def test_legacy_delivery_migration(self):
        for source, expected in [
            ({"type":"global"}, "/next-issue"),
            ({"type":"marketplace", "marketplace":"anotherbuginthecode/skills"}, "/anotherbuginthecode:next-issue")
        ]:
            with self.subTest(source=source):
                self.config["workflow_skills"] = {
                    "review": {"name":"review", "source":source},
                    "task_to_pr": {"enabled":True, "name":"task-to-pr", "source":source},
                }
                self.scaffold()
                for path in ["AGENTS.md", "SETUP.md"]:
                    text = (self.cwd / path).read_text()
                    self.assertIn(expected, text)
                    self.assertNotIn("task-to-pr", text)

    def test_conflicting_or_custom_legacy_roles_fail_before_writes(self):
        roles = json.loads((SKILLS / "new-project/references/default-skills.json").read_text())
        self.config["workflow_skills"] = roles
        roles["task_to_pr"] = {"enabled":True, "name":"custom", "source":{"type":"local"}}
        self.scaffold(success=False)
        del roles["next_issue"]
        self.scaffold(success=False)
        self.assertFalse((self.cwd / "SETUP.md").exists())

    def test_global_upgrade_removes_only_managed_symlink(self):
        target = self.cwd / ".agents/skills"
        target.mkdir(parents=True)
        stale = target / "task-to-pr"
        stale.symlink_to(SKILLS / stale.name)
        other = target / "unrelated"
        other.symlink_to(self.cwd / "elsewhere")
        self.env["HOME"] = str(self.cwd)
        self.run_script(sys.executable, ROOT / "scripts/install_global.py")
        self.assertFalse(stale.is_symlink())
        self.assertTrue(other.is_symlink())
        self.assertEqual((target / "next-issue").resolve(), SKILLS / "next-issue")

    def test_global_symlink(self):
        (self.cwd / "new-project").symlink_to(SKILLS / "new-project")
        self.config["workflow_skills"] = {"review":{"name":"check", "source":{"type":"global"}}}
        self.scaffold(self.cwd)
        self.assertIn("/check", (self.cwd / "AGENTS.md").read_text())
        self.assertNotIn("/plugin", (self.cwd / "SETUP.md").read_text())
        self.assertIn("Board delivery is disabled", (self.cwd / "SETUP.md").read_text())

    def test_previous_config_with_repo_only(self):
        roles = json.loads((SKILLS / "new-project/references/default-skills.json").read_text())
        for role in roles.values():
            del role["source"]["marketplace_name"], role["source"]["plugin"]
        self.config["workflow_skills"] = roles
        self.scaffold()
        setup = (self.cwd / "SETUP.md").read_text()
        self.assertEqual(setup.count("/plugin install anotherbuginthecode@anotherbuginthecode"), 1)

    def test_custom_source_fails_before_creation(self):
        source = {"type":"marketplace", "marketplace":"acme/tools"}
        self.config["workflow_skills"] = {"review":{"name":"check", "source":source}}
        self.run_script(SKILLS / "new-project/scripts/bootstrap.sh", "--config", "config.json", success=False)
        self.assertFalse(self.calls("repo", "create"))

    def test_duplicate_area_never_writes(self):
        self.config["labels"] *= 2
        self.run_script(SKILLS / "project-board/scripts/create_labels.sh", "--config", "config.json", success=False)
        self.assertFalse(self.calls("label", "create"))

    def test_preview_includes_required_labels_without_writes(self):
        self.config["labels"] = []
        output = self.run_script(SKILLS / "project-board/scripts/create_labels.sh", "--config", "config.json", "--preview")
        self.assertEqual(len(json.loads(output)), 5)
        self.assertFalse(self.calls("label", "create"))

    def test_invalid_config_before_creation(self):
        self.config["labels"][0]["color"] = "red"
        self.run_script(SKILLS / "new-project/scripts/bootstrap.sh", "--config", "config.json", success=False)
        self.assertFalse(self.calls("repo", "create"))
        self.assertFalse(self.calls("label", "create"))

    def test_bootstrap_then_board_rerun(self):
        self.run_script(SKILLS / "new-project/scripts/bootstrap.sh", "--config", "config.json")
        self.assertTrue((self.cwd / "demo/AGENTS.md").exists())
        self.assertIn("--private", self.calls("repo", "create")[0])
        labels = {call[2] for call in self.calls("label", "create")}
        self.assertEqual(labels, {"area:docs", "area:security", "area:payments",
                                  "autonomy:auto", "autonomy:supervised", "needs-human"})
        output = self.run_script(SKILLS / "project-board/scripts/create_project_board.sh")
        self.assertIn("Reusing", output)
        self.assertEqual(len(self.calls("project", "create")), 1)
        self.assertEqual(len(self.calls("project", "link")), 1)

    def test_ambiguous_board(self):
        (self.cwd / "linked.json").write_text(json.dumps([{"url":url,"closed":False} for url in ["A", "B"]]))
        script = SKILLS / "project-board/scripts/create_project_board.sh"
        self.run_script(script, success=False)
        self.run_script(script, "C", success=False)
        self.assertIn("Reusing B", self.run_script(script, "B"))
        self.assertFalse(self.calls("project", "create"))
