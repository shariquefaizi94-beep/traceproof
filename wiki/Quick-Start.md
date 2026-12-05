<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Quick start

## Install version 0.2.0

With Python 3.10+:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install traceproof-agent-audit==0.2.0
traceproof --help
```

The CLI has no mandatory third-party runtime dependencies. The optional MCP and LangGraph extras are described in [Agent integrations](./Agent-Integrations.md).

## Verify the included synthetic demo

```bash
git clone https://github.com/shariquefaizi94-beep/traceproof.git
cd traceproof
traceproof --policy examples/policy.json --trace examples/valid.jsonl --format json
traceproof --policy examples/policy.json --trace examples/violations.jsonl --format json
```

| Exit code | Meaning |
|---|---|
| 0 | PASS: no findings in supplied evidence |
| 1 | FAIL: at least one policy or trace invariant violation |
| 2 | INVALID: malformed or unreadable input |

The valid demo contains 8 events; the unsafe demo contains 7 events and 5 findings. [Open the example policy](https://github.com/shariquefaizi94-beep/traceproof/blob/main/examples/policy.json), [safe trace](https://github.com/shariquefaizi94-beep/traceproof/blob/main/examples/valid.jsonl) and [unsafe trace](https://github.com/shariquefaizi94-beep/traceproof/blob/main/examples/violations.jsonl).

## Docker (no local Python needed)

```bash
docker pull ghcr.io/shariquefaizi94-beep/traceproof:0.2.0
docker run --rm ghcr.io/shariquefaizi94-beep/traceproof:0.2.0 --help
```

See [Docker and packaging](./Docker-and-Packaging.md) for read-only mounts and supported architecture.

## Next

Learn the [trace format](./Trace-and-Policy-Format.md), try the [interactive playground](./Playground.md) or [connect an agent](./Agent-Integrations.md).


---
[Back to Wiki home](./Home.md)
