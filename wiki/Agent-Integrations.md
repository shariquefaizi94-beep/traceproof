<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Agent integrations

## Model Context Protocol (MCP)

```bash
python -m pip install "traceproof-agent-audit[mcp]==0.2.0"
traceproof-mcp
```

Register a **local stdio** server in your MCP host using the absolute virtual environment Python executable and the arguments `["-m", "traceproof.mcp_server"]`. Consult that host's configuration instructions.

The server exposes `verify_agent_trace(policy_json, trace_jsonl)`. Both arguments are strings; no filesystem paths or network requests are used by the tool. A host can process the submitted text externally, so send synthetic or appropriately redacted evidence only.

Tested with MCP SDK 1.29.0. [MCP and CI integration reference](https://github.com/shariquefaizi94-beep/traceproof/blob/main/docs/integrations.md).

## LangGraph

The included adapter compiles a real StateGraph with synthetic data, without calling a live model. From the repository root:

```bash
python -m pip install ".[langgraph]"
python -m traceproof.langgraph_adapter --policy examples/policy.json
python -m traceproof.langgraph_adapter --policy examples/policy.json --unsafe
python -m unittest -v tests.test_langgraph
```

The safe graph passes; its unsafe variant demonstrates cross-tenant retrieval and missing authorized citation evidence. This is application-side capture, not automatic interception of all agent tools. [LangGraph reference](https://github.com/shariquefaizi94-beep/traceproof/blob/main/docs/langgraph.md).

## Spring AI

The example uses Java 21 and Spring AI 1.0.9, wrapping a synthetic read in an actual FunctionToolCallback with a request-scoped JSONL recorder.

```bash
mvn -B -ntp -f integrations/spring-ai/pom.xml test
python -m traceproof --policy examples/policy.json --trace integrations/spring-ai/target/safe.jsonl
python -m traceproof --policy examples/policy.json --trace integrations/spring-ai/target/unsafe.jsonl
```

The safe trace passes; the synthetic out-of-scope resource fails. The adapter is not a runtime access-control layer. [Java integration source](https://github.com/shariquefaizi94-beep/traceproof/tree/main/integrations/spring-ai).

## Enterprise RAG pattern

Capture authorized document retrieval events with the correct tenant and document ID; record each citation only after retrieval. Keep allowed document identifiers in an independent policy and include real provider usage. TraceProof checks citation references and scope, not whether the answer is factually supported by the cited document. An enterprise RAG service still needs retrieval authorization, semantic evaluation, data isolation and reliable telemetry.


---
[Back to Wiki home](./Home.md)
