import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/engineering/next-issue/scripts"))
from check_done import completion_gap


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.pr = {
            "id": "p1", "headRefOid": "reviewed", "baseRefName": "main", "merged": True,
            "mergeCommit": {"oid": "merged", "parents": {"nodes": [{"oid": "base"}]}},
            "closingIssuesReferences": {"nodes": [{"id": "i1"}]},
        }
        self.issue = {
            "id": "i1", "closed": True, "stateReason": "COMPLETED",
            "timelineItems": {"nodes": [{"closer": {"id": "p1"}}]},
        }
        self.repo = {"defaultBranchRef": {"name": "main"}, "pullRequest": self.pr, "issue": self.issue}

    def gap(self):
        return completion_gap(self.repo, "base", "reviewed")

    def test_pr_or_its_merge_commit_closed_issue(self):
        self.assertIsNone(self.gap())
        self.issue["timelineItems"]["nodes"] = [{"closer": {"oid": "merged"}}]
        self.assertIsNone(self.gap())

    def test_wrong_closer_even_when_linked(self):
        for closer in ({"id": "p2"}, {"oid": "unrelated"}):
            self.issue["timelineItems"]["nodes"] = [{"closer": closer}]
            self.assertIsNotNone(self.gap())

    def test_manual_closure_requires_matching_link(self):
        self.issue["timelineItems"]["nodes"] = [{"closer": None}]
        self.assertIsNone(self.gap())
        self.pr["closingIssuesReferences"]["nodes"] = [{"id": "i2"}]
        self.assertIsNotNone(self.gap())

    def test_unmerged_and_unreviewed_revisions(self):
        for field, value in (("merged", False), ("baseRefName", "staging"), ("headRefOid", "changed")):
            with self.subTest(field=field):
                original = self.pr[field]
                self.pr[field] = value
                self.assertIsNotNone(self.gap())
                self.pr[field] = original
        self.pr["mergeCommit"]["parents"]["nodes"][0]["oid"] = "new-base"
        self.assertIsNotNone(self.gap())

    def test_closed_is_not_always_complete(self):
        for reason in ("DUPLICATE", "NOT_PLANNED", "REOPENED", None):
            self.issue["stateReason"] = reason
            self.assertIsNotNone(self.gap())

    def test_pending_closure_and_missing_data(self):
        self.issue["closed"] = False
        self.assertIsNotNone(self.gap())
        self.repo["issue"] = None
        self.assertIsNotNone(self.gap())
