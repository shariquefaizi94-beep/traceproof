<div align="center">

<img src="assets/traceproof.svg" alt="TraceProof: verify AI agent executions against policy" width="1000"/>

**Your agent says it worked. TraceProof checks the evidence.**

[![License: MIT](https://img.shields.io/badge/License-MIT-167D70?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/github/v/release/shariquefaizi94-beep/traceproof?style=flat-square&color=167D70)](https://github.com/shariquefaizi94-beep/traceproof/releases/tag/v0.2.0)
[![PyPI](https://img.shields.io/pypi/v/traceproof-agent-audit?style=flat-square&color=167D70)](https://pypi.org/project/traceproof-agent-audit/0.2.0/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![MCP](https://img.shields.io/badge/MCP-stdio-405873?style=flat-square)](traceproof/mcp_server.py)
[![M8ven Score](https://m8ven.ai/badge/mcp/shariquefaizi94-beep-traceproof-ajstm4?v=6bfe5d989cb77145aba9d6118b80af26)](https://m8ven.ai/mcp/shariquefaizi94-beep-traceproof-ajstm4?s=readme)
[![TraceProof checks](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof.yml/badge.svg)](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof.yml)
[![Tests](https://img.shields.io/badge/v0.2.0%20tests-50%20passed-167D70?style=flat-square)](tests/)
[![Stars](https://img.shields.io/github/stars/shariquefaizi94-beep/traceproof?style=flat-square)](https://github.com/shariquefaizi94-beep/traceproof/stargazers)

[**Install from PyPI**](https://pypi.org/project/traceproof-agent-audit/0.2.0/) · [**Try the ticket approval demo**](https://shariquefaizi94-beep.github.io/traceproof/#ticket-approval) · [Download v0.2.0](https://github.com/shariquefaizi94-beep/traceproof/releases/tag/v0.2.0) · [Quick start](#quick-start) · [Showcase](#showcase) · [Connect an AI agent](#connect-an-ai-agent) · [Trace format](docs/format.md)

</div>

TraceProof is a local-first, deterministic verifier for AI-agent audit logs. Give it an independently defined policy and a JSONL trace. It checks whether the reported execution obeyed the declared boundaries and returns machine-readable violations with source line numbers.

No LLM, API key, cloud account, or external service is required for the CLI.

> [!TIP]
> If this helped you audit a tool call, use **Star** at the top of the [TraceProof repository](https://github.com/shariquefaizi94-beep/traceproof).


## Production evidence (unreleased on main)

- Context-bound HMAC audit attestations: verify exact policy, trace, independent audit result, expected run and freshness; authentic failures remain failures.
- Privacy-conscious Prometheus snapshot metrics without per-run or user-derived labels.
- Negative tests for altered bytes, forged metadata, wrong keys and stale envelopes.

[Hands-on authenticated evidence guide](docs/production-evidence.md) · [AgentDelta release evaluation](https://github.com/shariquefaizi94-beep/AgentDelta)

These capabilities are available from source on main, not in the published v0.2.0 wheel. They do not prove runtime enforcement or prevent replay without consumer-side state.

## Showcase

[Did Claude get approval before updating the ticket?](examples/claude_ticket/README.md) Replay two traces, watch the walkthrough, or record a real Claude tool proposal against a local mock ticket.

A simulated IT support agent reads a ticket, receives independent approval for a write, and cites its retrieved runbook. The unsafe fixture instead retrieves across tenants, makes an out-of-scope tool call, writes without review, cites unobserved evidence and exceeds its token budget.

<img src="assets/showcase.svg" alt="Recorded demo results: eight valid events passed; seven unsafe events produced five line-specific findings" width="1000"/>

[Valid trace](examples/valid.jsonl) · [Unsafe trace](examples/violations.jsonl) · [Independent policy](examples/policy.json)

## Quick start

Python 3.10 or newer is sufficient. Install the published package in a virtual environment:

```bash
python -m pip install traceproof-agent-audit
traceproof --help
traceproof-playground
```

For the reproducible fixtures and development workflow, clone the official repository:

```bash
git clone https://github.com/shariquefaizi94-beep/traceproof.git
cd traceproof
python -m traceproof --policy examples/policy.json --trace examples/valid.jsonl
python -m traceproof --policy examples/policy.json --trace examples/violations.jsonl
```

The first command exits 0; the second exits 1. Use `--format json` for CI or programmatic consumption. Exit code 2 means malformed or unreadable input; treat both 1 and 2 as blocked releases.

The MIT-licensed wheel and source archive are available on [PyPI](https://pypi.org/project/traceproof-agent-audit/0.2.0/) and [GitHub Release v0.2.0](https://github.com/shariquefaizi94-beep/traceproof/releases/tag/v0.2.0), with SHA-256 checksums. The exact GitHub Release distribution files were uploaded via [Trusted Publishing](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47491519770); no permanent PyPI token is stored.

### Docker / GitHub Packages

Use the versioned GitHub Container Registry image to verify evidence without setting up Python. See the [container quick start](docs/container.md) for the exact pull and run commands, read-only file mounts, supported platform and registry visibility requirements.

## What it verifies

| Check | Evidence |
|---|---|
| Identity and scope | Run identity, tenant, allowed tools, authorized resources |
| Human approval | Independent reviewer, matching run and exact action, expiry, one-time use within trace |
| Replay | Reused call and approval identifiers |
| Retrieval | Authorized document references |
| Citation | Prior authorized retrieval of cited document ID |
| Budgets | Reported token consumption and tool-call count |
| Trace integrity | Known event schema, contiguous sequence, nondecreasing timestamps and start/end boundaries |

## The execution model

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/architecture-dark.svg">
    <img src="assets/diagrams/architecture-light.svg" alt="TraceProof architecture: an AI agent and the LangGraph adapter send events to the Python Recorder, which writes a JSONL audit trace (the Spring AI recorder writes the same format); the deterministic verifier checks the trace against an independent policy, is called from the CLI, MCP server or playground, returns a pass or line-numbered findings, and can sign the result with an HMAC attestation" width="680">
  </picture>
</p>

Recorders write a JSONL trace from trusted middleware; the verifier checks it against a policy supplied independently of the agent and returns a pass or line-numbered findings.

<sub>Diagram made with [Archify](https://github.com/tt-a1i/archify); every component is traced to the source lines that implement it in [`assets/diagrams/architecture.archify.json`](assets/diagrams/architecture.archify.json).</sub>

<details>
<summary>Text version</summary>

```mermaid
flowchart LR
 A[Agent audit log] --> C[TraceProof]
 B[Independent policy] --> C
 C --> D{Invariant checks}
 D --> E[Pass]
 D --> F[Findings and line numbers]
```

</details>

The checker observes; it never invokes the tools recorded in the trace. In a real deployment, produce events from trusted middleware rather than from model output.

### One approved write, end to end

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/diagrams/approved-write-sequence-dark.svg">
    <img src="assets/diagrams/approved-write-sequence-light.svg" alt="Sequence of one approved write: the AI agent retrieves and cites a document through the Recorder, a separate reviewer approves the exact action with an expiry, the agent makes the write call with that approval ID, the Recorder writes trace.jsonl, and later CI or an auditor asks the Verifier to check the trace against the policy and gets PASS or line-numbered findings." width="760">
  </picture>
</p>

Recording and checking are separate on purpose: the agent never writes its own trace, and the verifier runs later against a policy the agent never saw. Change the reviewer, reuse the approval or edit the action, and verification fails with the exact line.

<sub>Made with [Archify](https://github.com/tt-a1i/archify); each step links to the code that implements it in [`assets/diagrams/approved-write-sequence.archify.json`](assets/diagrams/approved-write-sequence.archify.json).</sub>

## Connect an AI agent

Install the optional MCP integration in a virtual environment:

```bash
python -m venv .venv
# Activate the environment for your OS
python -m pip install "traceproof-agent-audit[mcp]"
python -m traceproof.mcp_server
```

Register the server as a local **stdio** server with your MCP host, using the absolute path to the virtual environment's Python interpreter and the arguments `-m traceproof.mcp_server`. The exposed tool is `verify_agent_trace(policy_json, trace_jsonl)`. It takes text, not filesystem paths, and returns the same deterministic report. See [MCP setup and CI integration](docs/integrations.md).

Try asking your agent: "Check this redacted execution trace against this independently supplied policy. Explain the findings and cite their line numbers."

## Framework adapters and interactive playground

| Integration | What is implemented |
|---|---|
| [LangGraph](docs/langgraph.md) | Actual StateGraph integration emitting a scoped trace at application boundaries |
| [Spring AI](integrations/spring-ai/README.md) | Java 21 FunctionToolCallback wrapper writing schema-v1 JSONL |
| [Local web playground](docs/playground.md) | Editable policy and trace, synthetic examples, same Python verifier behind a loopback-only HTTP service |
| [Live product website](https://shariquefaizi94-beep.github.io/traceproof/) | Public GitHub Pages landing page with recorded examples; [verified deployment](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47489340243) |
| [Package & release guide](docs/release.md) | Validated wheel and source archive, installation smoke tests and opt-in PyPI release workflow |

Run the playground from the project directory:

```bash
python -m traceproof.playground
```

Open http://127.0.0.1:8765. The server is a local development tool, not a public service.

## Test it

```bash
python -m unittest discover -v
```

A scoped [GitHub Actions workflow](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof.yml) runs the tests when TraceProof files change. The v0.2 GitHub Actions run passed 47 Python tests (including LangGraph and MCP integration) and 3 Java Spring AI tests, plus wheel build and cross-language verification. [Verified standalone run](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47489340184). The local suite passed 45 tests and skipped two optional LangGraph tests because the dependency was absent locally. The MCP test is skipped if the optional SDK is absent. The framework examples are synthetic and do not call a live model. The package passed release validation on the new repository. The static product website is deployed on GitHub Pages; the package is published to PyPI.

## Limitations

A pass **does not establish that an agent was safe in the real world**. An attacker can fabricate or omit trace events. TraceProof is not a runtime enforcement layer, an authentication provider, a signature verifier, a semantic citation validator, or an end-to-end security scanner. It checks the supplied schema, explicitly declared policy and event ordering. Token accounting relies on the producer. Approval identities are assertions, not cryptographically authenticated evidence. Exact action equality is not a general business-argument validator. The examples use synthetic data.

## Community & project resources

Explore the [TraceProof documentation wiki source](wiki/Home.md), covering architecture, trace formats, integrations, container usage, CI, security, troubleshooting and contributions.

| Resource | Purpose |
|---|---|
| [Roadmap](ROADMAP.md) | Candidate improvements and priorities |
| [Changelog](CHANGELOG.md) | Released features and publication history |
| [Contributing](CONTRIBUTING.md) | Contribution workflow and regression tests |
| [Report a bug or request a feature](https://github.com/shariquefaizi94-beep/traceproof/issues/new/choose) | Structured issue templates |
| [Support](SUPPORT.md) | Usage and troubleshooting |
| [Security policy](SECURITY.md) | Responsible vulnerability reporting |
| [Code of conduct](CODE_OF_CONDUCT.md) | Community expectations |
| [Verified PyPI installation](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47491675364) | Public wheel checksum and clean installation test |

Share minimal, redacted fixtures and reproducible results. Never paste real credentials, customer records, sensitive prompts or proprietary traces into public issues. Star the repository if it is useful, and share concrete feedback on what would improve your workflow.

Built by [Sharique Faizi](https://github.com/shariquefaizi94-beep). Related: [Production AI Engineering Playbook](https://github.com/shariquefaizi94-beep/shariquefaizi94-beep/tree/main/production-ai-engineering-playbook).
