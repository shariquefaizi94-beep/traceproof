# Interactive playground

From the project directory, run:

```bash
python -m traceproof.playground
```

Open http://127.0.0.1:8765 in a browser. The server binds only to loopback and provides synthetic safe and unsafe examples, an editable JSON policy and JSONL trace, and an evidence report from the same Python verifier used by the CLI. There are no third-party assets, external requests or persisted user input.

Use redacted traces. This lightweight development server is not designed to be exposed to other users or the public Internet. A hosted version would require TLS, authentication, request isolation, rate limiting and operational review. The static landing page can be hosted separately without uploading trace inputs.

[Back](../README.md)
