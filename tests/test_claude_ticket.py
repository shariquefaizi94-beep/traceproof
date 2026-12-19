import json
import unittest
from pathlib import Path
from unittest.mock import Mock

from examples.claude_ticket.live import POLICY, run_ticket
from traceproof.core import verify


def proposal():
    return {"stop_reason": "tool_use", "usage": {"input_tokens": 80, "output_tokens": 25},
            "content": [{"type": "tool_use", "name": "update_ticket", "id": "mock-call",
                         "input": {"ticket": "INC-42", "status": "resolved"}}]}


class TicketDemoTests(unittest.TestCase):
    def test_published_fixtures_differ_only_by_approval_and_numbering(self):
        folder = Path(POLICY).parent
        approved = (folder / "approved.jsonl").read_text()
        missing = (folder / "missing-approval.jsonl").read_text()
        records = [json.loads(line) for line in approved.splitlines()]
        records = [record for record in records if record["event"] != "approval"]
        for seq, record in enumerate(records, 1):
            record["seq"] = seq
        self.assertEqual(records, [json.loads(line) for line in missing.splitlines()])
        self.assertEqual(verify(POLICY.read_text(), approved)["status"], "PASS")
        findings = verify(POLICY.read_text(), missing)["findings"]
        self.assertEqual([(f["code"], f["line"]) for f in findings], [("WRITE_UNAPPROVED", 2)])

    def test_live_driver_with_mocked_response(self):
        for answer, expected, calls in [("APPROVE", "resolved", 1), ("", "open", 0)]:
            with self.subTest(answer=answer):
                ticket, trace = run_ticket(proposal(), lambda prompt: answer)
                report = verify(POLICY.read_text(), trace)
                self.assertEqual((ticket["status"], report["status"], report["tool_calls"]),
                                 (expected, "PASS", calls))
                self.assertEqual(report["tokens"], 105)

    def test_model_cannot_supply_reviewer_or_change_ticket(self):
        for field, value in [("reviewer", "local-reviewer"), ("ticket", "INC-43")]:
            response = proposal()
            response["content"][0]["input"][field] = value
            confirm = Mock()
            with self.assertRaises(ValueError):
                run_ticket(response, confirm)
            confirm.assert_not_called()
