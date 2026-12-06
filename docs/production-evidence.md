# Authenticated audit evidence and observability (main, unreleased)

The deterministic verifier evaluates policy compliance; it does not establish who
produced a log. This optional dependency-free extension authenticates a **specific
audit artifact** for a trusted consumer with a shared secret.

## Threat model and trust boundary

The issuer must run in a trusted process outside the model's control. It receives
the independently controlled policy, captured trace, and a private random key.
The verifier must independently select the expected key ID, audience, and run ID
(e.g. CI job or invocation correlation ID). Never accept those expected values
from an untrusted envelope. Use a separate key per trust boundary and rotate it.
The keyed envelope binds version, algorithm, run ID, audience, key ID, issuance
time, SHA-256 of the exact UTF-8 policy and trace, audit result digest, and status
using domain-separated HMAC-SHA256. Verification authenticates the MAC using
constant-time comparison, checks context and freshness, and reruns policy checks.

HMAC is symmetric: anyone sharing the key can issue an envelope. It provides
neither public verifiability nor nonrepudiation; it does not prove logs are
complete or the runtime enforced policy. Freshness is not replay prevention.
For one-time acceptance, atomically persist accepted run IDs in the consuming
system; use authenticated transport, access control and a managed secret store.
Use KMS asymmetric signing if independent public-key verification is required
(see AgentDelta's optional report signing).

## Run it locally

Clone this repository and run from its root; the published 0.2.0 PyPI wheel does
not yet contain this extension. This demo requires no AWS calls.

```bash
umask 077
keyfile=$(mktemp)
envelope=$(mktemp)
trap 'rm -f "$keyfile" "$envelope"' EXIT
python -c 'import secrets,sys; open(sys.argv[1],"wb").write(secrets.token_bytes(32))' "$keyfile"
python -m traceproof.attestation attest \
  --policy examples/policy.json --trace examples/valid.jsonl \
  --key-file "$keyfile" --key-id local-demo --audience ci > "$envelope"
python -m traceproof.attestation verify \
  --policy examples/policy.json --trace examples/valid.jsonl \
  --key-file "$keyfile" --key-id local-demo --audience ci \
  --envelope "$envelope" --run-id demo-1 --max-age 300
python -m traceproof.attestation metrics \
  --policy examples/policy.json --trace examples/valid.jsonl
```

Exit codes: 0 = policy PASS (authenticated for verify); 1 = policy FAIL
(including authentic failures); 2 = invalid/missing evidence or authentication
failure. The signing operation can attest FAIL for forensic use, but returns 1
so a shell pipeline cannot silently treat a failure as a release approval.

## Observability

The metrics command evaluates a single snapshot, outputting Prometheus text
exposition gauges for observed outcome, events, tool calls, reported tokens and
findings. No run IDs, resource names, tool names, user text, claims or arbitrary
labels enter the metrics output. This deliberately avoids high-cardinality
labels and does not expose a network endpoint. An operator can atomically write
the output to a controlled textfile collector directory, preserving nonzero
exit codes for the separate gate. Never scrape raw traces; they may contain
private data. Retain them with access controls and deletion policies.

References: [Python HMAC](https://docs.python.org/3/library/hmac.html),
[Prometheus exposition format](https://prometheus.io/docs/instrumenting/exposition_formats/).

## Complementary release workflow

[AgentDelta](https://github.com/shariquefaizi94-beep/AgentDelta) produces bounded
variant experiments and saved JSONL evidence. Independently select the scenario
policy and expected run ID, authenticate a trace using this module, then use
AgentDelta's evidence-backed quality gate for the entire experiment. Authentication
of one trace is not authentication of the report or all traces; establish a
trusted capture/signing pipeline for each required artifact.
