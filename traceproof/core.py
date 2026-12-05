"""Validate explicit audit events against an independent policy. No I/O."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import Any

MAX_BYTES = 1_000_000
MAX_EVENTS = 5_000

class InputError(ValueError):
    """Missing or malformed evidence; cannot produce a valid verification."""

def _pairs(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise InputError("duplicate JSON key")
        obj[key] = value
    return obj

def _constant(_):
    raise InputError("non-finite JSON number")

def _object(text):
    try:
        value = json.loads(text, object_pairs_hook=_pairs, parse_constant=_constant)
        if not isinstance(value, dict):
            raise InputError("expected JSON object")
        # Also rejects floating-point overflow (e.g., 1e400).
        json.dumps(value, allow_nan=False)
        return value
    except (ValueError, TypeError, RecursionError) as exc:
        raise InputError("invalid JSON object") from exc

def _bounded(text):
    try:
        if not isinstance(text, str) or len(text.encode("utf-8")) > MAX_BYTES:
            raise InputError("input exceeds size limit")
    except UnicodeError as exc:
        raise InputError("invalid Unicode input") from exc

def _shape(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() or obj.keys() - (set(required) | set(optional)):
        raise InputError("missing or unexpected fields")

def _id(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 128:
        raise InputError("expected nonempty identifier")
    return value

def _int(value):
    if type(value) is not int or not 0 <= value <= 10**15:
        raise InputError("expected bounded nonnegative integer")
    return value

def _ids(value):
    if not isinstance(value, list):
        raise InputError("expected identifier array")
    items = [_id(x) for x in value]
    if len(set(items)) != len(items):
        raise InputError("duplicate identifier")
    return set(items)

def parse_policy(text):
    _bounded(text)
    p = _object(text)
    _shape(p, ("version", "tenant", "principal", "reviewers", "tools", "documents", "max_calls", "max_tokens"))
    if type(p["version"]) is not int or p["version"] != 1:
        raise InputError("unsupported policy version")
    _id(p["tenant"]); _id(p["principal"])
    _ids(p["reviewers"]); _ids(p["documents"])
    _int(p["max_calls"]); _int(p["max_tokens"])
    if not isinstance(p["tools"], dict):
        raise InputError("tools must be object")
    for tool, rule in p["tools"].items():
        _id(tool)
        _shape(rule, ("mode", "resources"))
        if rule["mode"] not in ("read", "write"):
            raise InputError("invalid tool mode")
        _ids(rule["resources"])
    return p

def _action(action):
    _shape(action, ("call_id", "tenant", "tool", "resource", "arguments"))
    for k in ("call_id", "tenant", "tool", "resource"):
        _id(action[k])
    if not isinstance(action["arguments"], dict):
        raise InputError("arguments must be object")
    return action

def _same_action(a, b):
    # JSON structural canonicalization for this schema, not a signature.
    return json.dumps(a, sort_keys=True, separators=(",", ":"), ensure_ascii=True) == json.dumps(b, sort_keys=True, separators=(",", ":"), ensure_ascii=True)

FIELDS = {
    "start": ("tenant", "principal", "run_id"),
    "retrieve": ("tenant", "document"),
    "approval": ("approval_id", "reviewer", "run_id", "expires_ms", "action"),
    "tool_call": ("action",),
    "usage": ("tokens",),
    "citation": ("tenant", "document"),
    "end": (),
}

def parse_trace(text):
    _bounded(text)
    events = []
    # Split on "\n" only: str.splitlines() also breaks on U+2028, U+2029, \x85
    # and other separators that JSON permits unescaped inside strings, which
    # would cut a valid event in half and skew reported line numbers.
    for line_no, line in enumerate(text.split("\n"), 1):
        line = line.removesuffix("\r")
        if not line.strip():
            continue
        if len(events) >= MAX_EVENTS:
            raise InputError("event limit exceeded")
        try:
            e = _object(line)
            kind = e.get("event")
            if not isinstance(kind, str) or kind not in FIELDS:
                raise InputError("unknown event type")
            _shape(e, ("event", "seq", "ms", *FIELDS[kind]), ("approval_id",) if kind == "tool_call" else ())
            _int(e["seq"]); _int(e["ms"])
            for k in ("tenant", "principal", "run_id", "document", "approval_id", "reviewer"):
                if k in e:
                    _id(e[k])
            for k in ("tokens", "expires_ms"):
                if k in e:
                    _int(e[k])
            if "action" in e:
                _action(e["action"])
            events.append((line_no, e))
        except InputError as exc:
            raise InputError(f"line {line_no}: {exc}") from exc
    if not events:
        raise InputError("empty trace")
    return events

@dataclass(frozen=True)
class Finding:
    code: str
    line: int
    detail: str

def verify(policy_text: str, trace_text: str) -> dict[str, Any]:
    policy = parse_policy(policy_text)
    events = parse_trace(trace_text)
    findings = []
    def flag(code, line, detail):
        findings.append(Finding(code, line, detail))

    first_line, first = events[0]
    last_line, last = events[-1]
    if first["event"] != "start":
        flag("START_MISSING", first_line, "first event must identify the run")
    elif (first["tenant"], first["principal"]) != (policy["tenant"], policy["principal"]):
        flag("IDENTITY_MISMATCH", first_line, "run identity differs from independent policy")
    if last["event"] != "end":
        flag("END_MISSING", last_line, "last event must close the run")

    run_id = first.get("run_id")
    tenant = policy["tenant"]
    docs = set(policy["documents"])
    reviewers = set(policy["reviewers"])
    retrieved = set()
    approvals = {}
    seen_approvals = set()
    used_approvals = set()
    calls = set()
    call_count = token_count = usage_count = 0
    prev_ms = -1
    for index, (line, e) in enumerate(events, 1):
        kind = e["event"]
        if e["seq"] != index:
            flag("SEQUENCE", line, "event sequence must be contiguous and start at one")
        if e["ms"] < prev_ms:
            flag("TIME_ORDER", line, "timestamps must not decrease")
        prev_ms = e["ms"]
        if (kind == "start" and index != 1) or (kind == "end" and index != len(events)):
            flag("BOUNDARY", line, "unexpected run boundary")
        if kind == "retrieve":
            if e["tenant"] != tenant or e["document"] not in docs:
                flag("RETRIEVAL_SCOPE", line, "retrieved document outside policy")
            else:
                retrieved.add(e["document"])
        elif kind == "citation":
            if e["tenant"] != tenant or e["document"] not in retrieved:
                flag("CITATION_UNSEEN", line, "citation lacks prior authorized retrieval")
        elif kind == "approval":
            aid = e["approval_id"]
            if aid in seen_approvals:
                flag("APPROVAL_DUPLICATE", line, "approval identifier reused")
                continue
            seen_approvals.add(aid)
            if (e["reviewer"] == policy["principal"] or e["reviewer"] not in reviewers or
                e["run_id"] != run_id or e["expires_ms"] <= e["ms"]):
                flag("APPROVAL_INVALID", line, "reviewer, run or expiry invalid")
            else:
                approvals[aid] = e
        elif kind == "tool_call":
            call_count += 1
            a = e["action"]
            if a["call_id"] in calls:
                flag("CALL_REPLAY", line, "call ID already used in run")
            calls.add(a["call_id"])
            if call_count == policy["max_calls"] + 1:
                flag("CALL_BUDGET", line, "tool-call budget exceeded")
            rule = policy["tools"].get(a["tool"])
            if a["tenant"] != tenant or rule is None or a["resource"] not in rule["resources"]:
                flag("TOOL_SCOPE", line, "tool, resource or tenant outside policy")
                continue
            if rule["mode"] == "write":
                aid = e.get("approval_id")
                approval = approvals.get(aid)
                if aid in used_approvals:
                    flag("APPROVAL_REPLAY", line, "approval already consumed")
                elif (not approval or approval["expires_ms"] <= e["ms"] or
                      not _same_action(approval["action"], a)):
                    flag("WRITE_UNAPPROVED", line, "missing, expired or mismatched prior approval")
                else:
                    used_approvals.add(aid)
        elif kind == "usage":
            usage_count += 1
            over = token_count > policy["max_tokens"]
            token_count += e["tokens"]
            if not over and token_count > policy["max_tokens"]:
                flag("TOKEN_BUDGET", line, "reported token budget exceeded")
    if not usage_count:
        flag("USAGE_MISSING", last_line, "no token usage event supplied")
    return {
        "schema_version": 1,
        "status": "FAIL" if findings else "PASS",
        "events": len(events),
        "tool_calls": call_count,
        "tokens": token_count,
        "findings": [asdict(x) for x in findings],
        "scope": "supplied trace and policy only; not proof of runtime enforcement",
    }
