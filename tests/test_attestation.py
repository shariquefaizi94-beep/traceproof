import copy
import unittest
from pathlib import Path

from traceproof.attestation import attest, verify_attestation, metrics
from traceproof.core import InputError, verify

ROOT = Path(__file__).resolve().parents[1]
POLICY = (ROOT / "examples/policy.json").read_text()
TRACE = (ROOT / "examples/valid.jsonl").read_text()
UNSAFE = (ROOT / "examples/violations.jsonl").read_text()
KEY = b"test-only-key-material-" * 2


class AttestationTests(unittest.TestCase):
    def setUp(self):
        self.envelope = attest(POLICY, TRACE, key=KEY, key_id="k1", audience="ci", now=1000)

    def check(self, envelope=None, policy=POLICY, trace=TRACE, **kwargs):
        args = dict(key=KEY, expected_key_id="k1", expected_audience="ci",
                    expected_run_id="demo-1", now=1010)
        args.update(kwargs)
        return verify_attestation(policy, trace, self.envelope if envelope is None else envelope, **args)

    def test_pass(self):
        self.assertEqual(self.check(), verify(POLICY, TRACE))

    def test_authentic_failure_is_not_pass(self):
        envelope = attest(POLICY, UNSAFE, key=KEY, key_id="k1", audience="ci", now=1000)
        result = self.check(envelope, trace=UNSAFE, expected_run_id=envelope["run_id"])
        self.assertEqual(result["status"], "FAIL")

    def test_binds_exact_bytes(self):
        for policy, trace in [(POLICY + "\n", TRACE), (POLICY, TRACE + "\n")]:
            with self.subTest(policy=policy == POLICY), self.assertRaises(InputError):
                self.check(policy=policy, trace=trace)

    def test_tampered_fields(self):
        for field, value in [("status", "FAIL"), ("run_id", "other"), ("issued_at", 999),
                             ("mac", "0"*64), ("audit_sha256", "0"*64), ("audience", "other"),
                             ("key_id", "rotated"), ("version", True), ("algorithm", "none")]:
            changed = copy.deepcopy(self.envelope)
            changed[field] = value
            with self.subTest(field=field), self.assertRaises(InputError):
                self.check(changed)

    def test_context_and_freshness(self):
        for kwargs in [dict(expected_audience="other"), dict(expected_run_id="other"),
                       dict(expected_key_id="k2"), dict(now=1301), dict(now=969),
                       dict(key=b"x"*32), dict(key=b"short"), dict(max_age=True)]:
            with self.subTest(kwargs=kwargs), self.assertRaises(InputError):
                self.check(**kwargs)

    def test_shape(self):
        changed = {**self.envelope, "unexpected": True}
        with self.assertRaises(InputError):
            self.check(changed)

    def test_metrics_no_sensitive_fields(self):
        m = metrics(self.check())
        self.assertIn("traceproof_audit_passed 1\n", m)
        self.assertIn("traceproof_audit_tool_calls 2\n", m)
        for secret in ("alpha", "operator", "demo-1", "INC-42", "read_ticket", "k1"):
            self.assertNotIn(secret, m)
        self.assertIn("traceproof_audit_passed 0\n", metrics(verify(POLICY, UNSAFE)))
