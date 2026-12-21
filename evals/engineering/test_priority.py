import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/engineering/prioritize/scripts"))
import set_priority


class PriorityTests(unittest.TestCase):
    def setUp(self):
        self.url = "https://github.com/users/example/projects/1"
        self.field = {"id": "F", "options": [{"name": level, "id": f"id-{level}"} for level in ("P0", "P1", "P2")]}
        self.project = {"url": self.url, "number": 1, "id": "P", "owner": {"login": "example"},
                        "priority": self.field, "closed": False}
        self.items = {
            n: {"project": self.project, "id": f"I{n}", "status": {"name": "Todo"}, "current": None}
            for n in (1, 2)
        }
        self.labels = []
        self.writes = []
        self.reads = 0
        self.change_during_apply = False
        fake = patch.object(set_priority, "gh", self.gh)
        fake.start()
        self.addCleanup(fake.stop)

    def gh(self, *args):
        if args[:2] == ("api", "graphql"):
            number = int(next(a for a in args if a.startswith("number=")).split("=")[1])
            self.reads += 1
            if self.reads == 2 and self.change_during_apply:
                self.items[number]["current"] = {"name": "P1"}
            issue = {"closed": False, "labels": {"nodes": self.labels, "pageInfo": {"hasNextPage": False}},
                     "projectItems": {"nodes": [self.items[number]]}}
            return json.dumps({"data": {"repository": {"issue": issue}}})
        self.writes.append(args)
        if args[:2] == ("project", "field-create"):
            self.assertEqual(args[args.index("--single-select-options") + 1], "P0,P1,P2")
            self.project["priority"] = self.field
        elif args[:2] == ("project", "item-edit"):
            self.assertEqual(args[args.index("--field-id") + 1], "F")
            self.assertEqual(args[args.index("--project-id") + 1], "P")
            item_id = args[args.index("--id") + 1]
            level = args[args.index("--single-select-option-id") + 1].removeprefix("id-")
            self.items[int(item_id[1:])]["current"] = {"name": level}
        else:
            self.fail(f"Unexpected mutation: {args}")

    def execute(self, *choices, apply=True):
        with redirect_stdout(io.StringIO()):
            set_priority.update(self.url, choices, apply)

    def test_preview_has_no_side_effects(self):
        self.project["priority"] = None
        self.execute("1:P2", apply=False)
        self.assertEqual(self.writes, [])

    def test_create_once_and_retry(self):
        self.project["priority"] = None
        self.execute("1:P0", "2:P1")
        self.execute("1:P0", "2:P1")
        self.assertEqual([x[1] for x in self.writes], ["field-create", "item-edit", "item-edit"])
        self.assertEqual(self.items[1]["current"], {"name": "P0"})
        self.assertEqual(self.items[2]["current"], {"name": "P1"})

    def test_batch_checks_all_items_before_writes(self):
        self.items[2]["status"]["name"] = "In Review"
        with self.assertRaises(ValueError):
            self.execute("1:P1", "2:P0")
        self.assertEqual(self.writes, [])

    def test_invalid_choices(self):
        for choices in [("1:P1", "1:P2"), ("1:P4",), ("-1:P0",)]:
            with self.assertRaises(ValueError):
                self.execute(*choices)
        self.assertEqual(self.writes, [])

    def test_incompatible_field_or_human_hold(self):
        self.project["priority"] = {"__typename": "ProjectV2Field"}
        with self.assertRaises(ValueError):
            self.execute("1:P1")
        self.project["priority"] = self.field
        self.labels.append({"name": "needs-human"})
        with self.assertRaises(ValueError):
            self.execute("1:P0")
        self.assertEqual(self.writes, [])

    def test_wrong_project_or_concurrent_edit(self):
        with self.assertRaises(ValueError):
            set_priority.update("other-url", ["1:P2"], True)
        self.reads = 0
        self.change_during_apply = True
        with self.assertRaises(ValueError):
            self.execute("1:P0")
        self.assertEqual(self.writes, [])
