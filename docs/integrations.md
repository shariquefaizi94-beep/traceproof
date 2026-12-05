# Integrations

## MCP
The optional server uses the official MCP Python SDK v1. Install with `python -m pip install ".[mcp]"` in an isolated environment. Register a local stdio server with the virtual environment Python executable and args `["-m", "traceproof.mcp_server"]`. Host-specific config syntax varies; consult your host's documentation.

`verify_agent_trace` accepts two strings (`policy_json`, `trace_jsonl`), returns a PASS/FAIL report or INVALID. It reads no files and makes no network requests. The host may process supplied text externally, so send redacted fixtures only. Invoke no external commands or tools based solely on the report.

Test the integration with `python -m unittest -v tests.test_mcp`. Tested with MCP SDK 1.29.0. [SDK v1 documentation](https://py.sdk.modelcontextprotocol.io/v1/).

## CI
Run the dependency-free CLI as a release gate after your trusted application generates a trace:

```bash
python -m traceproof --policy policy.json --trace run.jsonl --format json
```

Use the command exit status (0 pass; 1 policy finding; 2 invalid input). Store reports in restricted build artifacts, not public logs. Test the verifier itself using `python -m unittest discover -v`.

CI regression tests for the included synthetic fixtures do not validate a deployed system. Add representative held-out scenarios and audit middleware tests for your actual application.

[Back](../README.md)
