"""Authenticated, context-bound audit evidence (shared-secret HMAC, not a public signature)."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys
import time

from .core import InputError, MAX_BYTES, parse_trace, verify, _object

DOMAIN = b"traceproof-attestation-v1\x00"
FIELDS = {"version", "algorithm", "key_id", "audience", "run_id", "issued_at",
          "policy_sha256", "trace_sha256", "audit_sha256", "status", "mac"}
MAX_ENVELOPE_BYTES = 8192


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _key(key):
    if not isinstance(key, bytes) or not 32 <= len(key) <= 4096:
        raise InputError("key must contain 32–4096 bytes of secret material")
    return key


def _identifier(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise InputError("invalid context identifier")
    return value


def _epoch(value):
    if type(value) is not int or not 0 <= value <= 10**12:
        raise InputError("invalid timestamp")
    return value


def _hex(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise InputError("invalid digest or MAC")
    return value


def _mac(payload, key):
    return hmac.new(_key(key), DOMAIN + _canonical(payload), hashlib.sha256).hexdigest()


def _audit(policy, trace):
    result = verify(policy, trace)
    events = parse_trace(trace)
    if events[0][1]["event"] != "start":
        raise InputError("attestation requires initial start event")
    return result, events[0][1]["run_id"]


def attest(policy, trace, *, key, key_id, audience, now=None):
    """Authenticate exact UTF-8 text and independently computed result."""
    _key(key)
    audit, run_id = _audit(policy, trace)
    payload = {
        "version": 1, "algorithm": "HMAC-SHA256", "key_id": _identifier(key_id),
        "audience": _identifier(audience), "run_id": _identifier(run_id),
        "issued_at": _epoch(int(time.time()) if now is None else now),
        "policy_sha256": _sha(policy.encode("utf-8")),
        "trace_sha256": _sha(trace.encode("utf-8")),
        "audit_sha256": _sha(_canonical(audit)), "status": audit["status"],
    }
    return {**payload, "mac": _mac(payload, key)}


def verify_attestation(policy, trace, envelope, *, key, expected_key_id,
                       expected_audience, expected_run_id, max_age=300, now=None):
    """Authenticate envelope, check trusted context/freshness and rerun audit.

    Consumers must atomically track used run IDs if one-time acceptance matters.
    The same valid envelope can otherwise be replayed within the freshness window.
    """
    if not isinstance(envelope, dict) or set(envelope) != FIELDS:
        raise InputError("invalid attestation shape")
    if type(envelope["version"]) is not int or envelope["version"] != 1 or envelope["algorithm"] != "HMAC-SHA256":
        raise InputError("unsupported attestation")
    if envelope["status"] not in ("PASS", "FAIL"):
        raise InputError("invalid attestation status")
    for field in ("key_id", "audience", "run_id"):
        _identifier(envelope[field])
    for field in ("policy_sha256", "trace_sha256", "audit_sha256", "mac"):
        _hex(envelope[field])
    issued = _epoch(envelope["issued_at"])
    payload = {k: v for k, v in envelope.items() if k != "mac"}
    if not hmac.compare_digest(_mac(payload, key), envelope["mac"]):
        raise InputError("attestation authentication failed")
    for field, expected in (("key_id", expected_key_id), ("audience", expected_audience),
                            ("run_id", expected_run_id)):
        if envelope[field] != _identifier(expected):
            raise InputError("attestation context mismatch")
    current = _epoch(int(time.time()) if now is None else now)
    if type(max_age) is not int or not 1 <= max_age <= 86400:
        raise InputError("max_age must be 1–86400 seconds")
    if issued > current + 30 or current - issued > max_age:
        raise InputError("attestation outside freshness window")
    audit, run_id = _audit(policy, trace)
    for actual, expected in (
        (_sha(policy.encode("utf-8")), envelope["policy_sha256"]),
        (_sha(trace.encode("utf-8")), envelope["trace_sha256"]),
        (_sha(_canonical(audit)), envelope["audit_sha256"]),
    ):
        if not hmac.compare_digest(actual, expected):
            raise InputError("attested evidence mismatch")
    if run_id != envelope["run_id"] or audit["status"] != envelope["status"]:
        raise InputError("attested result mismatch")
    return audit


def metrics(audit):
    """Prometheus text snapshot. No run IDs, tool names or user-derived labels."""
    values = {
        "traceproof_audit_passed": int(audit["status"] == "PASS"),
        "traceproof_audit_events": audit["events"],
        "traceproof_audit_tool_calls": audit["tool_calls"],
        "traceproof_audit_reported_tokens": audit["tokens"],
        "traceproof_audit_findings": len(audit["findings"]),
    }
    return "".join(f"# TYPE {name} gauge\n{name} {value}\n" for name, value in values.items())


def _read(path, limit):
    with Path(path).open("rb") as f:
        raw = f.read(limit + 1)
    if len(raw) > limit:
        raise InputError("input exceeds byte limit")
    return raw


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("attest", "verify", "metrics"):
        p = sub.add_parser(name)
        p.add_argument("--policy", required=True)
        p.add_argument("--trace", required=True)
        if name != "metrics":
            p.add_argument("--key-file", required=True, help="Private binary key file; never pass key material on command line")
            p.add_argument("--key-id", required=True)
            p.add_argument("--audience", required=True)
        if name == "verify":
            p.add_argument("--envelope", required=True)
            p.add_argument("--run-id", required=True)
            p.add_argument("--max-age", type=int, default=300)
    args = parser.parse_args(argv)
    try:
        policy = _read(args.policy, MAX_BYTES).decode("utf-8")
        trace = _read(args.trace, MAX_BYTES).decode("utf-8")
        if args.command == "metrics":
            audit = verify(policy, trace)
            print(metrics(audit), end="")
            return 0 if audit["status"] == "PASS" else 1
        key = _read(args.key_file, 4096)
        if args.command == "attest":
            envelope = attest(policy, trace, key=key, key_id=args.key_id, audience=args.audience)
            print(json.dumps(envelope, indent=2))
            return 0 if envelope["status"] == "PASS" else 1
        envelope = _object(_read(args.envelope, MAX_ENVELOPE_BYTES).decode("utf-8"))
        result = verify_attestation(policy, trace, envelope, key=key,
                                    expected_key_id=args.key_id, expected_audience=args.audience,
                                    expected_run_id=args.run_id, max_age=args.max_age)
        print(json.dumps({"authenticated": True, "audit": result}, indent=2))
        return 0 if result["status"] == "PASS" else 1
    except (InputError, OSError, UnicodeError, ValueError, TypeError, RecursionError) as exc:
        # Do not echo paths, secrets, policy content or trace data.
        print(f"INVALID: {type(exc).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
