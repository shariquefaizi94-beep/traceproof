# Spring AI trace adapter

Java 21 + Spring AI 1.0.9. The sample uses an actual FunctionToolCallback around a synthetic read, with a request-scoped JSONL recorder. It does not call a live model, connect to an ITSM platform, or enforce access. A business service must independently authorize resources before real execution. Capture token usage from trusted provider metadata when integrating actual inference.

Run `mvn test` from this directory. Tests produce target/safe.jsonl and target/unsafe.jsonl. From the TraceProof root, verify the two Java-generated files with the Python CLI:

```sh
python -m traceproof --policy examples/policy.json --trace integrations/spring-ai/target/safe.jsonl
python -m traceproof --policy examples/policy.json --trace integrations/spring-ai/target/unsafe.jsonl
```

The safe trace should pass. The synthetic out-of-scope resource should fail. A trace checker cannot retroactively undo an unauthorized action. Do not send raw tool arguments containing secrets to public logs.

[Spring AI Tool Calling reference](https://docs.spring.io/spring-ai/reference/1.0/api/tools.html).
