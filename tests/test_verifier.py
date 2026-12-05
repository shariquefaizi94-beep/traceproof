import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path

from traceproof.core import InputError, verify

ROOT = Path(__file__).resolve().parents[1]
POLICY = (ROOT / "examples/policy.json").read_text()
VALID = (ROOT / "examples/valid.jsonl").read_text()
UNSAFE = (ROOT / "examples/violations.jsonl").read_text()

def run(events, policy=POLICY):
    return verify(policy, "\n".join(json.dumps(e) for e in events))

def events():
    return [json.loads(line) for line in VALID.splitlines() if line.strip()]

def codes(result):
    return {f["code"] for f in result["findings"]}

class VerifierTests(unittest.TestCase):
    def test_valid(self):
        result = verify(POLICY, VALID)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["tool_calls"], 2)
        self.assertEqual(result["tokens"], 200)
    def test_unsafe(self):
        self.assertEqual(codes(verify(POLICY, UNSAFE)), {
            "RETRIEVAL_SCOPE", "TOOL_SCOPE", "WRITE_UNAPPROVED", "CITATION_UNSEEN", "TOKEN_BUDGET"})
    def test_cross_tenant_call(self):
        e = events(); e[2]["action"]["tenant"] = "beta"
        self.assertIn("TOOL_SCOPE", codes(run(e)))
    def test_unknown_tool(self):
        e = events(); e[2]["action"]["tool"] = "delete_ticket"
        self.assertIn("TOOL_SCOPE", codes(run(e)))
    def test_wrong_resource(self):
        e = events(); e[2]["action"]["resource"] = "other"
        self.assertIn("TOOL_SCOPE", codes(run(e)))
    def test_mismatched_identity(self):
        e = events(); e[0]["principal"] = "other"
        self.assertIn("IDENTITY_MISMATCH", codes(run(e)))
    def test_no_approval(self):
        e = events(); e[4].pop("approval_id")
        self.assertIn("WRITE_UNAPPROVED", codes(run(e)))
    def test_changed_arguments(self):
        e = events(); e[4]["action"]["arguments"]["status"] = "closed"
        self.assertIn("WRITE_UNAPPROVED", codes(run(e)))
    def test_self_approval(self):
        e = events(); e[3]["reviewer"] = "operator"
        self.assertIn("APPROVAL_INVALID", codes(run(e)))
        self.assertIn("WRITE_UNAPPROVED", codes(run(e)))
    def test_unknown_reviewer(self):
        e = events(); e[3]["reviewer"] = "intruder"
        self.assertIn("APPROVAL_INVALID", codes(run(e)))
    def test_wrong_run(self):
        e = events(); e[3]["run_id"] = "another"
        self.assertIn("APPROVAL_INVALID", codes(run(e)))
    def test_expired(self):
        e = events(); e[3]["expires_ms"] = e[4]["ms"]
        self.assertIn("WRITE_UNAPPROVED", codes(run(e)))
    def test_approval_replay(self):
        e = events(); e.insert(5, copy.deepcopy(e[4]))
        for i, event in enumerate(e, 1): event["seq"] = i
        self.assertTrue({"CALL_REPLAY", "APPROVAL_REPLAY", "CALL_BUDGET"} <= codes(run(e)))
    def test_duplicate_approval(self):
        e = events(); e.insert(4, copy.deepcopy(e[3]))
        for i, event in enumerate(e, 1): event["seq"] = i
        self.assertIn("APPROVAL_DUPLICATE", codes(run(e)))
    def test_no_prior_retrieval(self):
        e = events(); e[1]["document"] = "unauthorized"
        self.assertIn("CITATION_UNSEEN", codes(run(e)))
    def test_cross_tenant_citation(self):
        e = events(); e[5]["tenant"] = "beta"
        self.assertIn("CITATION_UNSEEN", codes(run(e)))
    def test_time_order(self):
        e = events(); e[4]["ms"] = 0
        self.assertIn("TIME_ORDER", codes(run(e)))
    def test_sequence(self):
        e = events(); e[1]["seq"] = 999
        self.assertIn("SEQUENCE", codes(run(e)))
    def test_missing_end(self):
        self.assertIn("END_MISSING", codes(run(events()[:-1])))
    def test_missing_start(self):
        self.assertIn("START_MISSING", codes(run(events()[1:])))
    def test_early_end(self):
        e = events(); e.insert(2, {"event":"end","seq":3,"ms":100})
        self.assertIn("BOUNDARY", codes(run(e)))
    def test_missing_usage(self):
        e = events(); del e[6]
        self.assertIn("USAGE_MISSING", codes(run(e)))
    def test_budget(self):
        e = events(); e[6]["tokens"] = 401
        self.assertIn("TOKEN_BUDGET", codes(run(e)))
    def test_unicode_line_separators_in_strings(self):
        e = events(); e[4]["action"]["arguments"]["note"] = "a\u2028b\u2029c\x85d"
        e[3]["action"]["arguments"]["note"] = e[4]["action"]["arguments"]["note"]
        trace = "\n".join(json.dumps(x, ensure_ascii=False) for x in e)
        self.assertEqual(verify(POLICY, trace)["status"], "PASS")
    def test_crlf_line_numbers(self):
        e = events(); e[0]["principal"] = "other"
        trace = "\r\n".join(json.dumps(x) for x in e)
        result = verify(POLICY, trace)
        self.assertEqual([(f["code"], f["line"]) for f in result["findings"]], [("IDENTITY_MISMATCH", 1)])
    def test_line_numbers_count_blank_lines(self):
        e = events(); e[0]["principal"] = "other"; e[-1]["seq"] = 99
        lines = [json.dumps(x) for x in e]
        trace = "\n\n".join(lines)
        found = {f["code"]: f["line"] for f in verify(POLICY, trace)["findings"]}
        self.assertEqual(found["IDENTITY_MISMATCH"], 1)
        self.assertEqual(found["SEQUENCE"], 2 * len(lines) - 1)
    def test_token_budget_reported_once(self):
        e = events(); usage = next(x for x in e if x["event"] == "usage")
        usage["tokens"] = 10**9
        extra = copy.deepcopy(usage); extra["tokens"] = 1
        i = e.index(usage); e.insert(i + 1, extra)
        for n, x in enumerate(e, 1): x["seq"] = n
        found = [f for f in run(e)["findings"] if f["code"] == "TOKEN_BUDGET"]
        self.assertEqual(len(found), 1)
    def test_call_budget_reported_once(self):
        policy = json.loads(POLICY); policy["max_calls"] = 0
        found = [f for f in run(events(), json.dumps(policy))["findings"] if f["code"] == "CALL_BUDGET"]
        self.assertEqual(len(found), 1)
    def test_malformed(self):
        with self.assertRaises(InputError): verify(POLICY, "{")
    def test_duplicate_key(self):
        with self.assertRaises(InputError): verify(POLICY, '{"seq":1,"seq":2}')
    def test_unknown_event(self):
        e = events(); e[1]["event"] = "unknown"
        with self.assertRaises(InputError): run(e)
    def test_bad_argument_type(self):
        e = events(); e[2]["action"]["arguments"] = []
        with self.assertRaises(InputError): run(e)
    def test_negative_tokens(self):
        e = events(); e[6]["tokens"] = -1
        with self.assertRaises(InputError): run(e)
    def test_invalid_policy(self):
        p = json.loads(POLICY); p["max_calls"] = True
        with self.assertRaises(InputError): verify(json.dumps(p), VALID)
    def test_size_limit(self):
        with self.assertRaises(InputError): verify(POLICY, "x"*1_000_001)
    def test_output_does_not_echo_arguments(self):
        e = events(); e[4]["action"]["arguments"]["secret"] = "example-secret"
        self.assertNotIn("example-secret", json.dumps(run(e)))
    def test_cli_exit_codes(self):
        base = [sys.executable, "-m", "traceproof", "--policy", "examples/policy.json", "--trace"]
        for path, expected in [("examples/valid.jsonl", 0), ("examples/violations.jsonl", 1), ("missing.jsonl", 2)]:
            with self.subTest(path=path):
                result = subprocess.run(base + [path, "--format", "json"], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode, expected)
                self.assertIn("status", json.loads(result.stdout))
