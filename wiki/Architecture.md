<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Architecture

TraceProof separates evidence generation from policy evaluation. The verifier reads and validates supplied strings; it does not call the agent's tools, retrieve documents, authenticate the asserted reviewer, or alter the application.

```mermaid
flowchart TD
  A[Trusted application middleware] --> B[JSONL evidence]
  C[Independent policy owner] --> D[JSON policy]
  B --> E[Schema validation and invariant checks]
  D --> E
  E --> F{Verification result}
  F --> G[PASS]
  F --> H[FAIL or INVALID]
```

## Components

| Component | Role |
|---|---|
| [core.py](https://github.com/shariquefaizi94-beep/traceproof/blob/main/traceproof/core.py) | Pure deterministic parser and verifier |
| [CLI](https://github.com/shariquefaizi94-beep/traceproof/blob/main/traceproof/__main__.py) | Bounded local-file reads and text/JSON output |
| [MCP server](https://github.com/shariquefaizi94-beep/traceproof/blob/main/traceproof/mcp_server.py) | Optional local stdio tool accepting policy and trace text |
| [LangGraph adapter](https://github.com/shariquefaizi94-beep/traceproof/blob/main/traceproof/langgraph_adapter.py) | Synthetic StateGraph recorder demonstration |
| [Spring AI example](https://github.com/shariquefaizi94-beep/traceproof/tree/main/integrations/spring-ai) | Java tool callback and JSONL recording |
| [Playground](https://github.com/shariquefaizi94-beep/traceproof/blob/main/traceproof/playground.py) | Loopback-only local UI using the same verifier |

## Processing lifecycle

1. Reject malformed JSON, missing fields, unexpected event kinds, oversized input and invalid values.
2. Compare declared run identity with independent policy.
3. Walk events in order, maintaining retrieved document IDs, seen calls, approvals, and token/call counters.
4. Flag scope, order, replay, approval, citation and budget violations at physical trace lines.
5. Return PASS or FAIL and a structured report; invalid inputs return a separate INVALID result through the CLI.

Use trusted runtime middleware, enforce access before real side effects, protect logs independently, and reconcile actual tool outcomes. See [Security and limitations](./Security-and-Limitations.md).


---
[Back to Wiki home](./Home.md)
