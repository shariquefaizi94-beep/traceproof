import asyncio
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

@unittest.skipUnless(importlib.util.find_spec("mcp"), "optional MCP SDK not installed")
class MCPIntegration(unittest.TestCase):
    def test_stdio_tool(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        async def check():
            params = StdioServerParameters(command=sys.executable, args=["-m", "traceproof.mcp_server"], cwd=str(ROOT))
            async with stdio_client(params) as (reader, writer):
                async with ClientSession(reader, writer) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    self.assertIn("verify_agent_trace", [t.name for t in tools.tools])
                    for fixture, expected in [("valid.jsonl","PASS"),("violations.jsonl","FAIL")]:
                        result = await session.call_tool("verify_agent_trace", {
                            "policy_json": (ROOT/"examples/policy.json").read_text(),
                            "trace_jsonl": (ROOT/"examples"/fixture).read_text()})
                        self.assertFalse(result.isError)
                        data = result.structuredContent or json.loads(result.content[0].text)
                        self.assertEqual(data.get("status", data.get("result", {}).get("status")), expected)
        asyncio.run(asyncio.wait_for(check(), timeout=20))
