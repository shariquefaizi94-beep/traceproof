# TraceProof roadmap

The released v0.2.0 provides a local deterministic evidence verifier, CLI, MCP, LangGraph and Spring AI integrations, and a local playground. This document describes **candidate** improvements, not promises or completed features.

## Implemented on main (unreleased)
- Authenticated HMAC evidence envelopes with audience, run and time binding; privacy-conscious Prometheus snapshots. See [guide](docs/production-evidence.md).

## Near term — verification quality
- Expand boundary and invariant regression tests, especially adversarial synthetic fixtures.
- Document policy conventions and simplify mapping of application logs into schema v1.
- Add structured reporting examples for CI systems.

## Medium term — integration experience
- Evaluate OpenTelemetry-compatible trace mappings without silently inventing evidence.
- Add examples of retrieval-augmented generation (RAG) with document-scope and citation-reference checks.
- Evaluate additional agent framework adapters based on community needs.

## Longer term — evidence integrity
- Evaluate asymmetric signing and independently verified event provenance; shared-secret authenticated envelopes are implemented on main.
- Explore performance and bounded streaming options for larger traces.
- Consider machine-readable interchange formats such as SARIF for CI findings.

All changes should preserve deterministic checks and make limitations explicit. Priority depends on reproducibility, demand and available maintainer time. Suggest improvements through [issues](https://github.com/shariquefaizi94-beep/traceproof/issues/new/choose).
