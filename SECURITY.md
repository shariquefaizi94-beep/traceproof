# Security policy

TraceProof verifies submitted execution evidence against independent policy. It does not authenticate identities, establish log integrity, prevent runtime side effects, or certify a system as secure.

## Supported releases

| Version | Status |
| --- | --- |
| 0.2.x | Current release series |
| 0.1.x | Superseded |

## Reporting suspected vulnerabilities

- Prefer [private vulnerability reporting](https://github.com/shariquefaizi94-beep/traceproof/security/advisories/new) if available. Otherwise, contact the maintainer via an existing private trusted channel or open a minimal public issue asking how to report privately.
- Do not publish secrets, credentials, real customer traces, personal data, exploitable details, or private system information.
- Include the affected version, environment, a minimal **synthetic** reproduction, expected security invariant, actual result, and impact. Do not test against third-party systems.
- Coordinate disclosure with the maintainer before releasing exploit details. Response times are best effort.

For ordinary bugs, use the bug template. For format or usage questions, see [support](SUPPORT.md).

Use trusted application middleware to collect trace evidence; redact before sharing and protect logs independently. A PASS is a statement about the supplied evidence only.
