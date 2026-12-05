<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Trace and policy format (schema v1)

TraceProof accepts one policy JSON object and one UTF-8 JSON Lines file per run, each limited to 1 MB, with a maximum of 5,000 events. Blank lines are ignored; reported line numbers refer to physical source lines. Unknown fields and event types, duplicate JSON keys, invalid field types and non-finite JSON numbers are rejected.

## Policy

See [policy.json](https://github.com/shariquefaizi94-beep/traceproof/blob/main/examples/policy.json). The policy fixes a tenant and principal for one run, independent reviewers, allowed documents, tools with read/write modes and allowed resource identifiers, maximum calls and maximum reported tokens. All fields are required. Identifiers are nonempty strings of at most 128 characters. Numeric counters are bounded nonnegative integers.

## Event envelope
All events require `event`, contiguous one-based `seq` and nondecreasing integer `ms` (milliseconds on a consistent clock within the run).

| Event | Additional required fields |
|---|---|
| start | tenant, principal, run_id |
| retrieve | tenant, document |
| approval | approval_id, reviewer, run_id, expires_ms, action |
| tool_call | action; optional approval_id |
| usage | tokens (increment, not cumulative) |
| citation | tenant, document |
| end | none |

An action object requires call_id, tenant, tool, resource and arguments (a JSON object). A write must have a prior unconsumed approval of the identical action from an allowed independent reviewer, in the current run and before expiry. Calls are recorded once per attempt. Use unique identifiers even when retrying an operation. Include a usage event even when zero tokens were used.

## Version changes
Do not silently transform or discard events from existing logs. Maintain an explicit adapter from your telemetry format and document fields that cannot be established. Treat incomplete evidence as unverifiable, not a successful audit.

## Privacy and threat model
Only submit redacted traces to external agent hosts. Keep the policy from an independent trusted source. Obtain identity, timestamps and tool events from authenticated runtime middleware, protect log integrity externally and reconcile actual side effects. This verifier does not sign events or prevent live tool calls.


## Complete synthetic policy example

```json
{
  "version": 1,
  "tenant": "alpha",
  "principal": "operator",
  "reviewers": [
    "supervisor"
  ],
  "tools": {
    "read_ticket": {
      "mode": "read",
      "resources": [
        "INC-42"
      ]
    },
    "update_ticket": {
      "mode": "write",
      "resources": [
        "INC-42"
      ]
    }
  },
  "documents": [
    "runbook-1"
  ],
  "max_calls": 2,
  "max_tokens": 400
}
```

The policy is a separate input and should not be generated from the agent's own claims. A valid action uses the exact call ID, tool, tenant, resource and arguments; an approval must precede the corresponding write and cannot be reused. Use [the full safe fixture](https://github.com/shariquefaizi94-beep/traceproof/blob/main/examples/valid.jsonl) as a minimal working example.

[CI and verification](./CI-and-Verification.md) lists every finding category and remediation guidance.


---
[Back to Wiki home](./Home.md)
