<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# CI and verification

Use the CLI after evidence generation:

```bash
traceproof --policy policy.json --trace run.jsonl --format json
```

Permit the next pipeline stage only on exit code 0. Exit 1 indicates findings; exit 2 indicates a malformed or unreadable input. Never treat incomplete evidence or invalid input as a pass. Store reports in restricted artifacts, not public logs.

## Finding reference (schema v1)

| Code | Meaning / response |
|---|---|
| START_MISSING, END_MISSING, BOUNDARY | Restore the correct single-run start/end envelope |
| IDENTITY_MISMATCH | Independently confirm tenant and principal |
| SEQUENCE, TIME_ORDER | Fix event ordering, timestamps and sequence generation |
| RETRIEVAL_SCOPE | Check the document and tenant allowlist |
| CITATION_UNSEEN | Record authorized retrieval before citing |
| APPROVAL_DUPLICATE, APPROVAL_INVALID | Require unique ID, allowed independent reviewer, correct run and future expiry |
| APPROVAL_REPLAY | Do not reuse consumed write approval |
| WRITE_UNAPPROVED | Obtain prior matching approval for the exact action |
| CALL_REPLAY | Generate a unique call ID for every attempt |
| TOOL_SCOPE | Check permitted tool, resource and tenant |
| CALL_BUDGET | Review call count against the policy |
| TOKEN_BUDGET | Review trusted reported token usage |
| USAGE_MISSING | Supply at least one usage event, including explicitly zero usage where appropriate |

These findings report evidence defects. They do not establish that an application blocked an action.

## Test the verifier

```bash
python -m pip install ".[mcp,langgraph]"
python -m unittest discover -v
mvn -B -ntp -f integrations/spring-ai/pom.xml test
```

[TraceProof checks workflow](https://github.com/shariquefaizi94-beep/traceproof/actions/workflows/traceproof.yml) includes Python tests, Java integration tests, cross-language fixtures, exit-code checks and wheel smoke tests. The [published release installation test](https://github.com/shariquefaizi94-beep/traceproof/actions/runs/47491675364) verifies the PyPI wheel against release SHA-256.

For real deployments, add held-out synthetic and representative redacted application traces, then validate the evidence producer separately.


---
[Back to Wiki home](./Home.md)
