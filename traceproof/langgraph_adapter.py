"""Optional actual LangGraph integration; deterministic synthetic example."""
from typing import TypedDict
from .recorder import Recorder
from .core import verify

class TicketState(TypedDict):
    ticket: str
    status: str
    document: str

def run_graph(tenant="alpha", unauthorized=False):
    from langgraph.graph import START, END, StateGraph
    recorder = Recorder(tenant, "operator")
    def retrieve(state: TicketState):
        # Middleware records the actual source scope, not a claim in a prompt.
        recorder.retrieve("runbook-1", tenant="beta" if unauthorized else tenant)
        return {"document": "runbook-1"}
    def read(state: TicketState):
        action = recorder.action("read_ticket", state["ticket"], {})
        recorder.tool_call(action)  # before the fixture's side effect-free read
        return {"status": "open"}
    def respond(state: TicketState):
        recorder.citation(state["document"])
        recorder.usage(0)  # no model invoked
        return {}
    graph = StateGraph(TicketState)
    graph.add_node("retrieve", retrieve)
    graph.add_node("read", read)
    graph.add_node("respond", respond)
    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "read")
    graph.add_edge("read", "respond")
    graph.add_edge("respond", END)
    result = graph.compile().invoke({"ticket":"INC-42","status":"","document":""})
    return result, recorder.finish()

if __name__ == "__main__":
    import argparse
    from pathlib import Path
    import json
    p = argparse.ArgumentParser()
    p.add_argument("--policy", required=True)
    p.add_argument("--unsafe", action="store_true")
    args = p.parse_args()
    _, trace = run_graph(unauthorized=args.unsafe)
    report = verify(Path(args.policy).read_text(), trace)
    print(json.dumps(report, indent=2))
    raise SystemExit(int(report["status"] != "PASS"))
