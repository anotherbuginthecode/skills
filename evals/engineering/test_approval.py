import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/engineering/next-issue/scripts"))
from plan_status import status


class ApprovalTest(unittest.TestCase):
    def setUp(self):
        self.nodes = []
        self.issue = {"lastEditedAt":None, "comments":{"nodes":self.nodes, "pageInfo":{"hasPreviousPage":False}}}
        self.repo = {"owner":{"login":"alice", "__typename":"User"}, "issue":self.issue}
        self.data = {"repository":self.repo, "viewer":{"login":"worker"}}

    def comment(self, body, login="worker"):
        self.nodes.append({"body":body, "author":{"login":login}, "createdAt":str(len(self.nodes)+1),
                           "lastEditedAt":None})

    def test_fresh_plan_then_approval(self):
        self.assertEqual(status(self.data), "PLAN")
        self.comment("Plan\nAwaiting plan approval")
        self.comment("Approved", "other")
        self.comment("Approved if CI passes", "alice")
        self.assertEqual(status(self.data), "WAIT")
        self.comment("Approved", "alice")
        self.assertEqual(status(self.data), "RESUME")
        self.comment("Revised plan\nAwaiting plan approval")
        self.assertEqual(status(self.data), "WAIT")

    def test_stale_or_edited_approval(self):
        self.comment("Awaiting plan approval")
        self.comment("Approved", "alice")
        self.nodes[-1]["lastEditedAt"] = "3"
        self.assertEqual(status(self.data), "WAIT")
        self.nodes[-1]["lastEditedAt"] = None
        self.nodes[0]["lastEditedAt"] = "4"
        self.assertEqual(status(self.data), "WAIT")
        self.issue["lastEditedAt"] = "5"
        self.assertEqual(status(self.data), "PLAN")

    def test_other_holds(self):
        self.comment("Awaiting plan approval")
        for marker in ["Ready to merge", "Human action required"]:
            self.comment(marker)
            self.comment("Approved", "alice")
            self.assertEqual(status(self.data), "HOLD")

    def test_organization(self):
        self.repo["owner"]["__typename"] = "Organization"
        self.comment("Awaiting plan approval")
        self.comment("Approved", "bob")
        self.assertEqual(status(self.data), "HOLD")
        self.assertEqual(status(self.data, "bob"), "RESUME")

    def test_incomplete_history(self):
        self.issue["comments"]["pageInfo"]["hasPreviousPage"] = True
        self.assertEqual(status(self.data), "HOLD")
