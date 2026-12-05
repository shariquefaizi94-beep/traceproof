"""Optional read-only MCP tool. Accepts text, not filesystem paths."""
from typing import Any
from mcp.server.fastmcp import FastMCP
from .core import verify, InputError

server = FastMCP("TraceProof")

@server.tool()
def verify_agent_trace(policy_json: str, trace_jsonl: str) -> dict[str, Any]:
    """Verify supplied JSON policy and JSONL audit events; never execute agent actions."""
    try:
        return verify(policy_json, trace_jsonl)
    except InputError as exc:
        return {"status": "INVALID", "error": str(exc)}

def main():
    server.run(transport="stdio")

if __name__ == "__main__":
    main()
