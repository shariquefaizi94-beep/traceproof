<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Troubleshooting

| Symptom | What to check |
|---|---|
| `traceproof` command not found | Activate the environment where the package was installed; try `python -m traceproof --help`. |
| `INVALID: cannot read UTF-8 input` | Check file permissions and paths, encoding, and the 1,000,000-byte limit for each input. |
| Unknown/missing fields or unsupported version | Use schema v1 and the exact required fields. Check for duplicate JSON keys and invalid numbers. |
| Sequence or timestamp findings | Start the contiguous sequence at 1 and use nondecreasing integer milliseconds. |
| Write unapproved | Match the prior approval's run, reviewer, expiry and complete action. |
| Citation unseen | Record an authorized retrieval before citing the same document and tenant. |
| Docker cannot read mounted files | Use absolute host path, a read-only bind mount and permissions readable by UID 65532. |
| Docker platform mismatch | The v0.2.0 image is linux/amd64; ARM requires compatible emulation or use the Python package. |
| MCP tool unavailable | Install the MCP extra and configure the exact environment's Python interpreter as a stdio server. |
| LangGraph dependency error | Install the optional `langgraph` extra in the same environment. |
| Playground not accessible | Start `traceproof-playground`; visit loopback address http://127.0.0.1:8765 on the same machine. |

## Report a problem

Start with the [trace format](./Trace-and-Policy-Format.md) and [finding reference](./CI-and-Verification.md). Use the [support guide](https://github.com/shariquefaizi94-beep/traceproof/blob/main/SUPPORT.md) and [issue templates](https://github.com/shariquefaizi94-beep/traceproof/issues/new/choose). Include the version, platform, exit code and sanitized minimal example. Never include private traces, tokens or confidential policies.


---
[Back to Wiki home](./Home.md)
