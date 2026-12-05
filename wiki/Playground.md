<!-- traceproof-managed-wiki: source files live in wiki/ on main -->

# Interactive playground

From the project directory, run:

```bash
python -m traceproof.playground
```

Open http://127.0.0.1:8765 in a browser. The server binds only to loopback and provides synthetic safe and unsafe examples, an editable JSON policy and JSONL trace, and an evidence report from the same Python verifier used by the CLI. There are no third-party assets, external requests or persisted user input.

Use redacted traces. This lightweight development server is not designed to be exposed to other users or the public Internet. A hosted version would require TLS, authentication, request isolation, rate limiting and operational review. The static landing page can be hosted separately without uploading trace inputs.


If installed from PyPI, the console script `traceproof-playground` also starts the loopback service. [Public product landing page](https://shariquefaizi94-beep.github.io/traceproof/) shows pre-recorded examples and is not an upload service.


---
[Back to Wiki home](./Home.md)
