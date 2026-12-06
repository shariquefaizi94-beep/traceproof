# Changelog

Project changes are recorded here. Dates refer to the public release.

## [0.2.0](https://github.com/shariquefaizi94-beep/traceproof/releases/tag/v0.2.0) — 2026-12-05

- Deterministic JSONL audit evidence verification: scope, independent approval, replay, citation references, token/call budgets and trace structure.
- Dependency-free Python CLI with machine-readable findings; optional MCP stdio server.
- LangGraph and Java Spring AI examples/adapters.
- Local interactive playground and public static website.
- Automated regression checks (47 Python and 3 Java tests on the verified release).
- MIT license, checksummed GitHub Release artifacts, [PyPI publication](https://pypi.org/project/traceproof-agent-audit/) using Trusted Publishing, and verified installation of the same public wheel.

The verifier evaluates supplied evidence only; it neither authenticates the evidence producer nor enforces live authorization.

## Unreleased

- Add context-bound HMAC audit attestations, independent authentication/freshness checks, and bounded Prometheus snapshot metrics (see [guide](docs/production-evidence.md)).

- Fix: traces are split on `\n` (with optional `\r`) only, so JSON strings containing U+2028, U+2029 or `\x85` no longer break parsing or shift reported line numbers.
- Change: `TOKEN_BUDGET` and `CALL_BUDGET` are reported once, at the first event that exceeds the limit, instead of on every later event.

See [roadmap](ROADMAP.md) for proposed work. Items there are not committed release dates.
