<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# TraceProof Wiki

![TraceProof: verify AI-agent executions against policy](https://raw.githubusercontent.com/shariquefaizi94-beep/traceproof/main/assets/traceproof.svg)

**Your agent says it worked. TraceProof checks the evidence.**

TraceProof is an MIT-licensed, local-first verifier for AI-agent execution traces. It checks a JSONL run against an independently authored JSON policy and produces deterministic findings with source line numbers. No LLM, cloud service or API key is required for the CLI.

[Source code](https://github.com/shariquefaizi94-beep/traceproof) · [Live website](https://shariquefaizi94-beep.github.io/traceproof/) · [PyPI v0.2.0](https://pypi.org/project/traceproof-agent-audit/0.2.0/) · [GitHub Release v0.2.0](https://github.com/shariquefaizi94-beep/traceproof/releases/tag/v0.2.0) · [GitHub Packages](https://github.com/users/shariquefaizi94-beep/packages?repo_name=traceproof)

## Start here

| Guide | What you will learn |
|---|---|
| [Quick start](./Quick-Start.md) | Install, run the demo and interpret exit codes |
| [Architecture](./Architecture.md) | Understand how policy, trace and verification interact |
| [Trace and policy format](./Trace-and-Policy-Format.md) | Define schema-v1 policies and event envelopes |
| [Agent integrations](./Agent-Integrations.md) | Connect MCP, LangGraph and Spring AI |
| [Docker and packaging](./Docker-and-Packaging.md) | Run the published container and verify release artifacts |
| [Interactive playground](./Playground.md) | Experiment with synthetic evidence locally |
| [CI and verification](./CI-and-Verification.md) | Use TraceProof as an evidence gate and interpret findings |
| [Security and limitations](./Security-and-Limitations.md) | Understand the threat model and safe handling |
| [Troubleshooting](./Troubleshooting.md) | Diagnose common setup and verification problems |
| [Contributing and roadmap](./Contributing-and-Roadmap.md) | Propose fixes and new integrations |

## Current release

**v0.2.0** • Python 3.10+ • Docker linux/amd64 • optional MCP, LangGraph and Java 21 Spring AI examples. The standalone release passed 47 Python tests and 3 Java tests, including cross-language trace verification. The PyPI and GHCR workflows verify the same released wheel.

TraceProof is an evidence verifier, **not runtime enforcement, authentication, log attestation or semantic citation validation**. A PASS is limited to supplied evidence and policy.

Maintained by [Sharique Faizi](https://github.com/shariquefaizi94-beep). This wiki is maintained from the versioned [wiki source](https://github.com/shariquefaizi94-beep/traceproof/tree/main/wiki). Report documentation improvements through [issues](https://github.com/shariquefaizi94-beep/traceproof/issues/new/choose).
