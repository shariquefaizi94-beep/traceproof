<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Security and limitations

TraceProof checks explicit, supplied evidence against an independently supplied policy. It **does not prove** that an agent's complete execution was safe.

## Threat model

- A malicious or malfunctioning agent or producer may omit, reorder, or fabricate trace events.
- Approval identities and timestamps in the trace are assertions, not authenticated signatures.
- Tool argument equality is structural comparison, not a full business policy engine.
- A citation check verifies a prior authorized document reference, not semantic accuracy.
- Token counts depend on the producer; runtime cost controls remain necessary.

## Production integration checklist

- Enforce tenant/resource access, tool permissions and human approval before side effects.
- Capture event evidence from trusted middleware, not generated prose.
- Maintain the policy independently of the model.
- Protect evidence integrity and access externally; reconcile actual outcomes.
- Redact secrets, confidential business data and personal information before sharing.
- Fail closed on malformed, incomplete or violating evidence; never expose the local playground to the public Internet.

## Responsible disclosure

Read the [security policy](https://github.com/shariquefaizi94-beep/traceproof/blob/main/SECURITY.md). Use private vulnerability reporting if enabled, or reach the maintainer privately through an existing trusted channel. Provide a minimal synthetic reproduction, version, conditions and expected invariant. Do not post real customer traces, credentials or exploitable details publicly.


---
[Back to Wiki home](./Home.md)
