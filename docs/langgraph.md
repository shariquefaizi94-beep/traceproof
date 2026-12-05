# LangGraph adapter

Install the optional integration with `python -m pip install ".[langgraph]"` from the TraceProof root. It compiles and invokes a real StateGraph, with application-side capture of retrieval, tool attempts, citations and usage. Its nodes use synthetic data and no model.

```sh
python -m traceproof.langgraph_adapter --policy examples/policy.json
python -m traceproof.langgraph_adapter --policy examples/policy.json --unsafe
python -m unittest -v tests.test_langgraph
```

The safe graph returns PASS. The unsafe fixture reports cross-tenant retrieval and a citation without authorized prior evidence. The recorder is under application control, not a tool exposed to the model. Adapt it at trusted service boundaries, persist traces durably, and obtain usage from actual provider metadata. It is not an automatic interceptor for every LangGraph tool or parallel node.

[Back](../README.md)
