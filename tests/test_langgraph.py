import importlib.util
import unittest
from pathlib import Path
from traceproof.core import verify
from traceproof.langgraph_adapter import run_graph

ROOT=Path(__file__).resolve().parents[1]
@unittest.skipUnless(importlib.util.find_spec("langgraph"),"optional LangGraph not installed")
class LangGraphIntegration(unittest.TestCase):
    def test_graph_valid(self):
        state, trace=run_graph()
        self.assertEqual(state["status"],"open")
        self.assertEqual(verify((ROOT/"examples/policy.json").read_text(),trace)["status"],"PASS")
    def test_graph_unsafe(self):
        _, trace=run_graph(unauthorized=True)
        report=verify((ROOT/"examples/policy.json").read_text(),trace)
        self.assertEqual({f["code"] for f in report["findings"]},{"RETRIEVAL_SCOPE","CITATION_UNSEEN"})
