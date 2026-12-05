<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Contributing and roadmap

TraceProof is MIT-licensed. Contributions that improve deterministic verification, clear integration examples and reproducible tests are welcome.

1. Read the [contribution guide](https://github.com/shariquefaizi94-beep/traceproof/blob/main/CONTRIBUTING.md) and [code of conduct](https://github.com/shariquefaizi94-beep/traceproof/blob/main/CODE_OF_CONDUCT.md).
2. Open a focused [issue](https://github.com/shariquefaizi94-beep/traceproof/issues/new/choose) before large changes.
3. Create a failing synthetic regression fixture and specify expected findings and source lines.
4. Run the Python suite, and integration tests if the change affects MCP, LangGraph or Spring AI.
5. Describe the invariant and attach reproducible, redacted test evidence in your pull request.

## Candidate roadmap

| Horizon | Candidate work |
|---|---|
| Near term | More adversarial fixtures, policy examples, CI reports |
| Medium term | OpenTelemetry-compatible mapping, enterprise RAG examples, additional framework adapters |
| Longer term | Signed evidence envelopes, larger-trace streaming options, SARIF evaluation |

These are proposals, not shipped features or commitments. Read the current [roadmap](https://github.com/shariquefaizi94-beep/traceproof/blob/main/ROADMAP.md) and [changelog](https://github.com/shariquefaizi94-beep/traceproof/blob/main/CHANGELOG.md).

Wiki documentation is versioned in [wiki/](https://github.com/shariquefaizi94-beep/traceproof/tree/main/wiki). Edit the managed Markdown there and submit changes through the normal repository workflow. Avoid editing automatically managed wiki pages directly, because source updates are published from main.


---
[Back to Wiki home](./Home.md)
